#!/bin/bash
#
# Nia Health Automation Setup Script
#
# Usage:
#   ./setup_automation.sh install   - Install Python dependencies only
#   ./setup_automation.sh schedule  - Install dependencies and enable daily schedule
#   ./setup_automation.sh unschedule - Disable the daily schedule
#   ./setup_automation.sh status    - Check if the schedule is active
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLIST_NAME="com.user.niahealth-automation.plist"
PLIST_SRC="${SCRIPT_DIR}/${PLIST_NAME}"
PLIST_DEST="${HOME}/Library/LaunchAgents/${PLIST_NAME}"
LOG_DIR="${SCRIPT_DIR}/logs"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

install_dependencies() {
    echo "Installing Python dependencies..."
    
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3 first."
        exit 1
    fi
    
    if ! command -v pip3 &> /dev/null; then
        print_error "pip3 is not installed. Please install pip first."
        exit 1
    fi
    
    pip3 install -r "${SCRIPT_DIR}/requirements.txt"
    print_success "Python dependencies installed"
}

check_accessibility() {
    echo ""
    echo "Checking accessibility permissions..."
    
    # Try a simple pyautogui operation to check permissions
    python3 -c "import pyautogui; pyautogui.position()" 2>/dev/null
    
    if [ $? -eq 0 ]; then
        print_success "Accessibility permissions appear to be granted"
    else
        print_warning "Accessibility permissions may not be granted"
        echo ""
        echo "To grant permissions:"
        echo "  1. Open System Settings > Privacy & Security > Accessibility"
        echo "  2. Add Terminal (or your Python executable) to the list"
        echo "  3. Ensure the checkbox is enabled"
        echo ""
    fi
}

enable_schedule() {
    echo ""
    echo "Enabling daily schedule (5 PM EST)..."
    
    # Create logs directory
    mkdir -p "${LOG_DIR}"
    
    # Copy plist to LaunchAgents
    cp "${PLIST_SRC}" "${PLIST_DEST}"
    print_success "Copied plist to ~/Library/LaunchAgents/"
    
    # Load the job
    launchctl load "${PLIST_DEST}" 2>/dev/null || true
    print_success "Loaded launchd job"
    
    echo ""
    print_success "Schedule enabled! The automation will run daily at 5 PM EST."
    echo ""
    echo "Notes:"
    echo "  - Your Mac must be awake and you must be logged in"
    echo "  - Logs will be written to: ${LOG_DIR}/"
    echo "  - To disable: ./setup_automation.sh unschedule"
}

disable_schedule() {
    echo "Disabling daily schedule..."
    
    if [ -f "${PLIST_DEST}" ]; then
        launchctl unload "${PLIST_DEST}" 2>/dev/null || true
        rm "${PLIST_DEST}"
        print_success "Schedule disabled and plist removed"
    else
        print_warning "Schedule was not enabled"
    fi
}

check_status() {
    echo "Checking schedule status..."
    echo ""
    
    if [ -f "${PLIST_DEST}" ]; then
        print_success "Plist is installed at ${PLIST_DEST}"
        
        if launchctl list | grep -q "com.user.niahealth-automation"; then
            print_success "Job is loaded and active"
            echo ""
            echo "Next run: Daily at 5 PM EST (local time)"
        else
            print_warning "Plist exists but job is not loaded"
            echo "Run: launchctl load ${PLIST_DEST}"
        fi
    else
        print_warning "Schedule is not enabled"
        echo "Run: ./setup_automation.sh schedule"
    fi
}

show_usage() {
    echo "Nia Health Automation Setup"
    echo ""
    echo "Usage: $0 <command>"
    echo ""
    echo "Commands:"
    echo "  install     Install Python dependencies only (for manual use)"
    echo "  schedule    Install dependencies and enable daily 5 PM EST schedule"
    echo "  unschedule  Disable the daily schedule"
    echo "  status      Check if the schedule is active"
    echo ""
    echo "Manual Testing:"
    echo "  python3 nia_health_automation.py           # Run automation"
    echo "  python3 nia_health_automation.py --dry-run # Test without executing"
}

# Main
case "${1}" in
    install)
        install_dependencies
        check_accessibility
        echo ""
        print_success "Setup complete! You can now run:"
        echo "  python3 nia_health_automation.py"
        ;;
    schedule)
        install_dependencies
        check_accessibility
        enable_schedule
        ;;
    unschedule)
        disable_schedule
        ;;
    status)
        check_status
        ;;
    *)
        show_usage
        exit 1
        ;;
esac

