# Agentic Drop Zone - Docker Container Guide

## 🐳 Official Claude Code Container Setup

This guide provides a production-ready Docker container solution for the Agentic Drop Zone that properly installs and configures Claude Code CLI using official methods.

## 🚨 Key Solutions Implemented

### ✅ Fixed npm Installation Issues
- **Problem**: `npm install @anthropic-ai/claude-code` causes infinite loops in containers
- **Solution**: Uses official native binary installation via `curl -fsSL https://claude.ai/install.sh | bash`

### ✅ Proper Authentication Handling
- **Problem**: Container needs access to host `~/.claude` directory
- **Solution**: Volume mount with proper permissions: `$HOME/.claude:/home/claudeuser/.claude:rw`

### ✅ Security Best Practices
- **Non-root user**: Runs as `claudeuser` (UID 1001) for security
- **Minimal Alpine base**: Reduces attack surface and image size
- **Resource limits**: Prevents resource exhaustion
- **Health checks**: Monitors container health

### ✅ Production Optimization
- **Multi-stage builds**: Optimized for minimal final image size
- **Layer caching**: Efficient Docker build process
- **Proper .dockerignore**: Excludes unnecessary files from build context

## 📋 Prerequisites

1. **Docker & Docker Compose**: Latest versions installed
2. **Claude Authentication**: Run `claude` on host system first to authenticate
3. **Required Files**: `sfs_agentic_drop_zone.py`, `drops.yaml`, `.env`

## 🚀 Quick Start

### Option 1: Automated Setup Script
```bash
# Check prerequisites
./docker-setup.sh check

# Build and run container
./docker-setup.sh build && ./docker-setup.sh run

# Test functionality
./docker-setup.sh test

# View logs
./docker-setup.sh logs
```

### Option 2: Docker Compose (Recommended)
```bash
# Start all services
./docker-setup.sh compose

# View logs
docker-compose -f docker-compose.claude.yml logs -f

# Stop services
docker-compose -f docker-compose.claude.yml down
```

### Option 3: Manual Docker Commands
```bash
# Build image
docker build -f Dockerfile.alpine -t agentic-dropzone:latest .

# Run container
docker run -d \
  --name agentic-dropzone-claude \
  --restart unless-stopped \
  -v "$HOME/.claude:/home/claudeuser/.claude:rw" \
  -v "$(pwd)/agentic_drop_zone:/workspace/agentic_drop_zone:rw" \
  -v "$(pwd)/drops.yaml:/workspace/drops.yaml:ro" \
  -v "$(pwd)/.env:/workspace/.env:ro" \
  agentic-dropzone:latest
```

## 🏗️ Container Architecture

### Base Image: Alpine Linux 3.19
- **Size**: ~200MB (vs 1GB+ for Ubuntu-based)
- **Security**: Minimal attack surface
- **Performance**: Fast startup and low resource usage

### Claude Code Installation Method
```dockerfile
# Official native binary installation (avoids npm issues)
RUN curl -fsSL https://claude.ai/install.sh | bash
```

### Directory Structure
```
/workspace/                    # Main working directory
├── sfs_agentic_drop_zone.py  # Main application
├── drops.yaml               # Configuration
├── .env                     # Environment variables
├── agentic_drop_zone/       # Drop zones (mounted)
├── test_dropzone/          # Test files (mounted)
├── specs/                  # Specifications (mounted)
├── work/                   # Work directory (mounted)
└── processed/              # Processed files (mounted)

/home/claudeuser/.claude/      # Claude authentication (mounted)
├── .credentials.json         # Authentication tokens
├── projects/                # Project configurations
└── shell-snapshots/         # Command history
```

## 🔐 Authentication Methods Supported

### 1. Claude Console (OAuth)
- **Setup**: Authenticate on host with `claude` command
- **Container**: Automatically uses mounted credentials
- **Billing**: Requires active billing at console.anthropic.com

### 2. Claude App (Pro/Max Subscription)
- **Setup**: Login with Claude.ai Pro/Max account
- **Container**: Credentials preserved via volume mount
- **Benefits**: Unified subscription management

### 3. Enterprise API Keys
- **Setup**: Configure API keys in `.env` file
- **Container**: Environment variables passed through
- **Platforms**: AWS Bedrock, Google Vertex AI supported

## 📊 Container Monitoring

### Health Checks
```bash
# Check container health
docker ps --filter name=agentic-dropzone-claude

# View health check logs
docker inspect agentic-dropzone-claude | jq '.[0].State.Health'
```

### Resource Monitoring
```bash
# Monitor resource usage
docker stats agentic-dropzone-claude

# View container logs
docker logs -f agentic-dropzone-claude
```

### Application Logs
```bash
# Real-time logs with Docker Compose
docker-compose -f docker-compose.claude.yml logs -f agentic-dropzone

# Filter logs by service
docker-compose -f docker-compose.claude.yml logs agentic-dropzone
```

## 🛠️ Troubleshooting

### Common Issues

#### 1. Authentication Errors
```bash
# Verify Claude credentials on host
claude --help

# Check mounted credentials in container
docker exec agentic-dropzone-claude ls -la /home/claudeuser/.claude/
```

#### 2. Permission Issues
```bash
# Fix ownership of mounted directories
sudo chown -R $(id -u):$(id -g) agentic_drop_zone/ test_dropzone/

# Check container user
docker exec agentic-dropzone-claude id
```

#### 3. Build Failures
```bash
# Clean Docker cache
docker system prune -f

# Rebuild without cache
docker build --no-cache -f Dockerfile.alpine -t agentic-dropzone:latest .
```

#### 4. Network Issues
```bash
# Test Claude API connectivity
docker exec agentic-dropzone-claude curl -I https://api.anthropic.com

# Check DNS resolution
docker exec agentic-dropzone-claude nslookup claude.ai
```

### Debug Mode
```bash
# Run container interactively for debugging
docker run -it --rm \
  -v "$HOME/.claude:/home/claudeuser/.claude:rw" \
  -v "$(pwd):/workspace" \
  agentic-dropzone:latest bash

# Test Claude CLI inside container
claude --help
python3 -c "import anthropic; print('Anthropic SDK OK')"
```

## 🔧 Customization

### Environment Variables
```bash
# Custom Claude configuration
CLAUDE_CONFIG_DIR=/home/claudeuser/.claude
CLAUDE_API_KEY=your_api_key_here
ANTHROPIC_API_KEY=your_api_key_here

# Python configuration
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1

# Application configuration
DROPZONE_CONFIG_PATH=/workspace/drops.yaml
LOG_LEVEL=INFO
```

### Volume Mounts
```yaml
volumes:
  # Authentication (required)
  - ${HOME}/.claude:/home/claudeuser/.claude:rw
  
  # Application directories (required)
  - ./agentic_drop_zone:/workspace/agentic_drop_zone:rw
  - ./drops.yaml:/workspace/drops.yaml:ro
  
  # Optional: Custom configurations
  - ./custom-config:/workspace/config:ro
  - ./logs:/workspace/logs:rw
```

### Resource Limits
```yaml
deploy:
  resources:
    limits:
      memory: 2G        # Increase for large files
      cpus: '1.0'       # Increase for parallel processing
    reservations:
      memory: 512M
      cpus: '0.25'
```

## 📈 Performance Optimization

### Build Optimization
- **Multi-stage builds**: Separate build and runtime stages
- **Layer caching**: Order Dockerfile commands for optimal caching
- **Minimal dependencies**: Only install required packages

### Runtime Optimization
- **Resource limits**: Prevent resource exhaustion
- **Health checks**: Early detection of issues
- **Logging rotation**: Prevent disk space issues

### Scaling Considerations
- **Horizontal scaling**: Multiple container instances
- **Load balancing**: Distribute file processing
- **Shared storage**: Network-attached storage for large deployments

## 🔒 Security Best Practices

### Container Security
- **Non-root user**: All processes run as `claudeuser`
- **Read-only filesystem**: Application files mounted read-only
- **Resource limits**: Prevent DoS attacks
- **Network isolation**: Restricted network access

### Credential Security
- **Volume mounts**: Secure credential sharing
- **Environment variables**: For API keys (encrypted at rest)
- **Secrets management**: Docker secrets for production

### Monitoring Security
- **Audit logs**: Track all container activities
- **Health monitoring**: Detect anomalous behavior
- **Regular updates**: Keep base images updated

## 📚 Additional Resources

- [Claude Code Official Documentation](https://docs.anthropic.com/en/docs/claude-code/overview)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Alpine Linux Security](https://alpinelinux.org/about/)
- [Container Security Guide](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)

## 🆘 Support

### Getting Help
1. **Check logs**: `./docker-setup.sh logs`
2. **Test container**: `./docker-setup.sh test`
3. **Debug mode**: Run container interactively
4. **Clean rebuild**: `./docker-setup.sh cleanup --images && ./docker-setup.sh build`

### Reporting Issues
Include the following information:
- Docker version: `docker --version`
- Container logs: `docker logs agentic-dropzone-claude`
- Host Claude status: `claude --help`
- System information: `uname -a`