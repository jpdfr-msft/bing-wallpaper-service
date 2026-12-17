#!/usr/bin/env python3
"""
Quick test script to verify desktop wallpaper setting functionality
"""

import os
import sys
import subprocess
import logging
import io
import tempfile
import unittest
from unittest.mock import Mock, patch

from PIL import Image, ImageChops

# Add the current directory to the path so we can import from bing_wallpaper.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bing_wallpaper
from bing_wallpaper import set_desktop_wallpaper, setup_logging


class BackgroundServiceTests(unittest.TestCase):
    def test_extracts_country_from_bing_copyright(self):
        self.assertEqual(
            bing_wallpaper.extract_location_country({
                "title": "Titre marketing",
                "copyright": "Train de Tadami traversant le pont n°1, Japon (© Getty Images)"
            }),
            "Japon"
        )
        self.assertEqual(
            bing_wallpaper.extract_location_country({
                "title": "Titre marketing",
                "copyright": "Parc national, Utah, États-Unis (© photographe)"
            }),
            "États-Unis"
        )

    def test_generation_replaces_same_image_and_camera_copy(self):
        photos = []
        for color in ('blue', 'green'):
            image_bytes = io.BytesIO()
            Image.new('RGB', (1920, 1080), color).save(image_bytes, 'JPEG')
            photos.append(Mock(content=image_bytes.getvalue()))
        metadata = [
            Mock(text='{"images":[{"urlbase":"/first","title":"First photo"}]}'),
            Mock(text='{"images":[{"urlbase":"/second","title":"Second photo"}]}')
        ]

        with tempfile.TemporaryDirectory() as home:
            with patch.dict(os.environ, {'HOME': home}), \
                    patch.object(bing_wallpaper.requests, 'get',
                                 side_effect=[metadata[0], photos[0], metadata[1], photos[1]]):
                first_path = bing_wallpaper.download_bing_image()
                bing_wallpaper.set_camera_background(first_path)
                with open(first_path, 'rb') as image_file:
                    first_content = image_file.read()
                second_path = bing_wallpaper.download_bing_image()
                bing_wallpaper.set_camera_background(second_path)

            self.assertEqual(first_path, second_path)
            self.assertEqual(os.path.basename(second_path), 'bing-image-of-the-day.jpg')
            with open(second_path, 'rb') as image_file:
                second_content = image_file.read()
            self.assertNotEqual(first_content, second_content)
            camera_dir = os.path.join(home, 'Pictures', 'Camera Backgrounds')
            self.assertEqual(os.listdir(camera_dir), ['bing-image-of-the-day.jpg'])
            with open(os.path.join(camera_dir, 'bing-image-of-the-day.jpg'), 'rb') as image_file:
                self.assertEqual(image_file.read(), second_content)
            with Image.open(second_path) as rendered:
                self.assertGreater(rendered.getpixel((200, 200))[1], 100)

    def test_download_renders_logo_and_country(self):
        source_bytes = io.BytesIO()
        Image.new('RGB', (1920, 1080), 'blue').save(source_bytes, 'JPEG')
        logo_bytes = io.BytesIO()
        Image.new('RGB', (200, 100), 'red').save(logo_bytes, 'JPEG')
        metadata = Mock(
            text='{"images":[{"urlbase":"/test","title":"Marketing title",'
                 '"copyright":"Test place, Testland (© photographer)"}]}'
        )
        photo = Mock(content=source_bytes.getvalue())

        with tempfile.TemporaryDirectory() as home:
            os.makedirs(os.path.join(home, 'files'))
            logo_path = os.path.join(home, 'files', 'emea-dn-logo.jpeg')
            with open(logo_path, 'wb') as logo_file:
                logo_file.write(logo_bytes.getvalue())
            with patch.dict(os.environ, {'HOME': home}), \
                    patch.object(bing_wallpaper.requests, 'get', side_effect=[metadata, photo]), \
                    patch.object(bing_wallpaper, '__file__', os.path.join(home, 'bing_wallpaper.py')):
                image_path = bing_wallpaper.download_bing_image()

            with Image.open(image_path) as rendered:
                red, green, blue = rendered.getpixel((1800, 80))
                self.assertGreater(red, 200)
                self.assertLess(blue, 40)
                title_region = rendered.crop((900, 900, 1900, 1060))
                extrema = title_region.convert('L').getextrema()
                self.assertGreater(extrema[1], 200)
                self.assertLess(extrema[0], 30)
                with Image.open(io.BytesIO(source_bytes.getvalue())) as original:
                    self.assertIsNone(ImageChops.difference(
                        original.crop((100, 100, 500, 500)),
                        rendered.crop((100, 100, 500, 500))
                    ).getbbox())

    def test_camera_copies_branded_image_without_claiming_selection(self):
        with tempfile.TemporaryDirectory() as home:
            image_path = os.path.join(home, 'branded.jpg')
            with open(image_path, 'wb') as image_file:
                image_file.write(b'branded-image')
            with patch.dict(os.environ, {'HOME': home}), \
                    patch.object(bing_wallpaper.subprocess, 'run') as run, \
                    self.assertLogs(level='WARNING') as logs:
                bing_wallpaper.set_camera_background(image_path)
            run.assert_not_called()
            destination = os.path.join(home, 'Pictures', 'Camera Backgrounds', 'branded.jpg')
            with open(destination, 'rb') as image_file:
                self.assertEqual(image_file.read(), b'branded-image')
            self.assertIn('copied, not selected', logs.output[0])
            self.assertIn(destination, logs.output[0])

    def test_install_uses_current_python_and_records_startup_errors(self):
        with tempfile.TemporaryDirectory() as home:
            with patch.dict(os.environ, {'HOME': home}), \
                    patch.object(bing_wallpaper.subprocess, 'run'):
                self.assertTrue(bing_wallpaper.create_launch_agent())
            plist_path = os.path.join(home, 'Library', 'LaunchAgents',
                                      'com.user.bing-wallpaper-service.plist')
            with open(plist_path, 'rb') as plist_file:
                agent = bing_wallpaper.plistlib.load(plist_file)
            self.assertEqual(agent['ProgramArguments'], [
                sys.executable, os.path.abspath(bing_wallpaper.__file__)
            ])
            self.assertTrue(agent['StandardErrorPath'].endswith('.stderr.log'))

def test_wallpaper_setting():
    setup_logging()
    
    # Test with the downloaded Bing image
    image_path = os.path.expanduser('~/Pictures/Backgrounds/bing-image-of-the-day.jpg')
    
    if not os.path.exists(image_path):
        print(f"Error: Test image not found at {image_path}")
        print("Please run the main script first to download an image.")
        return False
    
    try:
        print(f"Testing wallpaper setting with: {image_path}")
        set_desktop_wallpaper(image_path)
        print("✅ Desktop wallpaper test completed successfully!")
        return True
    except Exception as e:
        print(f"❌ Error during test: {e}")
        return False

if __name__ == "__main__":
    test_wallpaper_setting()
