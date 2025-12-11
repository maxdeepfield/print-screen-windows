#!/usr/bin/env python3
"""
Test script to verify screenshot and clipboard functionality.
"""

import pyautogui
from PIL import Image
import win32clipboard
import win32con
import io
import time

def set_image_to_clipboard(pil_image):
    """Put a PIL Image onto the Windows clipboard as a DIB (so Ctrl+V works in Paint)."""
    if not pil_image:
        return
    output = io.BytesIO()
    # BMP format includes a 14-byte file header that must be removed for CF_DIB
    pil_image.convert('RGB').save(output, 'BMP')
    data = output.getvalue()[14:]

    # Retry clipboard operations in case of failure
    for i in range(3):
        try:
            win32clipboard.OpenClipboard()
            try:
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(win32con.CF_DIB, data)
                return  # Success
            finally:
                win32clipboard.CloseClipboard()
        except Exception as e:
            if i == 2:  # Last attempt
                raise
            time.sleep(0.1)  # Wait a bit before retrying

def main():
    print("Taking screenshot...")
    try:
        # Capture the full screen
        img = pyautogui.screenshot()
        print("Screenshot taken successfully")
        
        # Save to file for verification
        img.save("test_screenshot.png")
        print("Screenshot saved as test_screenshot.png")
        
        # Put the image on the clipboard
        print("Setting image to clipboard...")
        set_image_to_clipboard(img)
        print("Image set to clipboard successfully")
        
        print("Test completed. You can now open Paint and press Ctrl+V to paste the screenshot.")
        
    except Exception as e:
        print(f'Error: {e}')

if __name__ == '__main__':
    main()