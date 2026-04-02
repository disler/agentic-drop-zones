# Agentic Drop Zone Technical Documentation

## System Architecture Overview

The Agentic Drop Zone is a sophisticated file monitoring and processing system built with Python, leveraging async/await patterns for high performance and concurrent operations. The system follows a modular architecture with clear separation between monitoring, processing, and agent execution layers.

### Core Architecture Diagram
```
┌─────────────────────────────────────────────────────────────────┐
│                    Agentic Drop Zone System                     │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │  File System    │    │   Processing     │    │   Agent      │ │
│  │   Monitoring    │───▶│     Queue        │───▶│  Execution   │ │
│  │                 │    │                 │    │              │ │
│  │ • Watchdog      │    │ • Async Queue   │    │ • Claude SDK │ │
│  │ • Pattern Match │    │ • Worker Pool   │    │ • Gemini CLI │ │
│  │ • Event Filter  │    │ • Priority      │    │ • Subprocess │ │
│  └─────────────────┘    └─────────────────┘    └──────────────┘ │
│            │                       │                       │     │
│            ▼                       ▼                       ▼     │
│  ┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐ │
│  │  Configuration  │    │   Rich Console   │    │  MCP Tools   │ │
│  │                 │    │                 │    │              │ │
│  │ • drops.yaml    │    │ • Streaming UI  │    │ • Replicate  │ │
│  │ • Pydantic      │    │ • Color Panels  │    │ • File Ops   │ │
│  │ • Environment   │    │ • Status View   │    │ • Web Tools  │ │
│  └─────────────────┘    └─────────────────┘    └──────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Core Dependencies
- **Python 3.11+**: Modern async/await support and type hints
- **watchdog**: Cross-platform file system monitoring
- **pydantic**: Data validation and settings management
- **rich**: Terminal UI with streaming support and color
- **pyyaml**: Configuration file parsing
- **python-dotenv**: Environment variable management
- **claude-code-sdk**: Native Python SDK for Claude Code integration

### Development Tools
- **uv**: Fast Python package manager and dependency resolver
- **PEP 723**: Inline script dependencies for single-file execution

## Component Architecture

### 1. File System Monitoring (`sfs_agentic_drop_zone.py`)

#### DropZoneHandler Class
```python
class DropZoneHandler(FileSystemEventHandler):
    """Handles file system events and triggers agent processing"""
    
    def __init__(self, drop_zone_config, agents_instance):
        self.config = drop_zone_config
        self.agents = agents_instance
    
    def on_created(self, event):
        """Process file creation events"""
        if self.matches_pattern(event.src_path):
            self.enqueue_processing(event.src_path)
    
    def matches_pattern(self, file_path):
        """Check if file matches configured patterns"""
        return any(fnmatch.fnmatch(file_path, pattern) 
                  for pattern in self.config.file_patterns)
```

**Key Features**:
- **Event Filtering**: Only processes files matching configured patterns
- **Pattern Matching**: Supports glob patterns like `*.txt`, `*.json`
- **Event Types**: Handles create, modify, delete, move events
- **Non-blocking**: Enqueues files for processing without blocking monitoring

### 2. Processing Queue System (Planned Enhancement)

#### ProcessingQueue Class
```python
class ProcessingQueue:
    """Async queue with priority and backpressure support"""
    
    def __init__(self, max_size=100):
        self.queue = asyncio.Queue(maxsize=max_size)
        self.pending = 0
        self.processing = 0
        self.completed = 0
    
    async def enqueue(self, item, priority=0):
        """Add item to queue with optional priority"""
        await self.queue.put((priority, item))
        self.pending += 1
    
    async def dequeue(self):
        """Get next item from queue"""
        priority, item = await self.queue.get()
        self.pending -= 1
        self.processing += 1
        return item
```

#### WorkerPool Class
```python
class WorkerPool:
    """Fixed-size async worker pool for concurrent processing"""
    
    def __init__(self, size=3, queue=None, agents=None):
        self.size = size
        self.queue = queue
        self.agents = agents
        self.workers = []
    
    async def start_workers(self):
        """Start all worker tasks"""
        for i in range(self.size):
            worker = asyncio.create_task(self.worker_loop(f"worker-{i}"))
            self.workers.append(worker)
    
    async def worker_loop(self, worker_id):
        """Main worker processing loop"""
        while True:
            try:
                item = await self.queue.dequeue()
                await self.agents.process_file(item)
            except Exception as e:
                logger.error(f"Worker {worker_id} error: {e}")
```

### 3. Agent Execution Layer

#### Claude Code SDK Integration
```python
class ClaudeCodeAgent:
    """Native Python SDK integration with streaming support"""
    
    async def process_file(self, file_path, prompt_template, config):
        """Process file using Claude Code SDK"""
        options = ClaudeCodeOptions(
            permission_mode="bypassPermissions",
            model=config.model,
            mcp_servers=config.mcp_server_file
        )
        
        async with ClaudeSDKClient(options=options) as client:
            prompt = self.prepare_prompt(prompt_template, file_path)
            await client.query(prompt)
            
            async for message in client.receive_response():
                self.display_streaming_response(message)
```

#### Gemini CLI Integration
```python
class GeminiAgent:
    """Subprocess-based CLI integration with streaming"""
    
    async def process_file(self, file_path, prompt_template, config):
        """Process file using Gemini CLI subprocess"""
        cmd = [
            "gemini", "--yolo", "--sandbox",
            "--model", config.model,
            "--prompt-file", prompt_file
        ]
        
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        async for line in self.stream_output(process.stdout):
            self.display_line(line)
```

### 4. Configuration Management

#### Pydantic Models
```python
class DropZoneConfig(BaseModel):
    """Validated configuration for drop zones"""
    name: str
    file_patterns: List[str]
    reusable_prompt: str
    zone_dirs: List[str]
    events: List[str] = ["created"]
    agent: str = "claude_code"
    model: str = "sonnet"
    mcp_server_file: Optional[str] = None
    create_zone_dir_if_not_exists: bool = True
    color: str = "bright_blue"

class SystemConfig(BaseModel):
    """System-wide configuration"""
    drop_zones: List[DropZoneConfig]
    processing: Optional[ProcessingConfig] = None

class ProcessingConfig(BaseModel):
    """Processing system configuration"""
    max_workers: int = 3
    queue_size: int = 100
    timeout: int = 300
```

### 5. User Interface Layer

#### Rich Console Integration
```python
class ConsoleUI:
    """Rich console interface with streaming support"""
    
    def __init__(self):
        self.console = Console()
        self.live = Live(console=self.console, refresh_per_second=4)
    
    def display_zone_status(self, zones):
        """Display active zones and their status"""
        table = Table(title="Active Drop Zones")
        table.add_column("Zone")
        table.add_column("Status")
        table.add_column("Files Processed")
        
        for zone in zones:
            table.add_row(
                zone.name,
                "🟢 Active" if zone.active else "🔴 Inactive",
                str(zone.processed_count)
            )
        
        return Panel(table, border_style="bright_blue")
    
    def display_streaming_response(self, message, zone_color):
        """Display agent response in colored panel"""
        panel = Panel(
            message.content,
            title=f"🤖 {message.agent}",
            border_style=zone_color
        )
        self.console.print(panel)
```

## Data Flow Architecture

### 1. File Detection Flow
```
File Drop → Watchdog Event → Pattern Match → Event Queue → Handler → Processing Queue
```

### 2. Processing Flow
```
Processing Queue → Worker Pool → Agent Selection → Prompt Preparation → AI Processing → Response Streaming → Cleanup
```

### 3. Configuration Flow
```
Environment Variables → YAML Config → Pydantic Validation → Runtime Config → Agent Options
```

## Integration Points

### 1. MCP (Model Context Protocol) Integration
The system supports MCP servers for extending AI agent capabilities:

```json
{
  "servers": {
    "replicate": {
      "command": "uvx",
      "args": ["mcp-replicate"],
      "env": {
        "REPLICATE_API_TOKEN": "${REPLICATE_API_TOKEN}"
      }
    },
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed"]
    }
  }
}
```

### 2. Claude Code SDK Integration
Native Python SDK providing:
- **Streaming Responses**: Real-time output display
- **Tool Access**: File system, web browsing, code execution
- **Permission Management**: Configurable safety levels
- **MCP Support**: External tool integration

### 3. Gemini CLI Integration
Subprocess-based integration with:
- **Sandboxing**: Safe execution environment
- **Auto-approval**: YOLO mode for automated workflows
- **Line-by-line Streaming**: Real-time output processing

## Performance Characteristics

### Current Performance (Single-threaded)
- **File Detection**: <10ms per event
- **Processing**: 30-120 seconds per file (AI-dependent)
- **Memory Usage**: ~50-100MB base + AI model memory
- **Concurrent Files**: 1 per zone (blocking)

### Planned Performance (Multi-processing)
- **Concurrent Processing**: 3+ files simultaneously
- **Queue Depth**: 100+ files buffered
- **Worker Scaling**: Configurable worker pool size
- **Memory Usage**: ~200-500MB with worker pool

## Security Considerations

### Agent Permissions
- **Claude Code**: Runs with `bypassPermissions` mode
  - Full file system access
  - Network access
  - Code execution capabilities
  - MCP tool access
- **Gemini CLI**: Runs with sandbox restrictions
  - Limited to sandbox directory
  - Auto-approval for approved actions

### File Processing Safety
- **Input Validation**: File pattern matching prevents unexpected files
- **Prompt Injection**: Template-based prompts reduce injection risks
- **Error Isolation**: Failed processing doesn't crash monitoring
- **Resource Limits**: Timeout mechanisms prevent runaway processes

### Configuration Security
- **Environment Variables**: Sensitive data kept out of config files
- **File Permissions**: Restricted access to configuration files
- **API Key Management**: Secure storage and rotation practices

## Monitoring and Observability

### Console Metrics
- **Queue Depth**: Pending/processing/completed files
- **Worker Status**: Active workers and their current tasks
- **Processing Times**: Average and recent processing durations
- **Error Rates**: Failed processing attempts and error types

### Logging Strategy
```python
logger = logging.getLogger("agentic_drop_zone")
logger.setLevel(logging.INFO)

# File processing events
logger.info(f"Processing file: {file_path}")
logger.info(f"Agent: {agent_name}, Model: {model_name}")
logger.info(f"Processing completed in {duration:.2f}s")

# Error logging
logger.error(f"Processing failed: {error_message}")
logger.error(f"Worker crash: {worker_id}")
```

## Error Handling and Recovery

### Error Categories
1. **File System Errors**: Permission denied, file not found
2. **Agent Errors**: API failures, timeout, invalid responses
3. **Configuration Errors**: Invalid YAML, missing required fields
4. **Network Errors**: API connectivity, MCP server failures

### Recovery Strategies
```python
async def process_with_retry(item, max_retries=3):
    """Process item with exponential backoff retry"""
    for attempt in range(max_retries):
        try:
            return await self.process_item(item)
        except RetryableError as e:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(2 ** attempt)
        except FatalError:
            raise  # Don't retry fatal errors
```

## Extension Points

### 1. Custom Agents
Implement the agent interface:
```python
class CustomAgent:
    async def process_file(self, file_path, prompt_template, config):
        """Custom agent implementation"""
        pass
```

### 2. Custom MCP Servers
Add new capabilities:
- Database integration
- External API access
- Custom file processing tools
- Specialized AI models

### 3. Custom UI Components
Extend the Rich console interface:
- Custom panels for specific workflows
- Advanced monitoring dashboards
- Real-time performance graphs

This technical documentation provides the foundation for understanding, maintaining, and extending the Agentic Drop Zone system.