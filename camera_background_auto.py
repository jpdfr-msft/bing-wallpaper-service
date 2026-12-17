#!/usr/bin/env python3
"""
Camera Background Automation Utility
Provides automatic camera background setting for specific applications.

Usage:
    python camera_background_auto.py --app zoom --image /path/to/image.jpg
    python camera_background_auto.py --app teams --image /path/to/image.jpg
    python camera_background_auto.py --app all --image /path/to/image.jpg
"""

import argparse
import os
import sys
import time
import shutil
import subprocess
import logging
from pathlib import Path

# Add the parent directory to path to import from bing_wallpaper.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s: %(message)s'
    )

def set_zoom_background_automatic(image_path):
    """
    Set Zoom virtual background automatically using AppleScript
    This requires Zoom to be running and may need accessibility permissions
    """
    try:
        # First copy the image to Zoom's directory
        zoom_bg_dir = os.path.expanduser('~/Library/Application Support/zoom.us/data/VirtualBkgnd_Custom')
        os.makedirs(zoom_bg_dir, exist_ok=True)
        
        # Generate unique filename
        timestamp = int(time.time())
        zoom_bg_filename = f"bing_background_{timestamp}.jpg"
        zoom_bg_path = os.path.join(zoom_bg_dir, zoom_bg_filename)
        shutil.copy2(image_path, zoom_bg_path)
        
        print(f"✅ Copied image to Zoom directory: {zoom_bg_path}")
        
        # AppleScript to automate Zoom background selection
        applescript = f'''
        tell application "zoom.us"
            activate
        end tell
        
        delay 2
        
        tell application "System Events"
            tell process "zoom.us"
                try
                    -- Open video settings (Cmd+Shift+V in Zoom)
                    key code 9 using {{command down, shift down}}
                    delay 2
                    
                    -- Look for Virtual Background button/tab
                    if exists button "Virtual Background" of window 1 then
                        click button "Virtual Background" of window 1
                    else if exists tab "Virtual Background" of window 1 then
                        click tab "Virtual Background" of window 1
                    end if
                    
                    delay 2
                    
                    -- Look for Add Image button (usually a + button)
                    if exists button "+" of window 1 then
                        click button "+" of window 1
                        delay 1
                        
                        -- Navigate to the image file
                        keystroke "g" using {{command down, shift down}}
                        delay 1
                        keystroke "{zoom_bg_path}"
                        delay 1
                        key code 36 -- Enter
                        delay 1
                        key code 36 -- Enter again to select
                    end if
                    
                end try
            end tell
        end tell
        '''
        
        result = subprocess.run(['osascript', '-e', applescript], 
                              capture_output=True, text=True, check=False)
        
        if result.returncode == 0:
            print("✅ Attempted to set Zoom background automatically")
            print("Note: You may need to grant accessibility permissions to Terminal/Script Editor")
        else:
            print(f"⚠️  Zoom automation failed: {result.stderr}")
            print("💡 Try setting the background manually in Zoom > Settings > Virtual Background")
            
    except Exception as e:
        print(f"❌ Error setting Zoom background: {e}")

def set_teams_background_automatic(image_path):
    """
    Set Microsoft Teams background automatically
    """
    try:
        # Teams background directories
        teams_dirs = [
            os.path.expanduser('~/Library/Containers/com.microsoft.teams2/Data/Library/Application Support/Microsoft/MSTeams/Backgrounds/Uploads'),
            os.path.expanduser('~/Library/Application Support/Microsoft/Teams/Backgrounds/Uploads')
        ]
        
        filename = f"bing_background_{int(time.time())}.jpg"
        
        for directory in teams_dirs:
            try:
                os.makedirs(directory, exist_ok=True)
                dest_path = os.path.join(directory, filename)
                shutil.copy2(image_path, dest_path)
                print(f"✅ Copied to Teams directory: {dest_path}")
            except Exception as e:
                print(f"⚠️  Failed to copy to {directory}: {e}")
        
        # Try to automate Teams background selection
        applescript = '''
        tell application "Microsoft Teams"
            activate
        end tell
        
        delay 2
        
        tell application "System Events"
            tell process "Microsoft Teams"
                try
                    -- This would need to be customized based on Teams UI
                    -- Teams doesn't have consistent keyboard shortcuts for backgrounds
                    -- Manual selection is usually required
                end try
            end tell
        end tell
        '''
        
        print("✅ Teams background copied to upload directories")
        print("💡 In Teams, go to Settings > Devices > Camera > Background effects to select")
        
    except Exception as e:
        print(f"❌ Error setting Teams background: {e}")

def set_facetime_background_automatic(image_path):
    """
    Attempt to set FaceTime background automatically via System Preferences
    """
    try:
        # Copy to Pictures folder where FaceTime might look
        pictures_dir = os.path.expanduser('~/Pictures/FaceTime Backgrounds')
        os.makedirs(pictures_dir, exist_ok=True)
        
        dest_path = os.path.join(pictures_dir, f"bing_background_{int(time.time())}.jpg")
        shutil.copy2(image_path, dest_path)
        
        print(f"✅ Copied to FaceTime backgrounds: {dest_path}")
        
        # AppleScript to open Camera settings in System Preferences
        applescript = f'''
        tell application "System Preferences"
            activate
            reveal pane id "com.apple.Camera-Settings"
        end tell
        
        delay 3
        
        tell application "System Events"
            tell process "System Preferences"
                try
                    -- Look for background selection options
                    -- This may vary by macOS version
                    if exists popup button "Background" of window 1 then
                        click popup button "Background" of window 1
                        delay 1
                        
                        if exists menu item "Custom..." of menu 1 of popup button "Background" of window 1 then
                            click menu item "Custom..." of menu 1 of popup button "Background" of window 1
                            delay 2
                            
                            -- Navigate to our image
                            keystroke "g" using {{command down, shift down}}
                            delay 1
                            keystroke "{dest_path}"
                            delay 1
                            key code 36 -- Enter
                            delay 1
                            key code 36 -- Enter to select
                        end if
                    end if
                end try
            end tell
        end tell
        
        delay 2
        tell application "System Preferences" to quit
        '''
        
        result = subprocess.run(['osascript', '-e', applescript], 
                              capture_output=True, text=True, check=False)
        
        if result.returncode == 0:
            print("✅ Attempted to set FaceTime background via System Preferences")
        else:
            print("💡 Please manually set background in System Preferences > Camera")
            
    except Exception as e:
        print(f"❌ Error setting FaceTime background: {e}")

def main():
    parser = argparse.ArgumentParser(description='Automatically set camera backgrounds for specific applications')
    parser.add_argument('--app', choices=['zoom', 'teams', 'facetime', 'all'], required=True,
                       help='Application to set background for')
    parser.add_argument('--image', required=True, help='Path to background image')
    
    args = parser.parse_args()
    
    setup_logging()
    
    if not os.path.exists(args.image):
        print(f"❌ Image file not found: {args.image}")
        sys.exit(1)
    
    print(f"🎯 Setting camera background for {args.app}")
    print(f"📁 Using image: {args.image}")
    print()
    
    if args.app == 'zoom' or args.app == 'all':
        print("🔄 Setting Zoom background...")
        set_zoom_background_automatic(args.image)
        print()
    
    if args.app == 'teams' or args.app == 'all':
        print("🔄 Setting Teams background...")
        set_teams_background_automatic(args.image)
        print()
    
    if args.app == 'facetime' or args.app == 'all':
        print("🔄 Setting FaceTime background...")
        set_facetime_background_automatic(args.image)
        print()
    
    print("🎉 Background setting process completed!")
    print()
    print("📝 Important Notes:")
    print("• Some automation requires accessibility permissions")
    print("• You may need to manually select backgrounds in some apps")
    print("• Grant Terminal or Script Editor accessibility permissions in:")
    print("  System Preferences > Security & Privacy > Accessibility")

if __name__ == "__main__":
    main()
