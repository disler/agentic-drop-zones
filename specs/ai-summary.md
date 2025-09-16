# Agentic Drop Zone - AI Summary

## Project Overview
Agentic Drop Zone is an automated file processing system that monitors directories and triggers AI agents (Claude Code, Gemini CLI, Codex CLI) when files are dropped. It's implemented as a single Python script using the uv dependency management system.

## Currently Implemented Features

### Core System Architecture
- **Single-file Python script** (`sfs_agentic_drop_zone.py`) with PEP 723 uv dependencies
- **Watchdog-based file monitoring** with configurable patterns and events
- **Multi-agent support** for Claude Code SDK, Gemini CLI, and Codex CLI (planned)
- **Async processing** with event loop integration for real-time streaming
- **YAML configuration** (`drops.yaml`) with Pydantic validation

### Agent Implementations
- **Claude Code SDK**: Full implementation with streaming responses, MCP server support, bypass permissions mode
- **Gemini CLI**: Subprocess-based implementation with line-by-line streaming, yolo and sandbox flags
- **Codex CLI**: Placeholder implementation (not yet implemented)

### Pre-configured Workflows
1. **Echo Drop Zone** - Simple file echo and archiving
2. **Image Generation Zone** - Text-to-image generation using Replicate AI
3. **Image Edit Zone** - AI-powered image editing
4. **Training Data Generation Zone** - Synthetic data generation from CSV/JSONL
5. **Morning Debrief Zone** - Audio transcription and analysis using Whisper
6. **Finance Categorizer Zone** - Bank statement categorization

### Configuration System
- **Environment variables** for API keys and CLI paths
- **Drop zone configuration** with file patterns, events, agents, models, colors
- **MCP server integration** for Claude Code tool access
- **Auto-directory creation** for non-glob patterns

### User Interface
- **Rich console output** with colored panels and streaming responses
- **Zone-specific color coding** for visual organization
- **Real-time file event monitoring** with detailed logging
- **Graceful error handling** with structured exception display

## Technical Stack
- **Python 3.11+** with async/await patterns
- **Dependencies**: claude-code-sdk, pydantic, watchdog, pyyaml, python-dotenv, rich
- **File monitoring**: Watchdog library for cross-platform file system events
- **Configuration**: Pydantic models with YAML serialization
- **UI**: Rich library for terminal formatting and panels

## Current Limitations
- **Sequential processing** - files are processed one at a time per zone
- **No queue system** - file events can be blocked during processing
- **Limited error recovery** - failed processes don't retry automatically
- **Codex CLI integration** incomplete

## Planned Improvements (from specs)
- **Multi-processing solution** with async worker pools
- **Queue-based processing** to decouple detection from processing
- **Concurrent file processing** (3+ files simultaneously)
- **Enhanced monitoring** with queue depth and worker status
- **Graceful shutdown** with queue state preservation