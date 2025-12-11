#!/usr/bin/env python3
"""
Open MS Paint and paste clipboard image when Print Screen is pressed.

Usage:
  python open_paint_on_printscreen.py

Press ESC to exit.
"""

import time
import subprocess
import threading
import io
import sys
import os

# Suppress all output for stealth mode
class NullWriter:
    def write(self, txt):
        pass
    
    def flush(self):
        pass

# Redirect stdout and stderr to suppress output
sys.stdout = NullWriter()
sys.stderr = NullWriter()

try:
    import keyboard
    import pyautogui
except Exception:
    print("Missing dependencies. Run: python -m pip install -r requirements.txt")
    raise

try:
    import pygetwindow as gw
except Exception:
    gw = None

try:
    # Pillow and win32clipboard are used to put a captured image onto the Windows clipboard
    from PIL import Image
    import win32clipboard
    import win32con
except Exception:
    # We'll only require these when using snip mode (Ctrl+PrintScreen)
    Image = None
    win32clipboard = None
    win32con = None

try:
    import tkinter as tk
except Exception:
    tk = None


def open_paint_and_paste():
    # Small delay to allow the OS to update the clipboard after the keypress
    time.sleep(0.05)
    subprocess.Popen(["mspaint"])

    # Wait for the Paint window to appear and become ready, then paste
    for _ in range(50):
        if gw:
            wins = gw.getWindowsWithTitle("Paint")
            if wins:
                try:
                    wins[0].activate()
                except Exception:
                    pass
                time.sleep(0.05)
                pyautogui.hotkey("ctrl", "v")
                return
        else:
            # If pygetwindow isn't available, wait a bit and then try to paste
            time.sleep(0.1)
        time.sleep(0.1)

    # Final attempt to paste in case window detection failed
    try:
        pyautogui.hotkey("ctrl", "v")
    except Exception:
        pass


def capture_fullscreen_and_paste():
    """Capture the full screen, save to temp file, then open Paint with the file."""
    try:
        # Capture the full screen
        img = pyautogui.screenshot()
    except Exception as e:
        print('Failed to take screenshot:', e)
        return

    # Save to a temporary file
    import tempfile
    import os
    temp_file = None
    try:
        # Create a temporary file
        temp_fd, temp_file = tempfile.mkstemp(suffix='.png')
        # Close the file descriptor as we'll use the filename with PIL
        os.close(temp_fd)
        
        # Save the image
        img.save(temp_file)
    except Exception as e:
        print('Failed to save temporary file:', e)
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)
        return

    # Small delay to ensure file is written
    time.sleep(0.1)
    
    try:
        # Open Paint with the temporary file
        subprocess.Popen(["mspaint", temp_file])
    except Exception as e:
        print('Failed to open Paint:', e)
        # Clean up the temporary file
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)
        return
        
    # Clean up the temporary file after a delay
    def cleanup_temp_file():
        time.sleep(5)  # Wait 5 seconds before cleaning up
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass  # Ignore cleanup errors
    
    # Run cleanup in a separate thread so it doesn't block
    threading.Thread(target=cleanup_temp_file, daemon=True).start()


def on_key(event=None):
    # Run the capture/fullscreen/paste flow in a background thread so we don't block the hook
    threading.Thread(target=capture_fullscreen_and_paste, daemon=True).start()


def set_image_to_clipboard(pil_image):
    """Put a PIL Image onto the Windows clipboard as a DIB (so Ctrl+V works in Paint)."""
    if not pil_image:
        return
    if win32clipboard is None:
        raise RuntimeError("win32clipboard/Pillow not available — install pywin32 and pillow")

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


def snip_overlay():
    """Show a fullscreen transparent Tk window to let the user draw a rectangle. Returns bbox (left, top, width, height) or None."""
    if tk is None:
        raise RuntimeError('Tkinter not available')

    root = tk.Tk()
    root.attributes('-fullscreen', True)
    root.attributes('-topmost', True)
    root.attributes('-alpha', 0.3)
    root.config(cursor='cross')

    canvas = tk.Canvas(root, cursor='cross', bg='black')
    canvas.pack(fill=tk.BOTH, expand=True)

    start_x = start_y = cur_rect = None

    bbox = {}

    def on_button_down(event):
        nonlocal start_x, start_y, cur_rect
        start_x = event.x_root
        start_y = event.y_root
        cur_rect = canvas.create_rectangle(start_x, start_y, start_x, start_y, outline='red', width=2)

    def on_move(event):
        nonlocal cur_rect
        if cur_rect:
            canvas.coords(cur_rect, start_x, start_y, event.x_root, event.y_root)

    def on_button_up(event):
        nonlocal bbox
        end_x = event.x_root
        end_y = event.y_root
        left = min(start_x, end_x)
        top = min(start_y, end_y)
        right = max(start_x, end_x)
        bottom = max(start_y, end_y)
        bbox['rect'] = (left, top, right - left, bottom - top)
        root.quit()

    canvas.bind('<ButtonPress-1>', on_button_down)
    canvas.bind('<B1-Motion>', on_move)
    canvas.bind('<ButtonRelease-1>', on_button_up)

    try:
        root.mainloop()
    finally:
        root.destroy()

    return bbox.get('rect')


def snip_then_paint():
    """Workflow for Ctrl+PrintScreen: let user draw selection, copy to clipboard, then open Paint and paste."""
    try:
        rect = snip_overlay()
    except Exception as e:
        print('Snip overlay failed:', e)
        return

    if not rect:
        print('No selection made.')
        return

    left, top, width, height = rect
    try:
        img = pyautogui.screenshot(region=(left, top, width, height))
    except Exception as e:
        print('Failed to take screenshot:', e)
        return

    # Save to a temporary file
    import tempfile
    import os
    temp_file = None
    try:
        # Create a temporary file
        temp_fd, temp_file = tempfile.mkstemp(suffix='.png')
        # Close the file descriptor as we'll use the filename with PIL
        os.close(temp_fd)
        
        # Save the image
        img.save(temp_file)
    except Exception as e:
        print('Failed to save temporary file:', e)
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)
        return

    # Small delay to ensure file is written
    time.sleep(0.1)
    
    try:
        # Open Paint with the temporary file
        subprocess.Popen(["mspaint", temp_file])
    except Exception as e:
        print('Failed to open Paint:', e)
        # Clean up the temporary file
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)
        return
        
    # Clean up the temporary file after a delay
    def cleanup_temp_file():
        time.sleep(5)  # Wait 5 seconds before cleaning up
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass  # Ignore cleanup errors
    
    # Run cleanup in a separate thread so it doesn't block
    threading.Thread(target=cleanup_temp_file, daemon=True).start()


def main():
    print("Listening for Print Screen. Press ESC to exit.")
    
    # Flag to prevent double triggering
    processing_key = threading.Lock()

    def guarded_on_key():
        # Prevent multiple simultaneous executions
        if processing_key.acquire(False):  # Non-blocking acquire
            try:
                on_key()
            finally:
                # Release the lock after a short delay to prevent rapid retriggering
                def release_lock():
                    time.sleep(0.5)
                    processing_key.release()
                threading.Thread(target=release_lock, daemon=True).start()

    def guarded_snip_then_paint():
        # Prevent multiple simultaneous executions
        if processing_key.acquire(False):  # Non-blocking acquire
            try:
                # Run in a separate thread to not block the hotkey handler
                def run_snip():
                    try:
                        snip_then_paint()
                    finally:
                        processing_key.release()
                threading.Thread(target=run_snip, daemon=True).start()
            except:
                processing_key.release()

    # Register handlers for regular Print Screen key (without Ctrl)
    # We use suppress=True to prevent the key event from propagating
    try:
        keyboard.add_hotkey('print screen', guarded_on_key, suppress=True)
    except Exception:
        pass
    try:
        keyboard.add_hotkey('print_screen', guarded_on_key, suppress=True)
    except Exception:
        pass

    # Register snip-mode: Ctrl+PrintScreen to let the user draw a rectangle
    # We use suppress=True to prevent the key event from propagating
    try:
        keyboard.add_hotkey('ctrl+print screen', guarded_snip_then_paint, suppress=True)
    except Exception:
        pass
    try:
        keyboard.add_hotkey('ctrl+print_screen', guarded_snip_then_paint, suppress=True)
    except Exception:
        pass

    # Keep the script running until the user presses ESC
    keyboard.wait('esc')


if __name__ == '__main__':
    main()
