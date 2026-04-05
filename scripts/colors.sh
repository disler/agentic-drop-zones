#!/bin/bash

# Professional Color Scheme for Agentic Drop Zone
# Consistent, clean, and readable color palette

# Professional Color Definitions
RED='\033[31m'        # Errors only
GREEN='\033[32m'      # Commands and success
YELLOW='\033[33m'     # Parameters and highlights
CYAN='\033[36m'       # Headers and status
GRAY='\033[90m'       # Secondary text
WHITE='\033[37m'      # Section titles
BOLD='\033[1m'        # Emphasis
RESET='\033[0m'       # Reset

# Professional output functions
print_status() {
    printf "${CYAN}ℹ️  %s${RESET}\n" "$1"
}

print_success() {
    printf "${GREEN}✅ %s${RESET}\n" "$1"
}

print_warning() {
    printf "${YELLOW}⚠️  %s${RESET}\n" "$1"
}

print_error() {
    printf "${RED}❌ %s${RESET}\n" "$1"
}

print_header() {
    printf "${BOLD}${CYAN}%s${RESET}\n" "$1"
}

print_section() {
    printf "${BOLD}${WHITE}%s${RESET}\n" "$1"
}

print_command() {
    printf "${GREEN}%s${RESET}" "$1"
}

print_param() {
    printf "${YELLOW}%s${RESET}" "$1"
}

print_description() {
    printf "${GRAY}%s${RESET}" "$1"
}

# Function to print colored text without newline
print_color() {
    local color="$1"
    local text="$2"
    case "$color" in
        "red") printf "${RED}%s${RESET}" "$text" ;;
        "green") printf "${GREEN}%s${RESET}" "$text" ;;
        "yellow") printf "${YELLOW}%s${RESET}" "$text" ;;
        "blue") printf "${BLUE}%s${RESET}" "$text" ;;
        "magenta") printf "${MAGENTA}%s${RESET}" "$text" ;;
        "cyan") printf "${CYAN}%s${RESET}" "$text" ;;
        "white") printf "${WHITE}%s${RESET}" "$text" ;;
        "bold") printf "${BOLD}%s${RESET}" "$text" ;;
        *) printf "%s" "$text" ;;
    esac
}

# Function to print colored line
print_line() {
    local color="$1"
    local text="$2"
    print_color "$color" "$text"
    printf "\n"
}