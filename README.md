# Bing Wallpaper Service for macOS

A service that downloads the Bing Image of the Day for use as your:
- Desktop wallpaper
- Microsoft Teams background
- macOS Camera background

## Features

- Automatically downloads the Bing Image of the Day
- Sets the desktop wallpaper and copies the image for Teams and camera backgrounds
- Auto-updates from GitHub repository
- Easy installation as a Launch Agent

## Requirements

- macOS Sequoia or later
- Python 3.x
- `requests` and `Pillow` (10.1 or later), installed with `python3 -m pip install requests 'Pillow>=10.1'`

The script overlays `files/emea-dn-logo.jpeg` at the top right of the image.
The JPEG has an opaque background. The country represented in the photo appears
at the bottom right, extracted from Bing's copyright metadata. If the logo is
missing, the image is generated with the country only.

The script copies the image and a thumbnail to existing local Teams background
folders. Teams may not detect files copied this way, and selection is not automatic.
Check Video effects before joining a meeting. If the image is missing, select Add
new and choose the generated image path shown in the script log. During a meeting,
open More actions > Video effects and settings and select Apply after choosing it.

## Installation

1. **Clone the Repository**:
   Clone this repository to your local machine using:
   ```
   git clone https://github.com/jpdfr-msft/bing-wallpaper-service.git
   ```

2. **Make the script executable**:
   ```
   chmod +x bing_wallpaper.py
   ```

3. **Install as a Launch Agent**:
   ```
   python3 -m venv venv
   venv/bin/python -m pip install requests 'Pillow>=10.1'
   venv/bin/python bing_wallpaper.py --install
   ```
  This will create a launch agent that runs at login and once daily, using the
  same Python environment. Install the dependencies in that environment first.
  Reinstall after adding Pillow if an older agent still uses `/usr/bin/python3`.
  Disable obsolete Bing launch agents that run older scripts; they can keep
  downloading an unbranded image alongside this service. Startup errors are
  recorded in `~/Library/Logs/bing_wallpaper_service.stderr.log`.

### macOS camera selection

The script copies the branded image but does **not** select it in macOS.
While the camera is active, open the macOS camera menu > Background > Choose
Image and choose the generated `bing-image-of-the-day.jpg` in
`~/Pictures/Camera Backgrounds/`. The exact path is logged.
This filename stays the same: each generation replaces its contents and the
camera copy. macOS may cache an imported background; replacing the file does not
guarantee that macOS refreshes it without manual selection.

## Manual Usage

If you prefer to run the script manually:

```
python3 bing_wallpaper.py
```

## Automatic Updates

The script automatically checks for updates when run. If a new version is available, it will:
1. Download the latest script from GitHub
2. Create a backup of the current script
3. Replace the script with the new version
4. Restart itself with the updated code

## Repository Setup for Development

If you're developing this project, here's how to set up GitHub releases:

1. Create the GitHub repository
2. Update the `REPO_URL` variable in the script with your actual repository URL
3. Create a GitHub Actions workflow in `.github/workflows/release.yml`:

```yaml
name: Release

on:
  push:
    tags:
      - "v*"

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v3
        
      - name: Create Release
        id: create_release
        uses: softprops/action-gh-release@v1
        with:
          files: |
            bing_wallpaper.py
            LICENSE
            README.md
          draft: false
          prerelease: false
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

4. Tag and push to create a release:
```
git tag v1.0.0
git push origin v1.0.0
```

## License

This project is licensed under the MIT License. See the LICENSE file for details.