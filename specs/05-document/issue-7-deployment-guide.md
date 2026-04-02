# Agentic Drop Zone Deployment Guide

## Prerequisites

### System Requirements
- **Operating System**: Linux, macOS, or Windows with WSL2
- **Python**: Version 3.11 or higher
- **Memory**: Minimum 4GB RAM (8GB recommended for concurrent processing)
- **Storage**: 1GB free space for system, additional space for processed files
- **Network**: Internet connection for AI model APIs

### Software Dependencies
- **uv**: Python package manager and runtime
- **Git**: Version control (for installation from repository)
- **Terminal/Shell**: Bash or compatible shell environment

## Installation Methods

### Method 1: Direct Installation (Recommended)

#### Step 1: Install uv Package Manager
```bash
# On Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Verify installation
uv --version
```

#### Step 2: Clone Repository
```bash
git clone https://github.com/your-org/agentic-drop-zones.git
cd agentic-drop-zones
```

#### Step 3: Verify Dependencies
The system uses PEP 723 inline dependencies. Verify the main script has the required dependencies:

```bash
head -n 20 sfs_agentic_drop_zone.py
```

You should see a dependencies block like:
```python
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "claude-code-sdk",
#     "pydantic",
#     "watchdog",
#     "pyyaml",
#     "python-dotenv",
#     "rich",
# ]
# ///
```

### Method 2: Development Installation

#### Step 1: Create Virtual Environment
```bash
# Clone repository
git clone https://github.com/your-org/agentic-drop-zones.git
cd agentic-drop-zones

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies manually
pip install claude-code-sdk pydantic watchdog pyyaml python-dotenv rich
```

## Configuration Setup

### Step 1: Environment Variables
Create a `.env` file in the project root:

```bash
# Copy example environment file
cp .env.example .env

# Edit with your API keys
nano .env
```

Required environment variables:
```bash
# Claude Code API (Required)
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here

# Optional: Agent paths (auto-detected if installed globally)
CLAUDE_CODE_PATH=claude
GEMINI_CLI_PATH=gemini

# Optional: Additional integrations
REPLICATE_API_TOKEN=r8_your-replicate-token
OPENAI_API_KEY=sk-your-openai-key

# Optional: System configuration
DEBUG=false
LOG_LEVEL=INFO
```

### Step 2: MCP Server Configuration (Optional)
```bash
# Copy and customize MCP configuration for Claude Code
cp .mcp.json.sample .mcp.json

# Edit with your API keys
nano .mcp.json
```

Example `.mcp.json`:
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
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "./workspace"]
    }
  }
}
```

### Step 3: Gemini CLI Configuration (Optional)
```bash
# Create Gemini configuration directory
mkdir -p .gemini

# Copy and customize Gemini settings
cp .gemini/settings.json.sample .gemini/settings.json

# Edit with your configuration
nano .gemini/settings.json
```

### Step 4: Drop Zone Configuration
The system comes with pre-configured drop zones. Customize `drops.yaml` if needed:

```bash
# Review default configuration
cat drops.yaml

# Customize as needed
nano drops.yaml
```

## Agent Installation

### Claude Code Installation
```bash
# Install Claude Code CLI (if not already installed)
# Visit: https://docs.anthropic.com/en/docs/claude-code/installation
# Follow platform-specific instructions

# Verify installation
claude --version

# Test authentication
claude auth login
```

### Gemini CLI Installation (Optional)
```bash
# Install Gemini CLI
npm install -g @google/generative-ai-cli

# Or using alternative methods per Google's documentation

# Verify installation
gemini --version

# Setup authentication
gemini auth login
```

### Additional Tools Installation

#### For Audio Processing (Morning Debrief Zone)
```bash
# Install OpenAI Whisper
uv tool install openai-whisper

# Verify installation
whisper --help
```

#### For MCP Servers
```bash
# Install Replicate MCP server
uvx mcp-replicate --version

# Install filesystem MCP server
npm install -g @modelcontextprotocol/server-filesystem
```

## Directory Structure Setup

### Create Drop Zone Directories
```bash
# Create all configured drop zone directories
mkdir -p agentic_drop_zone/{echo_zone,generate_images_zone,edit_images_zone,training_data_zone,morning_debrief_zone,finance_categorizer_zone}

# Verify directory structure
tree agentic_drop_zone/
```

Expected structure:
```
agentic_drop_zone/
├── echo_zone/
├── generate_images_zone/
├── edit_images_zone/
├── training_data_zone/
├── morning_debrief_zone/
└── finance_categorizer_zone/
```

### Create Output Directories
```bash
# Create output directories for processed files
mkdir -p output/{images,audio,data,documents}

# Create archive directory
mkdir -p archive
```

## Deployment Verification

### Step 1: Run Configuration Test
```bash
# Test configuration loading
uv run -c 'import yaml; print(yaml.safe_load(open("drops.yaml")))'
```

### Step 2: Run Agent Tests
```bash
# Test Claude Code connection
claude --version
echo "Hello Claude" | claude

# Test Gemini CLI connection (if installed)
gemini --version
```

### Step 3: Run System Test
```bash
# Start the system in test mode
uv run sfs_agentic_drop_zone.py
```

You should see output like:
```
🚀 Agentic Drop Zone Started
📁 Monitoring zones:
   • Echo Zone: agentic_drop_zone/echo_zone
   • Image Generation Zone: agentic_drop_zone/generate_images_zone
   • Morning Debrief Zone: agentic_drop_zone/morning_debrief_zone
🎯 Ready for file drops...
```

### Step 4: Test File Processing
```bash
# In a separate terminal, test file processing
echo "Hello, this is a test file" > test.txt
cp test.txt agentic_drop_zone/echo_zone/
```

Observe the console output for processing confirmation.

## Production Deployment

### Systemd Service (Linux)
Create a systemd service for automatic startup:

```bash
# Create service file
sudo nano /etc/systemd/system/agentic-drop-zone.service
```

Service configuration:
```ini
[Unit]
Description=Agentic Drop Zone File Processing System
After=network.target
StartLimitIntervalSec=0

[Service]
Type=simple
Restart=always
RestartSec=1
User=your-username
WorkingDirectory=/path/to/agentic-drop-zones
Environment=PATH=/home/your-username/.cargo/bin:/usr/local/bin:/usr/bin:/bin
EnvironmentFile=/path/to/agentic-drop-zones/.env
ExecStart=/home/your-username/.cargo/bin/uv run sfs_agentic_drop_zone.py
StandardOutput=journal
StandardError=journal
SyslogIdentifier=agentic-drop-zone

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable agentic-drop-zone

# Start service
sudo systemctl start agentic-drop-zone

# Check status
sudo systemctl status agentic-drop-zone

# View logs
sudo journalctl -u agentic-drop-zone -f
```

### Docker Deployment (Optional)
Create a Dockerfile:

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy application files
COPY . .

# Create drop zone directories
RUN mkdir -p agentic_drop_zone/{echo_zone,generate_images_zone,edit_images_zone,training_data_zone,morning_debrief_zone,finance_categorizer_zone}

# Expose volumes for drop zones and output
VOLUME ["/app/agentic_drop_zone", "/app/output", "/app/archive"]

# Run the application
CMD ["uv", "run", "sfs_agentic_drop_zone.py"]
```

Build and run:
```bash
# Build Docker image
docker build -t agentic-drop-zone .

# Run with volume mounts
docker run -d \
  --name agentic-drop-zone \
  --env-file .env \
  -v $(pwd)/agentic_drop_zone:/app/agentic_drop_zone \
  -v $(pwd)/output:/app/output \
  -v $(pwd)/archive:/app/archive \
  agentic-drop-zone
```

## Security Considerations

### File System Permissions
```bash
# Set appropriate permissions for drop zone directories
chmod 755 agentic_drop_zone/*
chmod 755 output archive

# Ensure configuration files are secure
chmod 600 .env
chmod 600 .mcp.json
```

### API Key Security
- Store API keys in environment variables, not configuration files
- Use restricted API keys when possible
- Rotate API keys regularly
- Monitor API usage for unexpected activity

### Network Security
- Run behind a firewall if exposed to network
- Consider VPN access for remote management
- Monitor network traffic for unusual patterns

### Process Security
- Run as non-root user
- Consider sandboxing for enhanced security
- Monitor resource usage
- Implement log rotation

## Monitoring and Maintenance

### Log Management
```bash
# Create log directory
mkdir -p logs

# Configure log rotation
sudo nano /etc/logrotate.d/agentic-drop-zone
```

Logrotate configuration:
```
/path/to/agentic-drop-zones/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    create 644 your-username your-group
}
```

### Health Monitoring
Create a health check script:

```bash
#!/bin/bash
# health-check.sh

# Check if process is running
if pgrep -f "sfs_agentic_drop_zone.py" > /dev/null; then
    echo "✅ Agentic Drop Zone is running"
else
    echo "❌ Agentic Drop Zone is not running"
    exit 1
fi

# Check API connectivity
if curl -s https://api.anthropic.com/v1/health > /dev/null; then
    echo "✅ Claude API is accessible"
else
    echo "⚠️  Claude API may not be accessible"
fi

# Check disk space
USAGE=$(df -h . | awk 'NR==2{print $5}' | sed 's/%//')
if [ $USAGE -gt 90 ]; then
    echo "⚠️  Disk usage is high: ${USAGE}%"
else
    echo "✅ Disk usage is normal: ${USAGE}%"
fi
```

### Performance Monitoring
```bash
# Monitor resource usage
htop -p $(pgrep -f sfs_agentic_drop_zone.py)

# Monitor file processing
watch -n 1 'find agentic_drop_zone/ -type f | wc -l'

# Monitor log files
tail -f logs/agentic-drop-zone.log
```

## Troubleshooting

### Common Issues

#### System Won't Start
1. Check Python version: `python3 --version`
2. Verify uv installation: `uv --version`
3. Check environment variables: `cat .env`
4. Review configuration: `uv run -c 'import yaml; yaml.safe_load(open("drops.yaml"))'`

#### Files Not Being Processed
1. Verify file patterns in `drops.yaml`
2. Check directory permissions
3. Ensure files match patterns exactly
4. Review console output for errors

#### Agent Errors
1. Check API key validity
2. Verify agent installation
3. Test agent independently
4. Check network connectivity

#### Performance Issues
1. Monitor system resources
2. Check for large files being processed
3. Consider implementing the multi-processing enhancement
4. Review and optimize prompts

### Getting Help
- Check the console output for detailed error messages
- Review log files in the `logs/` directory
- Verify all prerequisites are installed correctly
- Test individual components separately

This deployment guide provides everything needed to successfully deploy and maintain the Agentic Drop Zone system in any environment.