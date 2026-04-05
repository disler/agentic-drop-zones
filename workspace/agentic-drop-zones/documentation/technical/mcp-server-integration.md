# MCP Server Integration and Configuration Guide

## Overview

This guide provides comprehensive documentation for integrating and configuring MCP (Model Context Protocol) servers within the agentic drop zones system, enabling seamless communication between AI agents and external services.

## MCP Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Agent Orchestrator                          │
├─────────────────┬─────────────────┬─────────────────────────────┤
│   MCP Client    │  MCP Gateway    │       MCP Registry          │
│                 │                 │                             │
│ ┌─────────────┐ │ ┌─────────────┐ │ ┌─────────────┐             │
│ │Agent Client │ │ │Load Balancer│ │ │Server Info  │             │
│ └─────────────┘ │ └─────────────┘ │ └─────────────┘             │
│ ┌─────────────┐ │ ┌─────────────┐ │ ┌─────────────┐             │
│ │Protocol Mgr │ │ │Health Check │ │ │Capabilities │             │
│ └─────────────┘ │ └─────────────┘ │ └─────────────┘             │
└─────────────────┴─────────────────┴─────────────────────────────┘
                                │
            ┌───────────────────┼───────────────────┐
            │                   │                   │
    ┌───────▼───────┐  ┌────────▼────────┐  ┌──────▼──────┐
    │  MCP Server A  │  │  MCP Server B   │  │MCP Server C │
    │  (File Ops)    │  │  (DB Access)    │  │(API Gateway)│
    └────────────────┘  └─────────────────┘  └─────────────┘
```

## Core Components

### 1. MCP Client Implementation

```python
import asyncio
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum

class MCPMessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"

@dataclass
class MCPMessage:
    jsonrpc: str = "2.0"
    id: Optional[str] = None
    method: Optional[str] = None
    params: Optional[Dict] = None
    result: Optional[Any] = None
    error: Optional[Dict] = None

class MCPClient:
    def __init__(self, server_url: str, timeout: float = 30.0):
        self.server_url = server_url
        self.timeout = timeout
        self.connection = None
        self.request_id_counter = 0
        self.pending_requests: Dict[str, asyncio.Future] = {}
        
    async def connect(self):
        """Establish connection to MCP server"""
        try:
            self.connection = await self._create_connection()
            await self._initialize_session()
            asyncio.create_task(self._message_handler())
        except Exception as e:
            raise MCPConnectionError(f"Failed to connect to {self.server_url}: {e}")
    
    async def _create_connection(self):
        """Create transport connection (WebSocket, stdio, etc.)"""
        # Implementation depends on transport type
        if self.server_url.startswith("ws://") or self.server_url.startswith("wss://"):
            return await self._create_websocket_connection()
        else:
            return await self._create_stdio_connection()
    
    async def send_request(self, method: str, params: Dict = None) -> Any:
        """Send request to MCP server and wait for response"""
        request_id = str(self.request_id_counter)
        self.request_id_counter += 1
        
        message = MCPMessage(
            id=request_id,
            method=method,
            params=params or {}
        )
        
        # Create future for response
        response_future = asyncio.Future()
        self.pending_requests[request_id] = response_future
        
        # Send message
        await self._send_message(message)
        
        try:
            # Wait for response with timeout
            return await asyncio.wait_for(response_future, timeout=self.timeout)
        except asyncio.TimeoutError:
            self.pending_requests.pop(request_id, None)
            raise MCPTimeoutError(f"Request {request_id} timed out")
    
    async def _send_message(self, message: MCPMessage):
        """Send message over connection"""
        if not self.connection:
            raise MCPConnectionError("Not connected to server")
        
        serialized = json.dumps(message.__dict__)
        await self.connection.send(serialized)
    
    async def _message_handler(self):
        """Handle incoming messages from server"""
        while self.connection:
            try:
                raw_message = await self.connection.receive()
                message_data = json.loads(raw_message)
                message = MCPMessage(**message_data)
                
                if message.id and message.id in self.pending_requests:
                    # Handle response
                    future = self.pending_requests.pop(message.id)
                    if message.error:
                        future.set_exception(MCPServerError(message.error))
                    else:
                        future.set_result(message.result)
                        
            except Exception as e:
                logger.error(f"Error handling MCP message: {e}")
```

### 2. MCP Server Registry

```python
class MCPServerRegistry:
    def __init__(self):
        self.servers: Dict[str, MCPServerInfo] = {}
        self.capabilities: Dict[str, List[str]] = {}
        self.health_status: Dict[str, bool] = {}
        
    async def register_server(self, server_info: 'MCPServerInfo'):
        """Register MCP server with registry"""
        self.servers[server_info.server_id] = server_info
        await self._discover_capabilities(server_info)
        asyncio.create_task(self._monitor_server_health(server_info.server_id))
        
    async def _discover_capabilities(self, server_info: 'MCPServerInfo'):
        """Discover server capabilities"""
        try:
            client = MCPClient(server_info.endpoint)
            await client.connect()
            
            capabilities = await client.send_request("capabilities")
            self.capabilities[server_info.server_id] = capabilities
            
        except Exception as e:
            logger.error(f"Failed to discover capabilities for {server_info.server_id}: {e}")
    
    async def find_server_for_capability(self, capability: str) -> Optional[str]:
        """Find server that provides specific capability"""
        for server_id, server_capabilities in self.capabilities.items():
            if capability in server_capabilities and self.health_status.get(server_id, False):
                return server_id
        return None
    
    async def _monitor_server_health(self, server_id: str):
        """Monitor server health continuously"""
        while server_id in self.servers:
            try:
                server_info = self.servers[server_id]
                client = MCPClient(server_info.endpoint)
                await client.connect()
                
                health_result = await client.send_request("ping")
                self.health_status[server_id] = True
                
            except Exception:
                self.health_status[server_id] = False
                
            await asyncio.sleep(30)  # Check every 30 seconds

@dataclass
class MCPServerInfo:
    server_id: str
    name: str
    endpoint: str
    transport_type: str  # websocket, stdio, http
    capabilities: List[str]
    metadata: Dict[str, Any]
    health_check_endpoint: Optional[str] = None
```

### 3. MCP Gateway

```python
class MCPGateway:
    def __init__(self, registry: MCPServerRegistry):
        self.registry = registry
        self.connection_pool: Dict[str, MCPClient] = {}
        self.load_balancer = MCPLoadBalancer()
        
    async def execute_request(self, 
                             capability: str, 
                             method: str, 
                             params: Dict = None) -> Any:
        """Execute request via appropriate MCP server"""
        server_id = await self.registry.find_server_for_capability(capability)
        if not server_id:
            raise MCPCapabilityNotFound(f"No server found for capability: {capability}")
        
        client = await self.get_or_create_client(server_id)
        return await client.send_request(method, params)
    
    async def get_or_create_client(self, server_id: str) -> MCPClient:
        """Get existing client or create new one"""
        if server_id not in self.connection_pool:
            server_info = self.registry.servers[server_id]
            client = MCPClient(server_info.endpoint)
            await client.connect()
            self.connection_pool[server_id] = client
        
        return self.connection_pool[server_id]
    
    async def broadcast_request(self, 
                               capability: str, 
                               method: str, 
                               params: Dict = None) -> List[Any]:
        """Broadcast request to all servers with capability"""
        server_ids = []
        for sid, capabilities in self.registry.capabilities.items():
            if capability in capabilities and self.registry.health_status.get(sid, False):
                server_ids.append(sid)
        
        tasks = []
        for server_id in server_ids:
            client = await self.get_or_create_client(server_id)
            tasks.append(client.send_request(method, params))
        
        return await asyncio.gather(*tasks, return_exceptions=True)
```

## Configuration Management

### 1. Server Configuration

```python
class MCPServerConfig:
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.servers = {}
        self.load_configuration()
    
    def load_configuration(self):
        """Load MCP server configuration from file"""
        with open(self.config_path, 'r') as f:
            config_data = json.load(f)
        
        for server_config in config_data.get('mcp_servers', []):
            self.servers[server_config['id']] = MCPServerInfo(
                server_id=server_config['id'],
                name=server_config['name'],
                endpoint=server_config['endpoint'],
                transport_type=server_config['transport'],
                capabilities=server_config['capabilities'],
                metadata=server_config.get('metadata', {})
            )

# Example configuration file structure
server_config_example = {
    "mcp_servers": [
        {
            "id": "file-operations-server",
            "name": "File Operations MCP Server",
            "endpoint": "ws://localhost:8001/mcp",
            "transport": "websocket",
            "capabilities": [
                "file.read",
                "file.write",
                "file.list",
                "file.delete"
            ],
            "metadata": {
                "version": "1.0.0",
                "max_file_size": "100MB",
                "supported_formats": ["txt", "json", "csv", "xml"]
            }
        },
        {
            "id": "database-server",
            "name": "Database Access MCP Server",
            "endpoint": "stdio://./database-mcp-server",
            "transport": "stdio",
            "capabilities": [
                "db.query",
                "db.insert",
                "db.update",
                "db.delete"
            ],
            "metadata": {
                "version": "2.1.0",
                "database_type": "postgresql",
                "connection_pool_size": 10
            }
        }
    ]
}
```

### 2. Agent Integration Configuration

```python
class AgentMCPIntegration:
    def __init__(self, agent_id: str, gateway: MCPGateway):
        self.agent_id = agent_id
        self.gateway = gateway
        self.capability_mappings = {}
        
    def register_capability_mapping(self, 
                                  agent_capability: str, 
                                  mcp_capability: str):
        """Map agent capability to MCP server capability"""
        self.capability_mappings[agent_capability] = mcp_capability
    
    async def execute_agent_task(self, task_type: str, task_params: Dict) -> Any:
        """Execute agent task via MCP integration"""
        mcp_capability = self.capability_mappings.get(task_type)
        if not mcp_capability:
            raise ValueError(f"No MCP mapping for task type: {task_type}")
        
        return await self.gateway.execute_request(
            capability=mcp_capability,
            method=f"{task_type}.execute",
            params=task_params
        )

# Usage example
async def setup_agent_mcp_integration():
    registry = MCPServerRegistry()
    gateway = MCPGateway(registry)
    
    # Register servers
    await registry.register_server(MCPServerInfo(
        server_id="file-ops",
        name="File Operations",
        endpoint="ws://localhost:8001",
        transport_type="websocket",
        capabilities=["file.operations"]
    ))
    
    # Setup agent integration
    agent_integration = AgentMCPIntegration("agent-001", gateway)
    agent_integration.register_capability_mapping("file_processing", "file.operations")
    
    # Execute task
    result = await agent_integration.execute_agent_task(
        "file_processing",
        {"action": "read", "path": "/data/input.json"}
    )
```

## Transport Layer Implementation

### 1. WebSocket Transport

```python
import websockets

class WebSocketMCPTransport:
    def __init__(self, url: str):
        self.url = url
        self.websocket = None
        
    async def connect(self):
        """Connect to WebSocket MCP server"""
        self.websocket = await websockets.connect(self.url)
        
    async def send(self, message: str):
        """Send message to server"""
        if not self.websocket:
            raise MCPConnectionError("WebSocket not connected")
        await self.websocket.send(message)
        
    async def receive(self) -> str:
        """Receive message from server"""
        if not self.websocket:
            raise MCPConnectionError("WebSocket not connected")
        return await self.websocket.recv()
        
    async def close(self):
        """Close WebSocket connection"""
        if self.websocket:
            await self.websocket.close()
```

### 2. stdio Transport

```python
import asyncio
import subprocess

class StdioMCPTransport:
    def __init__(self, command: List[str]):
        self.command = command
        self.process = None
        self.stdin = None
        self.stdout = None
        
    async def connect(self):
        """Start stdio MCP server process"""
        self.process = await asyncio.create_subprocess_exec(
            *self.command,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        self.stdin = self.process.stdin
        self.stdout = self.process.stdout
        
    async def send(self, message: str):
        """Send message to server via stdin"""
        if not self.stdin:
            raise MCPConnectionError("stdio not connected")
        self.stdin.write((message + '\n').encode())
        await self.stdin.drain()
        
    async def receive(self) -> str:
        """Receive message from server via stdout"""
        if not self.stdout:
            raise MCPConnectionError("stdio not connected")
        line = await self.stdout.readline()
        return line.decode().strip()
        
    async def close(self):
        """Close stdio connection"""
        if self.process:
            self.process.terminate()
            await self.process.wait()
```

## Error Handling and Resilience

### 1. Error Types

```python
class MCPError(Exception):
    """Base MCP error"""
    pass

class MCPConnectionError(MCPError):
    """Connection-related errors"""
    pass

class MCPTimeoutError(MCPError):
    """Timeout errors"""
    pass

class MCPServerError(MCPError):
    """Server-side errors"""
    def __init__(self, error_data: Dict):
        self.code = error_data.get('code')
        self.message = error_data.get('message')
        self.data = error_data.get('data')
        super().__init__(self.message)

class MCPCapabilityNotFound(MCPError):
    """Capability not available"""
    pass
```

### 2. Retry and Circuit Breaker

```python
class MCPCircuitBreaker:
    def __init__(self, 
                 failure_threshold: int = 5,
                 recovery_timeout: float = 60.0,
                 expected_exception: type = MCPError):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        
    async def call(self, func, *args, **kwargs):
        """Call function with circuit breaker protection"""
        if self.state == "OPEN":
            if self._should_attempt_reset():
                self.state = "HALF_OPEN"
            else:
                raise MCPCircuitBreakerOpen("Circuit breaker is OPEN")
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise e
            
    def _on_success(self):
        """Handle successful call"""
        self.failure_count = 0
        self.state = "CLOSED"
        
    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = asyncio.get_event_loop().time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
```

## Monitoring and Observability

### 1. MCP Metrics

```python
class MCPMetrics:
    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.total_response_time = 0.0
        self.active_connections = 0
        self.server_health_status = {}
        
    def record_request(self, response_time: float, success: bool):
        """Record request metrics"""
        self.request_count += 1
        self.total_response_time += response_time
        if not success:
            self.error_count += 1
            
    def get_average_response_time(self) -> float:
        """Calculate average response time"""
        return self.total_response_time / max(1, self.request_count)
        
    def get_error_rate(self) -> float:
        """Calculate error rate"""
        return self.error_count / max(1, self.request_count)
```

### 2. Health Monitoring

```python
class MCPHealthMonitor:
    def __init__(self, registry: MCPServerRegistry):
        self.registry = registry
        self.health_history = {}
        
    async def perform_health_checks(self):
        """Perform health checks on all registered servers"""
        for server_id, server_info in self.registry.servers.items():
            health_status = await self._check_server_health(server_id)
            self._record_health_status(server_id, health_status)
            
    async def _check_server_health(self, server_id: str) -> bool:
        """Check individual server health"""
        try:
            server_info = self.registry.servers[server_id]
            client = MCPClient(server_info.endpoint)
            await client.connect()
            
            # Perform ping or health check
            await client.send_request("ping", {})
            return True
        except Exception:
            return False
            
    def _record_health_status(self, server_id: str, status: bool):
        """Record health status with timestamp"""
        if server_id not in self.health_history:
            self.health_history[server_id] = []
        
        self.health_history[server_id].append({
            'timestamp': asyncio.get_event_loop().time(),
            'healthy': status
        })
        
        # Keep only last 100 health checks
        self.health_history[server_id] = self.health_history[server_id][-100:]
```

## Configuration Example

```yaml
mcp_integration:
  servers:
    - id: "file-operations"
      name: "File Operations Server"
      endpoint: "ws://localhost:8001/mcp"
      transport: "websocket"
      capabilities: ["file.read", "file.write", "file.list"]
      health_check_interval: 30
      
    - id: "database-access"
      name: "Database Access Server"
      endpoint: "stdio://./db-mcp-server"
      transport: "stdio"
      capabilities: ["db.query", "db.insert", "db.update"]
      health_check_interval: 60
      
  gateway:
    connection_pool_size: 10
    request_timeout: 30
    retry_attempts: 3
    circuit_breaker:
      failure_threshold: 5
      recovery_timeout: 60
      
  monitoring:
    metrics_collection: true
    health_check_interval: 30
    performance_logging: true
```

## Best Practices

1. **Connection Management**: Use connection pooling for efficiency
2. **Error Handling**: Implement comprehensive error handling and retries
3. **Health Monitoring**: Continuously monitor server health
4. **Capability Discovery**: Dynamically discover and cache server capabilities
5. **Load Balancing**: Distribute requests across multiple servers
6. **Security**: Implement authentication and encryption for sensitive data
7. **Logging**: Comprehensive logging for debugging and monitoring