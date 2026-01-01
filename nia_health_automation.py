#!/usr/bin/env python3
"""
Nia Health Reports Automation Script

Steps:
1. Open ChatGPT Atlas app
2. Open a brand new window
3. Open a new tab
4. Enter the prompt
5. Select agent mode
6. Press enter/go

Usage:
    python3 nia_health_automation.py                    # Normal run
    python3 nia_health_automation.py --dry-run          # Show steps only
    python3 nia_health_automation.py --interactive      # Pause between steps
    python3 nia_health_automation.py --delay 5          # Custom delay (seconds)
"""

import argparse
import subprocess
import time
import sys
from datetime import datetime

try:
    import pyautogui
except ImportError:
    print("Error: pyautogui is not installed.")
    print("Please run: pip install pyautogui")
    sys.exit(1)

# Configuration
CHATGPT_APP_NAME = "ChatGPT Atlas"
PROMPT = "Go to https://app.niahealth.co/internal/reports and then click on All filter, search for gzsaif001@gmail.com and click on the profile that has the 2024-10-22 as its draw date"

# Default timing (seconds)
DEFAULT_DELAY = 4


class Automation:
    def __init__(self, delay: float = DEFAULT_DELAY, dry_run: bool = False, interactive: bool = False):
        self.delay = delay
        self.dry_run = dry_run
        self.interactive = interactive
        self.step_num = 0
        
        if not dry_run:
            pyautogui.FAILSAFE = True  # Move mouse to corner to abort
    
    def log(self, message: str):
        """Print a timestamped log message."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = "[DRY RUN] " if self.dry_run else ""
        print(f"[{timestamp}] {prefix}{message}")
    
    def wait(self, seconds: float = None):
        """Wait for specified seconds (or default delay)."""
        if self.dry_run:
            return
        wait_time = seconds if seconds is not None else self.delay
        self.log(f"  Waiting {wait_time}s...")
        time.sleep(wait_time)
    
    def pause_if_interactive(self):
        """In interactive mode, wait for user to press Enter."""
        if self.interactive and not self.dry_run:
            input("  >>> Press ENTER to continue (Ctrl+C to abort) <<<")
    
    def step(self, description: str):
        """Start a new step with logging."""
        self.step_num += 1
        print()  # Blank line before step
        self.log(f"STEP {self.step_num}: {description}")
        self.pause_if_interactive()
    
    def run_applescript(self, script: str) -> bool:
        """Execute an AppleScript command."""
        if self.dry_run:
            self.log(f"  AppleScript: {script.strip()[:50]}...")
            return True
        
        try:
            subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError as e:
            self.log(f"  ERROR: AppleScript failed - {e.stderr.decode()}")
            return False
    
    def verify_app_focused(self) -> bool:
        """Verify ChatGPT Atlas is the frontmost application."""
        if self.dry_run:
            self.log("  Verifying app is focused...")
            return True
        
        script = '''
        tell application "System Events"
            set frontApp to name of first application process whose frontmost is true
            return frontApp
        end tell
        '''
        try:
            result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
            front_app = result.stdout.strip()
            is_focused = CHATGPT_APP_NAME in front_app
            self.log(f"  Front app: {front_app} (focused: {is_focused})")
            return is_focused
        except:
            self.log("  WARNING: Could not verify focus")
            return True  # Continue anyway
    
    def paste_text(self, text: str):
        """Paste text using clipboard."""
        self.log(f"  Pasting: {text[:50]}...")
        if self.dry_run:
            return
        
        # Copy to clipboard using pbcopy
        process = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
        process.communicate(text.encode('utf-8'))
        
        time.sleep(0.5)
        
        # Use AppleScript to paste (more reliable than pyautogui on macOS)
        paste_script = '''
        tell application "System Events"
            keystroke "v" using command down
        end tell
        '''
        subprocess.run(["osascript", "-e", paste_script], capture_output=True)
        time.sleep(0.5)
    
    def press_key(self, key: str, description: str = None):
        """Press a key with logging."""
        desc = description or key
        self.log(f"  Pressing: {desc}")
        if not self.dry_run:
            pyautogui.press(key)
    
    def hotkey(self, *keys, description: str = None):
        """Press a hotkey combination with logging."""
        desc = description or "+".join(keys)
        self.log(f"  Hotkey: {desc}")
        if not self.dry_run:
            pyautogui.hotkey(*keys)
    
    def run(self) -> bool:
        """Execute all automation steps."""
        
        print("=" * 60)
        print("  NIA HEALTH REPORTS AUTOMATION")
        print("=" * 60)
        
        if self.dry_run:
            print("\n*** DRY RUN MODE - No actions will be executed ***")
        if self.interactive:
            print("\n*** INTERACTIVE MODE - Press Enter between steps ***")
        
        print(f"\nSettings: delay={self.delay}s, dry_run={self.dry_run}, interactive={self.interactive}")
        print("\nTip: Move mouse to any corner to ABORT at any time")
        
        # =====================================================
        # STEP 1: Open ChatGPT Atlas app
        # =====================================================
        self.step("Open ChatGPT Atlas app")
        
        # More aggressive activation script that raises the window
        script = f'''
        tell application "{CHATGPT_APP_NAME}"
            activate
            delay 1
        end tell
        tell application "System Events"
            tell process "{CHATGPT_APP_NAME}"
                set frontmost to true
                if (count of windows) > 0 then
                    perform action "AXRaise" of window 1
                end if
            end tell
        end tell
        '''
        
        # Try up to 3 times to ensure app is focused
        for attempt in range(3):
            self.log(f"  Activation attempt {attempt + 1}...")
            self.run_applescript(script)
            self.wait(2)
            
            if self.verify_app_focused():
                self.log("  App is focused!")
                break
            else:
                self.log(f"  App not focused, retrying...")
        else:
            self.log("ERROR: Could not focus app after 3 attempts")
            return False
        
        # =====================================================
        # STEP 2: Open a brand new window
        # =====================================================
        self.step("Open a brand new window")
        
        self.log("  Pressing Cmd+N...")
        if not self.dry_run:
            script = 'tell application "System Events" to keystroke "n" using command down'
            subprocess.run(["osascript", "-e", script], capture_output=True)
        self.wait()
        
        # =====================================================
        # STEP 3: Open a new tab
        # =====================================================
        self.step("Open a new tab")
        
        self.log("  Pressing Cmd+T...")
        if not self.dry_run:
            script = 'tell application "System Events" to keystroke "t" using command down'
            subprocess.run(["osascript", "-e", script], capture_output=True)
        self.wait()
        
        # =====================================================
        # STEP 4: Enter the prompt
        # =====================================================
        self.step("Enter the prompt")
        
        self.paste_text(PROMPT)
        self.wait()
        
        # =====================================================
        # STEP 5: Press Enter to submit
        # =====================================================
        self.step("Press Enter to submit")
        
        self.log("  Pressing Enter...")
        if not self.dry_run:
            script = 'tell application "System Events" to key code 36'  # Enter
            subprocess.run(["osascript", "-e", script], capture_output=True)
        
        # =====================================================
        # STEP 6: Wait for permission dialog and click Continue
        # =====================================================
        self.step("Click Continue on permission dialog")
        
        self.log("  Waiting 8 seconds for ChatGPT to show permission dialog...")
        self.wait(8)  # Wait for ChatGPT to process and show the dialog
        
        self.log("  Looking for Continue button using image recognition...")
        if not self.dry_run:
            import os
            script_dir = os.path.dirname(os.path.abspath(__file__))
            button_image = os.path.join(script_dir, "continue_button.png")
            
            if not os.path.exists(button_image):
                self.log(f"  ERROR: Button image not found at {button_image}")
                self.log("  Please capture the Continue button image first!")
                return False
            
            # Detect Retina display scaling
            scale_result = subprocess.run(
                ["system_profiler", "SPDisplaysDataType"], 
                capture_output=True, text=True
            )
            retina_scale = 2 if "Retina" in scale_result.stdout else 1
            self.log(f"  Display scale factor: {retina_scale}x")
            
            # Try to find the button on screen (retry a few times)
            location = None
            for attempt in range(5):
                self.log(f"  Search attempt {attempt + 1}...")
                try:
                    location = pyautogui.locateOnScreen(button_image, confidence=0.8)
                    if location:
                        self.log(f"  Found Continue button at {location}")
                        break
                except Exception as e:
                    self.log(f"  Search error: {e}")
                time.sleep(1)
            
            if location:
                # Click the center of the found button
                center = pyautogui.center(location)
                
                # Apply Retina scaling - divide by scale factor
                click_x = int(center.x) // retina_scale
                click_y = int(center.y) // retina_scale
                
                self.log(f"  Raw coords: ({center.x}, {center.y})")
                self.log(f"  Scaled coords: ({click_x}, {click_y})")
                self.log(f"  Clicking with cliclick...")
                
                # Use cliclick for reliable mouse clicks on macOS
                subprocess.run(["cliclick", f"c:{click_x},{click_y}"], capture_output=True)
            else:
                self.log("  WARNING: Could not find Continue button on screen")
                self.log("  The button may not be visible or the image doesn't match")
        
        # =====================================================
        # DONE
        # =====================================================
        print()
        print("=" * 60)
        print("  AUTOMATION COMPLETE!")
        print("=" * 60)
        
        if not self.dry_run:
            print("\nThe ChatGPT agent should now be processing your request.")
            print("Monitor the app to ensure it completes successfully.")
        
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Automate ChatGPT Atlas for Nia Health reports",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 nia_health_automation.py                  # Normal run (4s delay)
  python3 nia_health_automation.py --delay 6        # Slower (6s delay)
  python3 nia_health_automation.py --interactive    # Pause between steps
  python3 nia_health_automation.py --dry-run        # Show steps only
        """
    )
    parser.add_argument(
        "--dry-run", 
        action="store_true", 
        help="Show steps without executing"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Pause and wait for Enter between each step"
    )
    parser.add_argument(
        "--delay", "-d",
        type=float,
        default=DEFAULT_DELAY,
        help=f"Delay between steps in seconds (default: {DEFAULT_DELAY})"
    )
    
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("  Starting in 3 seconds...")
    print("  Move mouse to any corner to ABORT")
    print("=" * 60)
    
    if not args.dry_run:
        time.sleep(3)
    
    automation = Automation(
        delay=args.delay,
        dry_run=args.dry_run,
        interactive=args.interactive
    )
    
    try:
        success = automation.run()
        sys.exit(0 if success else 1)
    except pyautogui.FailSafeException:
        print("\n*** ABORTED: Mouse moved to screen corner ***")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n*** ABORTED: Ctrl+C pressed ***")
        sys.exit(1)


if __name__ == "__main__":
    main()
