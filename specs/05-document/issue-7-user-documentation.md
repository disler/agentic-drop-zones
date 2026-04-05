# Agentic Drop Zone User Documentation

## Overview
The Agentic Drop Zone is an automated file processing system that monitors directories and triggers AI agents (Claude Code, Gemini CLI) when files are dropped. This system allows you to create powerful automated workflows by simply dropping files into configured directories.

## Quick Start Guide

### 1. Installation
```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone <repository-url>
cd agentic-drop-zones
```

### 2. Environment Setup
Configure your environment variables by creating a `.env` file:

```bash
# Required for Claude Code agent
export ANTHROPIC_API_KEY="your-claude-api-key"
export CLAUDE_CODE_PATH="claude"  # or full path to claude cli

# Optional for enhanced features
export REPLICATE_API_TOKEN="your-replicate-token"  # For image generation
```

### 3. Configure MCP Tools (Optional but Recommended)
```bash
# Copy and edit MCP configuration for Claude Code
cp .mcp.json.sample .mcp.json
# Edit .mcp.json with your API keys (Replicate, etc.)

# Copy and edit MCP configuration for Gemini CLI
cp .gemini/settings.json.sample .gemini/settings.json
# Edit settings.json with your API keys
```

### 4. Run the System
```bash
# Start the agentic drop zone
uv run sfs_agentic_drop_zone.py
```

The system will start monitoring configured directories and display a beautiful console interface showing active zones and their status.

## Using Pre-configured Workflows

### 🎨 Image Generation Zone
**Purpose**: Generate images from text prompts using AI models

**How to use**:
1. Create or find a text file with your image prompts
2. Copy the file to `generate_images_zone/` directory
3. The system will automatically:
   - Read your prompts
   - Generate high-quality images using Replicate AI
   - Save images with descriptive names
   - Archive your original prompt file
   - Open the output directory

**Example prompt file** (`my_images.txt`):
```text
A serene mountain landscape at sunrise with mist
A futuristic city skyline with neon lights
A cozy coffee shop interior with warm lighting
```

### 🖼️ Image Editing Zone
**Purpose**: Edit existing images using AI

**How to use**:
1. Create a text file with image URLs/paths and editing instructions
2. Drop it in `edit_images_zone/`
3. The system will process your image edits automatically

**Example edit file** (`edit_requests.txt`):
```text
Image: https://example.com/photo.jpg
Edit: Add a sunset filter and increase warmth

Image: ./local_photo.png
Edit: Remove background and make transparent
```

### 📊 Training Data Generation Zone
**Purpose**: Analyze data patterns and generate synthetic training data

**How to use**:
1. Drop CSV or JSONL files into `training_data_zone/`
2. The system will:
   - Analyze your data patterns
   - Generate additional synthetic rows
   - Append new data efficiently
   - Preserve your original data

**Supported formats**:
- `*.csv` - Comma-separated values
- `*.jsonl` - JSON Lines format

### 🎙️ Morning Debrief Zone
**Purpose**: Transcribe and analyze audio recordings

**Requirements**: Install OpenAI Whisper first:
```bash
uv tool install openai-whisper
```

**How to use**:
1. Drop audio files into `morning_debrief_zone/`
2. Supported formats: `*.mp3`, `*.wav`, `*.m4a`, `*.flac`, `*.ogg`, `*.aac`, `*.mp4`
3. The system will:
   - Transcribe your audio using Whisper
   - Extract key priorities and ideas
   - Generate structured debrief documents
   - Archive original audio files

### 💰 Finance Categorizer Zone
**Purpose**: Categorize bank statements and financial transactions

**How to use**:
1. Export your bank statements as CSV files
2. Drop them into the finance categorizer zone
3. The system will automatically categorize transactions

## Creating Custom Workflows

### 1. Understanding Drop Zone Configuration
Edit `drops.yaml` to configure your zones:

```yaml
drop_zones:
  - name: "My Custom Zone"
    file_patterns: ["*.txt", "*.md"]           # Which files to watch
    reusable_prompt: ".claude/commands/my_prompt.md"  # Your custom prompt
    zone_dirs: ["my_custom_zone"]              # Directory to monitor
    events: ["created"]                        # When to trigger (created/modified/deleted)
    agent: "claude_code"                       # Which agent to use
    model: "sonnet"                           # AI model
    mcp_server_file: ".mcp.json"              # MCP tools (optional)
    create_zone_dir_if_not_exists: true       # Auto-create directory
    color: "bright_cyan"                      # Console color theme
```

### 2. Creating Custom Prompts
Create your prompt template in `.claude/commands/my_prompt.md`:

```markdown
---
name: My Custom Workflow
description: Description of what this workflow does
---

# My Custom Workflow

Process the file at: {{FILE_PATH}}

## Instructions
1. Analyze the file content
2. Perform your custom logic
3. Generate output as needed

## Variables
- FILE_PATH: The path to the dropped file
```

### 3. Testing Your Custom Zone
1. Create your zone directory: `mkdir my_custom_zone`
2. Start the system: `uv run sfs_agentic_drop_zone.py`
3. Drop a test file: `cp test.txt my_custom_zone/`
4. Watch the magic happen in your console!

## Agent Selection Guide

### Claude Code (Recommended)
- **Best for**: Complex tasks, tool usage, highest quality output
- **Features**: Full MCP tool integration, streaming responses, file system access
- **Models**: `sonnet` (default), `opus`, `haiku`
- **Setup**: Requires `ANTHROPIC_API_KEY`

### Gemini CLI
- **Best for**: Quick tasks, alternative to Claude
- **Features**: Sandboxed execution, auto-approval mode
- **Models**: `gemini-2.5-pro` (default), `gemini-2.5-flash`
- **Setup**: Requires Google AI API access

### Choosing the Right Agent
- **Use Claude Code for**: File processing, code generation, complex analysis, tool usage
- **Use Gemini CLI for**: Simple text processing, when you need an alternative to Claude

## Console Interface Guide

### Understanding the Display
The console shows:
- **Zone Status**: Active zones and their configurations
- **Real-time Events**: File drops and processing status
- **Agent Responses**: Streaming AI responses in colored panels
- **Processing Queues**: Current workload and progress

### Color Coding
- **Blue**: Claude Code responses and system info
- **Green**: Success messages and completed tasks
- **Yellow**: Warnings and important notices
- **Red**: Errors and critical issues
- **Cyan**: File system events and monitoring

### Keyboard Controls
- **Ctrl+C**: Graceful shutdown with cleanup
- **Ctrl+Z**: Suspend (not recommended)

## Troubleshooting Common Issues

### Agent Not Responding
1. Check your API keys in environment variables
2. Verify internet connection
3. Check console for error messages
4. Ensure agent executables are in PATH

### Files Not Being Detected
1. Verify file patterns in `drops.yaml`
2. Check that zone directories exist
3. Ensure files match the configured patterns exactly
4. Check file permissions

### MCP Tools Not Working
1. Verify `.mcp.json` configuration
2. Check that all required API keys are set
3. Ensure MCP servers are properly configured
4. Review MCP server logs for errors

### Performance Issues
1. Avoid dropping too many files simultaneously
2. Consider the planned multi-processing improvements
3. Monitor system resources during processing
4. Use appropriate models for your tasks (haiku for speed, sonnet for quality)

## Best Practices

### File Organization
- Use descriptive filenames for your dropped files
- Keep original files as backups before dropping
- Organize output by date/time when possible

### Prompt Engineering
- Be specific in your custom prompts
- Use examples to guide AI behavior
- Test prompts thoroughly before production use

### Security Considerations
- **IMPORTANT**: Agents run with significant system permissions
- Only process trusted files from known sources
- Review generated outputs before using in production
- Keep API keys secure and rotate regularly

### Performance Optimization
- Use `haiku` model for fast, simple tasks
- Use `sonnet` model for complex, high-quality tasks
- Consider file size impacts on processing time
- Monitor queue depth during high-volume periods

## Advanced Features

### Environment Variables Reference
```bash
# Core Configuration
ANTHROPIC_API_KEY="your-claude-key"      # Required for Claude Code
CLAUDE_CODE_PATH="/path/to/claude"       # Claude CLI path
GEMINI_CLI_PATH="/path/to/gemini"        # Gemini CLI path

# Optional Integrations
REPLICATE_API_TOKEN="your-token"         # For image generation
OPENAI_API_KEY="your-key"               # For future features

# System Configuration
AGENTIC_DROP_ZONE_CONFIG="drops.yaml"   # Custom config file
DEBUG=true                              # Enable debug logging
```

### Custom MCP Integration
1. Add your MCP servers to `.mcp.json`
2. Configure authentication and permissions
3. Test MCP tools with Claude Code
4. Update your prompts to use MCP capabilities

### Batch Processing Tips
- Use consistent file naming conventions
- Process similar file types in dedicated zones
- Monitor system resources during batch operations
- Consider the upcoming queue-based processing improvements

This user documentation provides everything you need to get started with the Agentic Drop Zone system and create powerful automated workflows. For technical details and advanced configuration, refer to the technical documentation.