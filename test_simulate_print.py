#!/usr/bin/env python3
"""
Simulate a Print Screen keypress using pyautogui.

Usage:
  python test_simulate_print.py [delay_seconds]

This script waits a short delay then sends a 'printscreen' keypress.
"""

import time
import sys

try:
    import pyautogui
except Exception as e:
    print("Missing dependency 'pyautogui'. Install with: python -m pip install pyautogui")
    raise


def main():
    delay = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    print(f"Waiting {delay} seconds before sending Print Screen...")
    time.sleep(delay)
    try:
        # 'printscreen' is the key name pyautogui recognizes on many platforms
        pyautogui.press('printscreen')
        print("Sent 'printscreen' key press.")
    except Exception as e:
        print('Failed to send key press:', e)


if __name__ == '__main__':
    main()
