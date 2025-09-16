# Agentic Drop Zone Makefile
# Provides user-friendly commands for managing drop zones and running the system

# Default target
.DEFAULT_GOAL := help

# Phony targets
.PHONY: help install dropzone dropzone-list dropzone-delete run run-all clean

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

# Catch-all target to handle arguments for 'make run <name>'
%:
	@: