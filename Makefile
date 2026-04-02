# Agentic Drop Zone Makefile
# Provides user-friendly commands for managing drop zones and running the system

# Default target
.DEFAULT_GOAL := help

# Phony targets
.PHONY: help install dropzone dropzone-list dropzone-delete run run-all clean gh-issues gh-issues-list gh-issues-delete gh-run gh-run-all gh-issues-debug gh-issues-test gh-issues-labels gh-issues-reset gh-issues-create container-build container-run container-run-all container-stop container-logs container-status container-clean container-official-setup container-official-check container-official-test container-official-status container-official-logs container-official-clean

# Help target - displays available commands
help:
	@printf "\033[1m\033[36m🚀 Agentic Drop Zone Management\033[0m\n"
	@printf "\033[36m═══════════════════════════════════════\033[0m\n"
	@printf "\n"
	@printf "\033[1m\033[37mInstallation:\033[0m\n"
	@printf "  \033[32mmake install\033[0m          - Install dependencies, setup authentication, and configure echo drop zone\n"
	@printf "\n"
	@printf "\033[1m\033[37mDrop Zone Management:\033[0m\n"
	@printf "  \033[32mmake dropzone\033[0m         - Create a new drop zone interactively\n"
	@printf "  \033[32mmake dropzone-list\033[0m    - List all configured drop zones\n"
	@printf "  \033[32mmake dropzone-delete\033[0m  - Delete a drop zone interactively\n"
	@printf "\n"
	@printf "\033[1m\033[37mRunning:\033[0m\n"
	@printf "  \033[32mmake run\033[0m \033[33m<name>\033[0m       - Run a specific drop zone by name\n"
	@printf "  \033[32mmake run-all\033[0m          - Run all configured drop zones\n"
	@printf "\n"
	@printf "\033[1m\033[37mGitHub Issues Monitor:\033[0m\n"
	@printf "  \033[32mmake gh-issues\033[0m        - Create a new GitHub issue monitor interactively\n"
	@printf "  \033[32mmake gh-issues-list\033[0m   - List all configured GitHub issue monitors\n"
	@printf "  \033[32mmake gh-issues-delete\033[0m - Delete a GitHub issue monitor interactively\n"
	@printf "  \033[32mmake gh-run\033[0m \033[33m<name>\033[0m     - Run a specific GitHub issue monitor by name\n"
	@printf "  \033[32mmake gh-run-all\033[0m       - Run all configured GitHub issue monitors\n"
	@printf "  \033[32mmake gh-issues-debug\033[0m  - Debug GitHub issues configuration and repository\n"
	@printf "  \033[32mmake gh-issues-test\033[0m   - Create a test issue for monitoring\n"
	@printf "  \033[32mmake gh-issues-create\033[0m - Create a meaningful test issue for workflow\n"
	@printf "  \033[32mmake gh-issues-labels\033[0m - Create required labels in repository\n"
	@printf "  \033[32mmake gh-issues-reset\033[0m \033[33m<num>\033[0m - Reset issue to workflow start\n"
	@printf "\n"
	@printf "\033[1m\033[37mContainer Management:\033[0m\n"
	@printf "  \033[32mmake container-build\033[0m          - Build the official Docker container\n"
	@printf "  \033[32mmake container-run\033[0m            - Run the official container with proper volumes and limits\n"
	@printf "  \033[32mmake container-run-all\033[0m        - Build and run container (complete setup)\n"
	@printf "  \033[32mmake container-stop\033[0m           - Stop the running official container\n"
	@printf "  \033[32mmake container-logs\033[0m           - Show container logs (follow mode)\n"
	@printf "  \033[32mmake container-status\033[0m         - Show container resource usage and status\n"
	@printf "  \033[32mmake container-clean\033[0m          - Stop and remove container, clean up images\n"
	@printf "\n"
	@printf "\033[1m\033[37mOfficial Docker Setup:\033[0m\n"
	@printf "  \033[32mmake container-official-setup\033[0m  - Complete official Claude CLI container setup\n"
	@printf "  \033[32mmake container-official-check\033[0m  - Check prerequisites for official setup\n"
	@printf "  \033[32mmake container-official-test\033[0m   - Test official container functionality\n"
	@printf "  \033[32mmake container-official-status\033[0m - Show official container status\n"
	@printf "  \033[32mmake container-official-logs\033[0m   - Follow official container logs\n"
	@printf "  \033[32mmake container-official-clean\033[0m  - Clean up official container and images\n"
	@printf "\n"
	@printf "\033[1m\033[37mUtilities:\033[0m\n"
	@printf "  \033[32mmake clean\033[0m            - Clean up temporary files and directories\n"
	@printf "  \033[32mmake help\033[0m             - Show this help message\n"
	@printf "\n"

# Install dependencies, setup authentication, and configure echo drop zone
install:
	@printf "\033[36m🔧 Installing Agentic Drop Zone...\033[0m\n"
	@./scripts/install.sh

# Create a new drop zone interactively
dropzone:
	@printf "\033[36m📁 Creating new drop zone...\033[0m\n"
	@./scripts/dropzone-create.sh

# List all configured drop zones
dropzone-list:
	@printf "\033[36m📋 Listing drop zones...\033[0m\n"
	@./scripts/dropzone-list.sh

# Delete a drop zone interactively
dropzone-delete:
	@printf "\033[36m🗑️  Deleting drop zone...\033[0m\n"
	@./scripts/dropzone-delete.sh

# Run a specific drop zone by name
run:
	@if [ -z "$(filter-out $@,$(MAKECMDGOALS))" ]; then \
		printf "\033[31m❌ Error: Please specify a drop zone name\033[0m\n"; \
		printf "\033[90mUsage: \033[32mmake run\033[0m \033[33m<dropzone_name>\033[0m\n"; \
		printf "\033[90mUse '\033[32mmake dropzone-list\033[0m' to see available drop zones\033[0m\n"; \
		exit 1; \
	fi
	@printf "\033[36m🚀 Running drop zone: \033[33m$(filter-out $@,$(MAKECMDGOALS))\033[0m\n"
	@./scripts/run-dropzone.sh "$(filter-out $@,$(MAKECMDGOALS))"

# Run all configured drop zones
run-all:
	@printf "\033[36m🚀 Running all drop zones...\033[0m\n"
	@./scripts/run-all.sh

# Clean up temporary files and directories
clean:
	@printf "\033[36m🧹 Cleaning up...\033[0m\n"
	@./scripts/clean.sh

# Create a new GitHub issue monitor interactively
gh-issues:
	@printf "\033[36m📋 Creating new GitHub issue monitor...\033[0m\n"
	@./scripts/gh-issues-create.sh

# List all configured GitHub issue monitors
gh-issues-list:
	@printf "\033[36m📋 Listing GitHub issue monitors...\033[0m\n"
	@./scripts/gh-issues-list.sh

# Delete a GitHub issue monitor interactively
gh-issues-delete:
	@printf "\033[36m🗑️  Deleting GitHub issue monitor...\033[0m\n"
	@./scripts/gh-issues-delete.sh

# Run a specific GitHub issue monitor by name
gh-run:
	@if [ -z "$(filter-out $@,$(MAKECMDGOALS))" ]; then \
		printf "\033[31m❌ Error: Please specify a GitHub issue monitor name\033[0m\n"; \
		printf "\033[90mUsage: \033[32mmake gh-run\033[0m \033[33m<monitor_name>\033[0m\n"; \
		printf "\033[90mUse '\033[32mmake gh-issues-list\033[0m' to see available monitors\033[0m\n"; \
		exit 1; \
	fi
	@printf "\033[36m🚀 Running GitHub issue monitor: \033[33m$(filter-out $@,$(MAKECMDGOALS))\033[0m\n"
	@./scripts/gh-run-monitor.sh "$(filter-out $@,$(MAKECMDGOALS))"

# Run all configured GitHub issue monitors
gh-run-all:
	@printf "\033[36m🚀 Running all GitHub issue monitors...\033[0m\n"
	@./scripts/gh-run-all.sh

# Debug GitHub issues configuration and repository
gh-issues-debug:
	@printf "\033[36m🔍 Debugging GitHub issues configuration...\033[0m\n"
	@./scripts/gh-issues-debug.sh

# Create a test issue for monitoring
gh-issues-test:
	@printf "\033[36m🧪 Creating test GitHub issue...\033[0m\n"
	@./scripts/gh-issues-create-test.sh

# Create required labels in repository
gh-issues-labels:
	@printf "\033[36m🏷️  Creating GitHub labels...\033[0m\n"
	@./scripts/gh-issues-create-labels.sh

# Reset issue to workflow start
gh-issues-reset:
	@if [ -z "$(filter-out $@,$(MAKECMDGOALS))" ]; then \
		printf "\033[31m❌ Error: Please specify an issue number\033[0m\n"; \
		printf "\033[90mUsage: \033[32mmake gh-issues-reset\033[0m \033[33m<issue_number>\033[0m\n"; \
		printf "\033[90mExample: \033[32mmake gh-issues-reset 6\033[0m\n"; \
		exit 1; \
	fi
	@printf "\033[36m🔄 Resetting GitHub issue...\033[0m\n"
	@./scripts/gh-issues-reset.sh "$(filter-out $@,$(MAKECMDGOALS))"

# Create a meaningful test issue for workflow
gh-issues-create:
	@printf "\033[36m🎯 Creating meaningful test issue...\033[0m\n"
	@./scripts/gh-issues-create-meaningful.sh

# Container Management Commands

# Build the official Docker container
container-build:
	@printf "\033[36m🐳 Building official Docker container...\033[0m\n"
	@docker build -f Dockerfile.official -t agentic-dropzone:official .
	@printf "\033[32m✅ Container built successfully\033[0m\n"

# Run the official container with proper volumes and limits
container-run:
	@printf "\033[36m🚀 Starting official container...\033[0m\n"
	@mkdir -p container_output container_logs host_dropzone_echo
	@mkdir -p "/home/nic/Development/passive-income/ai-workforce/.dropzone" || true
	@mkdir -p "/home/nic/Development/passive-income/ai-workforce" || true
	@docker stop agentic-dropzone-official 2>/dev/null || true
	@docker rm agentic-dropzone-official 2>/dev/null || true
	@docker run -d \
		--name agentic-dropzone-official \
		--memory=8g \
		--cpus=6 \
		-v "$(PWD):/workspace" \
		-v "$(HOME)/.claude:/home/claudeuser/.claude:ro" \
		-v "/home/nic/Development/passive-income/ai-workforce/.dropzone:/home/nic/Development/passive-income/ai-workforce/.dropzone" \
		-e "ANTHROPIC_API_KEY=$(ANTHROPIC_API_KEY)" \
		-e "TERM=dumb" \
		-e "CI=true" \
		agentic-dropzone:official
	@printf "\033[32m✅ Container started successfully\033[0m\n"
	@printf "\033[33m📁 Drop files into:\033[0m\n"
	@printf "  - \033[32mhost_dropzone_echo/\033[0m for echo processing\n"
	@printf "  - \033[32m/home/nic/Development/passive-income/ai-workforce/.dropzone/\033[0m for AI workforce tasks\n"
	@printf "\033[33m📊 Monitor with:\033[0m \033[32mmake container-status\033[0m\n"

# Build and run container (complete setup)
container-run-all:
	@printf "\033[36m🚀 Complete Container Setup (Build + Run)\033[0m\n"
	@printf "\033[36m═══════════════════════════════════════\033[0m\n"
	@printf "\033[33m🔧 Step 1: Building container...\033[0m\n"
	@$(MAKE) container-build
	@printf "\n\033[33m🚀 Step 2: Starting container...\033[0m\n"
	@$(MAKE) container-run
	@printf "\n\033[32m✅ Complete setup finished!\033[0m\n"
	@printf "\033[36m═══════════════════════════════════════\033[0m\n"
	@printf "\033[1m\033[37m🎯 Ready to use:\033[0m\n"
	@printf "  \033[32mecho 'test content' > host_dropzone_echo/test.txt\033[0m\n"
	@printf "  \033[32mmake container-status\033[0m - Check status\n"
	@printf "  \033[32mmake container-logs\033[0m - Follow logs\n"

# Stop the running official container
container-stop:
	@printf "\033[36m🛑 Stopping official container...\033[0m\n"
	@docker stop agentic-dropzone-official || true
	@printf "\033[32m✅ Container stopped\033[0m\n"

# Show container logs (follow mode)
container-logs:
	@printf "\033[36m📋 Following container logs (Ctrl+C to exit)...\033[0m\n"
	@docker logs -f agentic-dropzone-official

# Show container resource usage and status
container-status:
	@printf "\033[36m📊 Container Status\033[0m\n"
	@printf "\033[36m═══════════════════\033[0m\n"
	@printf "\033[1m\033[37mContainer Info:\033[0m\n"
	@docker ps -f name=agentic-dropzone-official --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" || printf "\033[31m❌ Container not running\033[0m\n"
	@printf "\n\033[1m\033[37mResource Usage:\033[0m\n"
	@docker stats --no-stream agentic-dropzone-official 2>/dev/null || printf "\033[31m❌ Container not running\033[0m\n"
	@printf "\n\033[1m\033[37mHost Directories:\033[0m\n"
	@printf "  Echo Zone: \033[32m$(PWD)/host_dropzone_echo/\033[0m\n"
	@printf "  AI Workforce: \033[32m/home/nic/Development/passive-income/ai-workforce/.dropzone/\033[0m\n"
	@printf "  Working Dir: \033[32m/home/nic/Development/passive-income/ai-workforce/\033[0m\n"
	@printf "  Output: \033[32m$(PWD)/container_output/\033[0m\n"
	@printf "  Logs: \033[32m$(PWD)/container_logs/\033[0m\n"

# Stop and remove container, clean up images
container-clean:
	@printf "\033[36m🧹 Cleaning up containers and images...\033[0m\n"
	@docker stop agentic-dropzone-official 2>/dev/null || true
	@docker rm agentic-dropzone-official 2>/dev/null || true
	@docker rmi agentic-dropzone:official agentic-dropzone:production agentic-dropzone:latest 2>/dev/null || true
	@printf "\033[32m✅ Container cleanup completed\033[0m\n"

# Official Docker Setup Integration Commands

# Use official setup script for complete container management
container-official-setup:
	@printf "\033[36m🐳 Official Claude CLI Container Setup\033[0m\n"
	@./docker-setup-official.sh start

# Check prerequisites for official setup
container-official-check:
	@printf "\033[36m🔍 Checking official setup prerequisites...\033[0m\n"
	@./docker-setup-official.sh check

# Test official container functionality
container-official-test:
	@printf "\033[36m🧪 Testing official container functionality...\033[0m\n"
	@./docker-setup-official.sh test

# Official container status (alternative to container-status)
container-official-status:
	@printf "\033[36m📊 Official container status...\033[0m\n"
	@./docker-setup-official.sh status

# Official container logs (alternative to container-logs)
container-official-logs:
	@printf "\033[36m📋 Official container logs...\033[0m\n"
	@./docker-setup-official.sh logs

# Official container cleanup (alternative to container-clean)
container-official-clean:
	@printf "\033[36m🧹 Official container cleanup...\033[0m\n"
	@./docker-setup-official.sh clean

# Catch-all target to handle arguments for 'make run <name>'
%:
	@: