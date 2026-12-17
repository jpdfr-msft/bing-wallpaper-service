# Camera Background Automation Guide

## Overview

This guide explains how to automatically set camera backgrounds for various applications on macOS. Due to security restrictions, full automation varies by application.

## 🚀 Quick Start

### Enhanced Main Script
The main `bing_wallpaper.py` script copies the branded image for Teams and macOS
camera backgrounds; copying does not select it. For macOS, while the camera is
active, open the camera menu > Background > Choose Image and select the generated
`bing-image-of-the-day.jpg` from `~/Pictures/Camera Backgrounds/`. Each generation
replaces the same file and camera copy. The exact path is logged. Imported
backgrounds may be cached, so replacing the file does not guarantee a refresh
without manual selection.

### Standalone Utility
Use `camera_background_auto.py` for targeted application background setting:

```bash
# Set background for specific app
python camera_background_auto.py --app zoom --image /path/to/image.jpg
python camera_background_auto.py --app teams --image /path/to/image.jpg
python camera_background_auto.py --app facetime --image /path/to/image.jpg

# Set background for all supported apps
python camera_background_auto.py --app all --image /path/to/image.jpg
```

## 📱 Application-Specific Methods

### 1. **Zoom** 🎥
- **Automatic**: Copies to Zoom's virtual background directory
- **AppleScript**: Attempts to open background settings and select image
- **Requirements**: Zoom must be running, accessibility permissions may be needed
- **Manual fallback**: Zoom > Settings > Virtual Background > Add (+) > Select image

### 2. **Microsoft Teams** 👥
- **Automatic**: Copies to Teams upload directories (both new and classic Teams)
- **Manual selection**: Teams > Settings > Devices > Camera > Background effects
- **Note**: Teams doesn't support programmatic background selection via public APIs

### 3. **FaceTime** 📞
- **Automatic**: Attempts to set via System Preferences automation
- **Directory**: Copies to `~/Pictures/FaceTime Backgrounds/`
- **Manual fallback**: System Preferences > Camera > Background

### 4. **Discord** 🎮
- **Automatic**: Copies to Discord camera backgrounds directory
- **Manual selection**: Discord > User Settings > Voice & Video > Camera

### 5. **Webex** 🏢
- **Automatic**: Copies to Webex virtual backgrounds directory
- **Manual selection**: Webex > Settings > Virtual Background

### 6. **OBS Studio** 🎬
- **Automatic**: Copies background image to OBS directory
- **Manual setup**: OBS > Sources > Add > Image Source

## 🔧 Technical Implementation

### Enhanced Camera Function
```python
def set_camera_background(image_path):
    """
    Enhanced function that:
    1. Copies images to standard directories
    2. Attempts automatic selection for supported apps
    3. Provides fallback instructions
    """
```

### Automatic Selection Methods
- **AppleScript automation**: For apps with scriptable interfaces
- **File system placement**: Copying to app-specific directories
- **System Preferences**: For system-level camera settings
- **Directory monitoring**: Some apps auto-detect new images

## 🛡️ Security & Permissions

### Required Permissions
1. **Accessibility Access**: 
   - System Preferences > Security & Privacy > Accessibility
   - Add Terminal, Script Editor, or your app

2. **File System Access**:
   - Apps may request permission to access Documents/Desktop
   - Grant as needed for background directories

### Privacy Considerations
- Camera background automation respects app sandboxing
- No sensitive data is accessed or modified
- Only image files are copied to appropriate directories

## 🔄 Automation Workflow

### 1. **File Placement**
```bash
~/Library/Application Support/[App]/Backgrounds/
~/Pictures/Camera Backgrounds/
~/Library/Containers/[App]/Data/Library/Backgrounds/
```

### 2. **App-Specific Automation**
- Zoom: AppleScript + file placement
- Teams: File placement + user notification
- FaceTime: System Preferences automation
- Others: File placement + manual selection

### 3. **Fallback Instructions**
Each method provides clear manual instructions if automation fails.

## 🎯 Best Practices

### For Developers
1. **Test each app individually** before batch operations
2. **Handle permissions gracefully** with clear user instructions
3. **Provide fallback methods** for when automation fails
4. **Log operations** for debugging and user feedback

### For Users
1. **Grant accessibility permissions** when prompted
2. **Keep apps updated** as UI automation may break with updates
3. **Check app-specific settings** if backgrounds don't appear
4. **Use manual selection** as backup when automation fails

## 🚨 Troubleshooting

### Common Issues

**Automation doesn't work:**
- Check accessibility permissions
- Ensure target app is running
- Try manual selection in app settings

**Images not appearing:**
- Verify image format (JPG/PNG typically supported)
- Check image file size (some apps have limits)
- Restart the target application

**Permission errors:**
- Grant file system access when prompted
- Run script with appropriate user permissions
- Check app-specific privacy settings

### Debug Commands
```bash
# Check if directories were created
ls -la ~/Pictures/Camera\ Backgrounds/
ls -la ~/Library/Application\ Support/zoom.us/data/VirtualBkgnd_Custom/

# Test with specific app
python camera_background_auto.py --app zoom --image test.jpg

# Check accessibility permissions
tccutil list Accessibility
```

## 📚 API Limitations

### Why Full Automation Is Limited
1. **Security**: macOS restricts programmatic control of camera settings
2. **Privacy**: Apps protect user privacy by limiting external control
3. **Sandboxing**: Modern apps run in sandboxes that limit file access
4. **UI Changes**: App updates frequently change automation targets

### Workarounds
- File system placement in known directories
- AppleScript for apps that support it
- System Preferences automation for system settings
- Clear manual instructions for users

## 🔮 Future Improvements

### Potential Enhancements
1. **Machine learning**: Detect UI elements dynamically
2. **App plugins**: Develop app-specific integrations
3. **System integration**: Request official APIs from app vendors
4. **User customization**: Allow users to specify preferred apps

### Contributing
Feel free to submit improvements for additional applications or better automation methods!
