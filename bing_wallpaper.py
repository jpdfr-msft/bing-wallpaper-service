#!/usr/bin/python3

"""
Bing Wallpaper Service for macOS
- Sets Bing Image of the Day as:
  1. Desktop Wallpaper
  2. Microsoft Teams Background
  3. macOS Camera Background

Requirements:
- requests library
- MacOS Sequoia

Usage:
1. Ensure the script is executable: chmod +x bing_wallpaper.py
2. Run the script manually or set it up as a login item to run at startup.

Version Check:
The script checks for a new version before execution. Update the version variable to the latest version when releasing updates.
"""

import datetime
import json
import os
import subprocess
import shutil
import glob
import logging
import requests
import plistlib
import sys
import time
import hashlib
import io
import textwrap
import uuid

from PIL import Image, ImageDraw, ImageFont

CURRENT_VERSION = "1.0.2"  # Update this version when releasing a new version
REPO_URL = "https://api.github.com/repos/jpdfr-msft/bing-wallpaper-service/releases/latest"

def extract_location_country(image_info):
    copyright_text = image_info.get("copyright", "")
    location = copyright_text.split("(", 1)[0].strip().rstrip(",")
    location_parts = [part.strip() for part in location.split(",") if part.strip()]
    if len(location_parts) > 1:
        return location_parts[-1]
    if location:
        logging.warning(
            "Bing did not provide a comma-separated country in copyright metadata; "
            "using the available location"
        )
        return location
    return image_info.get("title") or "Lieu non précisé"

def setup_logging():
    log_dir = os.path.expanduser('~/Library/Logs')
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, 'bing_wallpaper_service.log')
    
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s: %(message)s',
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )

def check_for_updates():
    """
    Check for updates and download the latest script version if available
    Returns:
        bool: True if using latest version or update successful, False otherwise
    """
    try:
        # Get script path for potential replacement
        script_path = os.path.abspath(__file__)
        
        # Get latest release info from GitHub
        response = requests.get(REPO_URL, headers={"Accept": "application/vnd.github.v3+json"})
        if response.status_code != 200:
            logging.warning(f"Failed to check for updates: HTTP {response.status_code}")
            return True
            
        latest_release = response.json()
        latest_version = latest_release.get("tag_name", "").strip('v')
        
        if not latest_version:
            logging.warning("Could not determine latest version")
            return True
            
        if latest_version != CURRENT_VERSION:
            logging.info(f"New version available: {latest_version} (current: {CURRENT_VERSION})")
            
            # Get the download URL for the script
            assets = latest_release.get("assets", [])
            script_url = None
            for asset in assets:
                if asset.get("name") == "bing_wallpaper.py":
                    script_url = asset.get("browser_download_url")
                    break
            
            if script_url:
                # Download the updated script
                updated_script = requests.get(script_url).text
                
                # Create backup of current script
                backup_path = f"{script_path}.bak"
                shutil.copy2(script_path, backup_path)
                logging.info(f"Created backup at: {backup_path}")
                
                # Save the new script
                with open(script_path, 'w') as f:
                    f.write(updated_script)
                
                logging.info(f"Updated script to version {latest_version}")
                
                # Re-run with the new version
                os.execv(sys.executable, [sys.executable] + sys.argv)
                return False  # This won't be reached due to execv
            else:
                logging.warning("Update available but couldn't find script download URL")
        
        logging.info("Using latest version")
        return True
    except Exception as e:
        logging.error(f"Error checking for updates: {e}")
        return True  # Proceed even if we can't check for updates

def download_bing_image():
    try:
        response = requests.get("https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt=fr-FR")
        response.raise_for_status()
        image_data = json.loads(response.text)
        image_info = image_data["images"][0]
        image_url = image_info["urlbase"]
        full_image_url = f"https://www.bing.com{image_url}_1920x1080.jpg"
        label = extract_location_country(image_info)

        pictures_dir = os.path.expanduser('~/Pictures/Backgrounds')
        os.makedirs(pictures_dir, exist_ok=True)

        image_response = requests.get(full_image_url)
        image_response.raise_for_status()
        img_data = image_response.content
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'files', 'emea-dn-logo.jpeg')
        logo_data = None
        if os.path.isfile(logo_path):
            with open(logo_path, 'rb') as logo_file:
                logo_data = logo_file.read()
        else:
            logging.warning(f"Logo not found: {logo_path}")

        image_name = os.path.join(pictures_dir, 'bing-image-of-the-day.jpg')
        with Image.open(io.BytesIO(img_data)) as source:
            image = source.convert('RGBA')
        width, height = image.size
        overlay = Image.new('RGBA', image.size)
        draw = ImageDraw.Draw(overlay)
        margin = max(12, width // 50)

        if logo_data:
            with Image.open(io.BytesIO(logo_data)) as logo_source:
                logo = logo_source.convert('RGBA')
            logo.thumbnail((width // 5, height // 5), Image.Resampling.LANCZOS)
            overlay.alpha_composite(logo, (width - margin - logo.width, margin))

        font_size = max(12, width // 55)
        font_path = '/System/Library/Fonts/Supplemental/Arial.ttf'
        while True:
            try:
                font = ImageFont.truetype(font_path, font_size)
            except OSError:
                font = ImageFont.load_default(size=font_size)
            lines = textwrap.wrap(label, width=max(10, width // font_size)) or [label]
            text = '\n'.join(lines)
            bounds = draw.multiline_textbbox((0, 0), text, font=font, spacing=6)
            text_width, text_height = bounds[2] - bounds[0], bounds[3] - bounds[1]
            if (text_width <= width * 0.6 and text_height <= height * 0.3) or font_size <= 12:
                break
            font_size -= 1
        padding = max(10, font_size // 2)
        right, bottom = width - margin, height - margin
        left = right - text_width - padding * 2
        top = bottom - text_height - padding * 2
        draw.rounded_rectangle((left, top, right, bottom), radius=8, fill=(0, 0, 0, 170))
        draw.multiline_text((left + padding - bounds[0], top + padding - bounds[1]), text,
                            font=font, fill='white', spacing=6)
        image = Image.alpha_composite(image, overlay).convert('RGB')
        image.save(image_name, 'JPEG', quality=95)
        
        logging.info(f"Created Bing image: {image_name}")
        return image_name
    
    except Exception as e:
        logging.error(f"Error downloading Bing image: {e}")
        raise

def set_desktop_wallpaper(image_path):
    try:
        image_path = os.path.abspath(image_path)
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        # Method 1: Use System Events for every desktop individually (most reliable)
        system_events_all_script = f'''
        tell application "System Events"
            repeat with d in desktops
                set picture of d to POSIX file "{image_path}"
            end repeat
        end tell
        '''
        
        # Method 2: Use Finder (fallback)
        finder_script = f'''
        tell application "Finder"
            set desktop picture to POSIX file "{image_path}"
        end tell
        '''
        
        # Method 3: Direct database update + UI refresh
        def database_method():
            subprocess.run([
                'sqlite3', 
                os.path.expanduser('~/Library/Application Support/Dock/desktoppicture.db'),
                f"UPDATE data SET value = '{image_path}';"
            ], check=True)
            # Clear cache and refresh UI
            subprocess.run(['rm', '-rf', os.path.expanduser('~/Library/Caches/com.apple.desktop.admin.png')], check=False)
            subprocess.run(['killall', 'Dock'], check=False)
            subprocess.run(['killall', 'SystemUIServer'], check=False)
        
        methods = [
            # Primary method: Set for each desktop individually
            lambda: subprocess.run(['osascript', '-e', system_events_all_script], 
                                 check=True, capture_output=True, text=True),
            # Secondary method: Use Finder
            lambda: subprocess.run(['osascript', '-e', finder_script], 
                                 check=True, capture_output=True, text=True),
            # Tertiary method: Database + UI refresh
            database_method
        ]
        
        for i, method in enumerate(methods, 1):
            try:
                result = method()
                
                # For methods that return subprocess results
                if hasattr(result, 'stderr') and result.stderr:
                    logging.warning(f"Method {i} stderr: {result.stderr}")
                if hasattr(result, 'stdout') and result.stdout:
                    logging.info(f"Method {i} stdout: {result.stdout}")
                    
                logging.info(f"Successfully set desktop wallpaper using method {i}: {image_path}")
                
                # Add a delay and force refresh for all methods
                time.sleep(1)
                subprocess.run(['killall', 'Dock'], check=False)
                
                return
            except subprocess.CalledProcessError as e:
                logging.warning(f"Method {i} failed with error: {e}")
                if hasattr(e, 'stderr') and e.stderr:
                    logging.warning(f"Method {i} stderr: {e.stderr}")
                continue
            except Exception as e:
                logging.warning(f"Method {i} failed with exception: {e}")
                continue
        
        raise Exception("Could not set desktop wallpaper using any method")
    
    except Exception as e:
        logging.error(f"Error setting desktop wallpaper: {e}")
        raise

def set_teams_background(image_path):
    try:
        teams_background_dirs = [
            os.path.expanduser('~/Library/Containers/com.microsoft.teams2/Data/Library/Application Support/Microsoft/MSTeams/Backgrounds/Uploads'),
            os.path.expanduser('~/Library/Application Support/Microsoft/Teams/Backgrounds/Uploads')
        ]

        with open(image_path, 'rb') as image_file:
            image_hash = hashlib.sha256(image_file.read()).hexdigest()
        image_id = uuid.uuid5(uuid.NAMESPACE_URL, f'bing-wallpaper-service:{image_hash}')
        with Image.open(image_path) as source:
            thumbnail = source.convert('RGB')
        thumbnail.thumbnail((280, 280), Image.Resampling.LANCZOS)

        copied = False
        for directory in teams_background_dirs:
            if not os.path.isdir(directory):
                continue
            try:
                dest_path = os.path.join(directory, f'{image_id}.jpg')
                thumbnail_path = os.path.join(directory, f'{image_id}_thumb.jpg')
                shutil.copy2(image_path, dest_path)
                thumbnail.save(thumbnail_path, 'JPEG', quality=90)
                logging.info(f"Copied image and thumbnail to Teams directory: {dest_path}")
                copied = True
            except OSError as e:
                logging.warning(f"Could not copy image to Teams directory {directory}: {e}")

        if copied:
            logging.info("Select the image in Teams video effects; availability is not guaranteed")
        else:
            logging.warning("No Teams background directory was available. Import the image in Teams: %s", os.path.abspath(image_path))

    except Exception as e:
        logging.error(f"Error setting Teams background: {e}")

def set_camera_background(image_path):
    try:
        background_dirs = [
            os.path.expanduser('~/Library/Containers/com.apple.Camera/Data/Library/Backgrounds/'),
            os.path.expanduser('~/Library/Preferences/Camera/Backgrounds/'),
            os.path.expanduser('~/Pictures/Camera Backgrounds/'),
            os.path.expanduser('~/Library/Application Support/com.apple.Camera/Backgrounds/')
        ]
        
        for directory in background_dirs:
            os.makedirs(directory, exist_ok=True)
            destination = os.path.join(directory, os.path.basename(image_path))
            shutil.copy2(image_path, destination)
            logging.info(f"Copied camera background to: {destination}")
        
        logging.warning(
            "Camera background copied, not selected. While the camera is active, "
            "open the macOS camera menu > Background > Choose Image and select: %s",
            os.path.join(os.path.expanduser('~/Pictures/Camera Backgrounds/'),
                         os.path.basename(image_path))
        )
    
    except Exception as e:
        logging.error(f"Error setting Camera background: {e}")

def create_launch_agent():
    """Create a macOS launch agent to run the script at login"""
    try:
        # Path to the current script
        script_path = os.path.abspath(__file__)
        log_dir = os.path.expanduser('~/Library/Logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # Create a property list for the launch agent
        launch_agent = {
            'Label': 'com.user.bing-wallpaper-service',
            'ProgramArguments': [sys.executable, script_path],
            'RunAtLoad': True,
            'KeepAlive': False,
            'StandardOutPath': os.path.join(log_dir, 'bing_wallpaper_service.stdout.log'),
            'StandardErrorPath': os.path.join(log_dir, 'bing_wallpaper_service.stderr.log'),
            'StartInterval': 86400  # Run once a day (24 hours)
        }
        
        # Ensure the LaunchAgents directory exists
        launch_agents_dir = os.path.expanduser('~/Library/LaunchAgents')
        os.makedirs(launch_agents_dir, exist_ok=True)
        
        # Path for the plist file
        plist_path = os.path.join(launch_agents_dir, 'com.user.bing-wallpaper-service.plist')
        
        # Write the plist file
        with open(plist_path, 'wb') as f:
            plistlib.dump(launch_agent, f)
        
        # Load the launch agent
        subprocess.run(['launchctl', 'unload', plist_path], check=False)
        subprocess.run(['launchctl', 'load', '-w', plist_path], check=True)
        
        logging.info(f"Created and loaded launch agent: {plist_path}")
        return True
    
    except Exception as e:
        logging.error(f"Error creating launch agent: {e}")
        return False

def main():
    """Main function to download and set backgrounds"""
    setup_logging()
    
    # Process command-line arguments
    skip_desktop = False
    if len(sys.argv) > 1:
        if sys.argv[1] == "--install":
            create_launch_agent()
            logging.info("Launch agent installed. The script will run at login.")
            return
        elif sys.argv[1] == "--no-desktop":
            skip_desktop = True
            logging.info("Desktop wallpaper will remain unchanged")
        elif "--no-desktop" in sys.argv:
            skip_desktop = True
            logging.info("Desktop wallpaper will remain unchanged")
    
    if not check_for_updates():
        return
    
    try:
        image_path = download_bing_image()
        
        if not skip_desktop:
            set_desktop_wallpaper(image_path)
        else:
            logging.info("Skipping desktop wallpaper change (--no-desktop flag used)")
            
        set_teams_background(image_path)
        set_camera_background(image_path)
        
        logging.info("Background update completed successfully")
    
    except Exception as e:
        logging.error(f"Failed to update backgrounds: {e}")

if __name__ == "__main__":
    main()