# Agentic Drop Zone Scripts

This directory contains the supporting scripts for the Makefile-based management system.

## Scripts Overview

### 🔧 Installation & Setup
- **`install.sh`** - Complete installation script that checks dependencies, sets up authentication, and configures the echo drop zone

### 📁 Drop Zone Management
- **`dropzone-create.sh`** - Interactive script to create new drop zones with full configuration
- **`dropzone-list.sh`** - Lists all configured drop zones with detailed information and statistics
- **`dropzone-delete.sh`** - Interactive script to safely delete drop zones with confirmation

### 🚀 Execution
- **`run-dropzone.sh`** - Runs a specific drop zone by name with isolated configuration
- **`run-all.sh`** - Runs all configured drop zones simultaneously with system monitoring

### 🧹 Maintenance
- **`clean.sh`** - Cleans up temporary files, backups, logs, and empty directories

## Features

### Color-Coded Output
All scripts use consistent color coding:
- 🔴 **Red**: Errors and critical warnings
- 🟢 **Green**: Success messages and confirmations
- 🟡 **Yellow**: Warnings and important information
- 🔵 **Blue**: General information and status
- 🟣 **Magenta**: Utilities and cleanup
- 🔵 **Cyan**: Headers and titles

### Error Handling
- Comprehensive error checking and validation
- Automatic backup creation before modifications
- Graceful failure recovery with rollback capabilities
- User-friendly error messages with suggested solutions

### Interactive Features
- Smart defaults based on current directory and existing configuration
- Input validation and confirmation prompts
- Multi-choice selections with numbered options
- Safe deletion with explicit confirmation requirements

### System Integration
- Automatic dependency checking (uv, Python, Claude CLI)
- Environment variable management and validation
- Directory creation and cleanup
- YAML configuration validation

## Usage Examples

### Quick Start
```bash
# Install and setup everything
make install

# List all drop zones
make dropzone-list

# Create a new drop zone
make dropzone

# Run a specific drop zone
make run "Echo Drop Zone"

# Run all drop zones
make run-all

# Clean up temporary files
make clean
```

### Advanced Usage
```bash
# Force cleanup without confirmation
./scripts/clean.sh --force

# Create drop zone with custom settings
./scripts/dropzone-create.sh

# Delete drop zone with directory cleanup
./scripts/dropzone-delete.sh
```

## Architecture

### Script Structure
Each script follows a consistent pattern:
1. **Color definitions** - Consistent color scheme
2. **Helper functions** - Reusable utility functions
3. **Validation functions** - Input and system validation
4. **Main functionality** - Core script logic
5. **Error handling** - Comprehensive error management

### File Management
- **Temporary files**: `temp_*.yaml`, `temp_*.py`
- **Backup files**: `drops.yaml.backup.YYYYMMDD_HHMMSS`
- **Configuration**: `drops.yaml` (main), `.env` (environment)

### Integration Points
- **Makefile**: All scripts are called from make targets
- **Python integration**: YAML parsing and validation
- **uv integration**: Dependency management and script execution
- **Claude CLI**: Authentication and API key management

## Future Enhancements

### Planned Features
- **tmux integration**: Session management for multiple drop zones
- **Logging system**: Structured logging with rotation
- **Configuration templates**: Pre-built drop zone templates
- **Health monitoring**: System resource and performance monitoring
- **Remote management**: API for remote drop zone management

### Extensibility
The script architecture is designed for easy extension:
- Add new scripts following the existing pattern
- Extend Makefile with new targets
- Integrate with external tools and services
- Support additional agent types and configurations

## Troubleshooting

### Common Issues
1. **Permission errors**: Ensure scripts are executable (`chmod +x scripts/*.sh`)
2. **YAML validation**: Check syntax with `python3 -c "import yaml; yaml.safe_load(open('drops.yaml'))"`
3. **Missing dependencies**: Run `make install` to check and install requirements
4. **Authentication issues**: Verify API keys in `.env` file

### Debug Mode
Enable debug output by setting environment variable:
```bash
export DEBUG=1
make dropzone-list
```

### Log Files
Scripts create minimal logs, but you can redirect output:
```bash
make install 2>&1 | tee install.log
```