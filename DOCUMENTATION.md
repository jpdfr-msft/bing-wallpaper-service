# Bing Wallpaper Service

<img src="https://img.shields.io/github/v/release/jpdfr-msft/bing-wallpaper-service" alt="Current Version">
<img src="https://img.shields.io/github/license/jpdfr-msft/bing-wallpaper-service" alt="License">

A macOS service that downloads the Bing Image of the Day for use as your:

- Desktop wallpaper (automatic)
- Microsoft Teams background (local library copy; manual selection)
- macOS Camera background (copies to standard directories; manual selection may be required)

## Features

✅ **Auto-updates**: The script checks for updates at runtime and installs new versions automatically  
✅ **Daily Updates**: When installed as a service, updates backgrounds daily  
✅ **Multiple Background Support**: Sets the desktop wallpaper and copies images for Teams and camera
✅ **Easy Installation**: Simple one-line command to install as a macOS service  

## Requirements

- macOS Sequoia or later
- Python 3.x
- `requests` and `Pillow` (10.1 or later) libraries

## Quick Install

```bash
# Clone the repository
git clone https://github.com/jpdfr-msft/bing-wallpaper-service.git

# Enter the directory
cd bing-wallpaper-service

# Install Python dependencies in a dedicated environment
python3 -m venv venv
venv/bin/python -m pip install requests 'Pillow>=10.1'

# Keep files/emea-dn-logo.jpeg alongside the script

# Make the script executable
chmod +x bing_wallpaper.py

# Install as a service using the current Python environment (runs at login)
venv/bin/python bing_wallpaper.py --install
```

## Manual Usage

If you prefer not to install the service, you can run the script manually:

```bash
python3 bing_wallpaper.py
```

## How It Works

1. **Version Check**: The script checks GitHub for newer versions
2. **Downloads Image**: Gets the current Bing Image of the Day
3. **Sets Backgrounds**: Updates desktop wallpaper and copies images for Teams and camera backgrounds
4. **Daily Updates**: When installed as a service, runs once per day

The image includes the represented country's name at the bottom right and, if
present, `files/emea-dn-logo.jpeg` at the top right. The country is extracted
from Bing's copyright metadata; when unavailable, the location or image title
is used. The JPEG has an opaque background. Without the logo file, the script
logs a warning and produces the image with the country label only. Install
the service from the Python environment where the dependencies are installed.

The script copies the image and a thumbnail to existing local Teams background
folders. Teams may not detect files copied this way, and selection is not automatic.
Check Video effects before joining a meeting. If the image is missing, select Add
new and choose the generated image path shown in the log. During a meeting, open
More actions > Video effects and settings and select Apply after choosing it.

**Note**: For camera backgrounds, copying is not selection. While the camera is
active, open the macOS camera menu > Background > Choose Image and select the
generated `bing-image-of-the-day.jpg` in `~/Pictures/Camera Backgrounds/`. The exact
path is logged. Each generation replaces the same file and camera copy. macOS
may cache imported images, so replacing the file does not guarantee a refresh
without manual selection.

## Verifying the Installation

To verify that the service will run at login:

```bash
# Check if the launch agent plist file exists
ls -l ~/Library/LaunchAgents/com.user.bing-wallpaper-service.plist

# View the launch agent configuration
plutil -p ~/Library/LaunchAgents/com.user.bing-wallpaper-service.plist

# Check if the launch agent is loaded
launchctl list | grep bing-wallpaper

# Force the service to run immediately
launchctl start com.user.bing-wallpaper-service

# Check the log file for execution records
tail -n 20 ~/Library/Logs/bing_wallpaper_service.log
```

Proper configuration should show:
- `RunAtLoad` set to `1` (runs at login)
- `StartInterval` set to `86400` (runs daily)
- Script path pointing to your installation

## Troubleshooting

- **Error with `requests` module**: Install using `pip3 install requests` or `python3 -m pip install requests`
- **Permission errors**: Ensure the script is executable with `chmod +x bing_wallpaper.py`
- **Services not running**: Reinstall the service with `venv/bin/python bing_wallpaper.py --install`
- **Missing logo/title**: Check that the agent uses the Python environment with
  Pillow installed, and disable obsolete Bing agents pointing to older scripts.
  Startup/import errors are recorded in
  `~/Library/Logs/bing_wallpaper_service.stderr.log`.
- **Service doesn't start at login**: Try manual reload with `launchctl unload ~/Library/LaunchAgents/com.user.bing-wallpaper-service.plist && launchctl load -w ~/Library/LaunchAgents/com.user.bing-wallpaper-service.plist`

## License

MIT License - Feel free to use, modify, and distribute this software.

## Contribute

Contributions are welcome! Please feel free to submit a Pull Request.
