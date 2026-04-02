#!/bin/bash

# GitHub Issues Monitor Delete Script
# Deletes a GitHub issue monitor configuration interactively

# Source colors
source "$(dirname "$0")/colors.sh"

CONFIG_FILE="drops-gh.yaml"

print_header "🗑️  Delete GitHub Issues Monitor"

# Check if config file exists
if [ ! -f "$CONFIG_FILE" ]; then
    print_error "No configuration file found: $CONFIG_FILE"
    echo "  Run: ${GREEN}make gh-issues${RESET} to create your first monitor"
    exit 1
fi

# Get list of monitors and let user select
python3 << 'EOF'
import yaml
import sys

config_file = "drops-gh.yaml"

try:
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)
    
    if not config or 'github_issue_zones' not in config or not config['github_issue_zones']:
        print("❌ No GitHub issue monitors configured")
        sys.exit(1)
    
    monitors = config['github_issue_zones']
    
    print("📋 Available monitors to delete:")
    print()
    
    for i, monitor in enumerate(monitors, 1):
        name = monitor.get('name', 'Unnamed')
        description = monitor.get('description', 'No description')
        repo_path = monitor.get('repo_path', 'Unknown')
        
        print(f"  {i}. \033[1m\033[36m{name}\033[0m")
        print(f"     \033[90m{description}\033[0m")
        print(f"     📂 {repo_path}")
        print()
    
    # Get user selection
    while True:
        try:
            choice = input(f"\033[36mSelect monitor to delete\033[0m (1-{len(monitors)}, or 'q' to quit): ")
            
            if choice.lower() == 'q':
                print("Operation cancelled")
                sys.exit(0)
            
            choice_num = int(choice)
            if 1 <= choice_num <= len(monitors):
                selected_monitor = monitors[choice_num - 1]
                monitor_name = selected_monitor.get('name', 'Unnamed')
                
                # Confirm deletion
                confirm = input(f"\033[31mAre you sure you want to delete '{monitor_name}'?\033[0m (y/N): ")
                if confirm.lower() in ['y', 'yes']:
                    # Remove the selected monitor
                    monitors.pop(choice_num - 1)
                    
                    # Write updated config
                    config['github_issue_zones'] = monitors
                    with open(config_file, 'w') as f:
                        yaml.dump(config, f, default_flow_style=False, indent=2)
                    
                    print(f"\033[32m✅ Monitor '{monitor_name}' deleted successfully!\033[0m")
                    
                    if not monitors:
                        print("\033[90mNo monitors remaining. Run 'make gh-issues' to create a new one.\033[0m")
                else:
                    print("Deletion cancelled")
                break
            else:
                print(f"❌ Invalid choice. Please enter a number between 1 and {len(monitors)}")
        except ValueError:
            print("❌ Invalid input. Please enter a number or 'q' to quit")
        except KeyboardInterrupt:
            print("\nOperation cancelled")
            sys.exit(0)

except FileNotFoundError:
    print("❌ Configuration file not found: drops-gh.yaml")
    sys.exit(1)
except yaml.YAMLError as e:
    print(f"❌ Error parsing configuration file: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
EOF