# Async Processing Implementation Guide

## Overview

This guide provides comprehensive implementation patterns for asynchronous processing and queue management in the agentic drop zones system.

## Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Agent Pool    │    │  Task Queue     │    │  Result Store   │
│                 │    │                 │    │                 │
│  ┌───────────┐  │    │  ┌───────────┐  │    │  ┌───────────┐  │
│  │  Agent A  │  │◄───┤  │   Task 1  │  │    │  │ Results A │  │
│  └───────────┘  │    │  └───────────┘  │    │  └───────────┘  │
│  ┌───────────┐  │    │  ┌───────────┐  │    │  ┌───────────┐  │
│  │  Agent B  │  │◄───┤  │   Task 2  │  │────┤  │ Results B │  │
│  └───────────┘  │    │  └───────────┘  │    │  └───────────┘  │
│  ┌───────────┐  │    │  ┌───────────┐  │    │  ┌───────────┐  │
│  │  Agent C  │  │◄───┤  │   Task 3  │  │    │  │ Results C │  │
│  └───────────┘  │    │  └───────────┘  │    │  └───────────┘  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Core Components

### 1. Async Task Manager

```python
import asyncio
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class AgentTask:
    task_id: str
    agent_id: str
    task_type: str
    payload: Dict
    priority: int = 0
    retry_count: int = 0
    max_retries: int = 3
    status: TaskStatus = TaskStatus.PENDING
    created_at: float = None
    started_at: Optional[float] = None
    completed_at: Optional[float] = None

class AsyncTaskManager:
    def __init__(self, max_concurrent_tasks: int = 10):
        self.max_concurrent_tasks = max_concurrent_tasks
        self.task_queue = asyncio.PriorityQueue()
        self.running_tasks: Dict[str, AgentTask] = {}
        self.completed_tasks: Dict[str, AgentTask] = {}
        self.task_handlers: Dict[str, Callable] = {}
        self.semaphore = asyncio.Semaphore(max_concurrent_tasks)
        
    async def submit_task(self, task: AgentTask) -> str:
        """Submit a task for async processing"""
        task.created_at = asyncio.get_event_loop().time()
        await self.task_queue.put((task.priority, task))
        return task.task_id
    
    async def process_tasks(self):
        """Main task processing loop"""
        while True:
            try:
                # Get next task from queue
                priority, task = await self.task_queue.get()
                
                # Process task with semaphore limiting
                async with self.semaphore:
                    await self._execute_task(task)
                    
                self.task_queue.task_done()
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in task processing loop: {e}")
                await asyncio.sleep(1)
    
    async def _execute_task(self, task: AgentTask):
        """Execute individual task"""
        task.status = TaskStatus.RUNNING
        task.started_at = asyncio.get_event_loop().time()
        self.running_tasks[task.task_id] = task
        
        try:
            handler = self.task_handlers.get(task.task_type)
            if not handler:
                raise ValueError(f"No handler for task type: {task.task_type}")
            
            result = await handler(task)
            
            task.status = TaskStatus.COMPLETED
            task.completed_at = asyncio.get_event_loop().time()
            
        except Exception as e:
            task.retry_count += 1
            if task.retry_count < task.max_retries:
                task.status = TaskStatus.PENDING
                await self.task_queue.put((task.priority, task))
            else:
                task.status = TaskStatus.FAILED
                logger.error(f"Task {task.task_id} failed after {task.retry_count} attempts: {e}")
        
        finally:
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
            self.completed_tasks[task.task_id] = task
```

### 2. Queue Management

```python
class PriorityQueue:
    def __init__(self):
        self.high_priority = asyncio.Queue()
        self.normal_priority = asyncio.Queue()
        self.low_priority = asyncio.Queue()
        
    async def put(self, priority: int, item):
        """Add item to appropriate priority queue"""
        if priority >= 8:
            await self.high_priority.put(item)
        elif priority >= 4:
            await self.normal_priority.put(item)
        else:
            await self.low_priority.put(item)
    
    async def get(self):
        """Get next item respecting priority"""
        # Check high priority first
        if not self.high_priority.empty():
            return await self.high_priority.get()
        
        # Then normal priority
        if not self.normal_priority.empty():
            return await self.normal_priority.get()
        
        # Finally low priority
        return await self.low_priority.get()
```

### 3. Result Store

```python
class AsyncResultStore:
    def __init__(self):
        self.results: Dict[str, Dict] = {}
        self.result_locks: Dict[str, asyncio.Lock] = {}
    
    async def store_result(self, task_id: str, result: Dict):
        """Store task result"""
        if task_id not in self.result_locks:
            self.result_locks[task_id] = asyncio.Lock()
        
        async with self.result_locks[task_id]:
            self.results[task_id] = {
                'result': result,
                'timestamp': asyncio.get_event_loop().time(),
                'status': 'completed'
            }
    
    async def get_result(self, task_id: str, timeout: float = 30.0) -> Optional[Dict]:
        """Get task result with timeout"""
        start_time = asyncio.get_event_loop().time()
        
        while asyncio.get_event_loop().time() - start_time < timeout:
            if task_id in self.results:
                return self.results[task_id]['result']
            
            await asyncio.sleep(0.1)
        
        return None
```

## Implementation Patterns

### 1. Agent Pool Management

```python
class AgentPool:
    def __init__(self, pool_size: int = 5):
        self.pool_size = pool_size
        self.available_agents = asyncio.Queue(maxsize=pool_size)
        self.busy_agents: Set[str] = set()
        
    async def initialize_pool(self):
        """Initialize agent pool"""
        for i in range(self.pool_size):
            agent_id = f"agent_{i}"
            await self.available_agents.put(agent_id)
    
    async def acquire_agent(self) -> str:
        """Acquire agent from pool"""
        agent_id = await self.available_agents.get()
        self.busy_agents.add(agent_id)
        return agent_id
    
    async def release_agent(self, agent_id: str):
        """Release agent back to pool"""
        if agent_id in self.busy_agents:
            self.busy_agents.remove(agent_id)
            await self.available_agents.put(agent_id)
```

### 2. Error Handling and Retries

```python
class AsyncRetryHandler:
    @staticmethod
    async def retry_with_backoff(
        func: Callable,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2
    ):
        """Retry function with exponential backoff"""
        for attempt in range(max_retries + 1):
            try:
                return await func()
            except Exception as e:
                if attempt == max_retries:
                    raise e
                
                delay = min(base_delay * (exponential_base ** attempt), max_delay)
                await asyncio.sleep(delay)
```

## Performance Optimization

### 1. Connection Pooling

```python
class ConnectionPool:
    def __init__(self, max_connections: int = 20):
        self.max_connections = max_connections
        self.pool = asyncio.Queue(maxsize=max_connections)
        self.active_connections: Set[Connection] = set()
    
    async def get_connection(self) -> Connection:
        """Get connection from pool"""
        if not self.pool.empty():
            return await self.pool.get()
        
        if len(self.active_connections) < self.max_connections:
            connection = await self._create_connection()
            self.active_connections.add(connection)
            return connection
        
        # Wait for available connection
        return await self.pool.get()
```

### 2. Batch Processing

```python
class BatchProcessor:
    def __init__(self, batch_size: int = 100, flush_interval: float = 5.0):
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self.batch: List[AgentTask] = []
        self.last_flush = asyncio.get_event_loop().time()
    
    async def add_to_batch(self, task: AgentTask):
        """Add task to current batch"""
        self.batch.append(task)
        
        if len(self.batch) >= self.batch_size:
            await self._flush_batch()
    
    async def _flush_batch(self):
        """Process current batch"""
        if not self.batch:
            return
        
        batch_to_process = self.batch.copy()
        self.batch.clear()
        self.last_flush = asyncio.get_event_loop().time()
        
        await self._process_batch(batch_to_process)
```

## Monitoring and Metrics

### Performance Metrics
- Task throughput (tasks/second)
- Average task completion time
- Queue depth over time
- Agent utilization rates
- Error rates and retry patterns

### Health Checks
```python
class AsyncHealthChecker:
    async def check_system_health(self) -> Dict:
        """Comprehensive system health check"""
        return {
            'queue_depth': await self.get_queue_depth(),
            'active_tasks': len(self.running_tasks),
            'agent_utilization': await self.get_agent_utilization(),
            'error_rate': await self.calculate_error_rate(),
            'memory_usage': await self.get_memory_usage()
        }
```

## Best Practices

1. **Resource Management**: Use context managers for resource cleanup
2. **Error Handling**: Implement comprehensive error handling and logging
3. **Monitoring**: Monitor queue depths and processing times
4. **Scaling**: Design for horizontal scaling across multiple processes
5. **Testing**: Use async testing frameworks for comprehensive testing

## Configuration Example

```yaml
async_processing:
  max_concurrent_tasks: 10
  queue_configuration:
    high_priority_size: 1000
    normal_priority_size: 5000
    low_priority_size: 10000
  
  retry_configuration:
    max_retries: 3
    base_delay: 1.0
    max_delay: 60.0
    exponential_base: 2
  
  monitoring:
    health_check_interval: 30
    metrics_collection: true
    performance_logging: true
```