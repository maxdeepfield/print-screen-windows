#!/usr/bin/env python3
"""
Test script to manually trigger the capture functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the function directly
from open_paint_on_printscreen import capture_fullscreen_and_paste
import time

def main():
    print("Manually triggering capture functionality...")
    print("This should capture the screen and open Paint with the screenshot.")
    
    # Call the function directly
    capture_fullscreen_and_paste()
    
    print("Function called. Check if Paint opened with the screenshot.")
    print("Waiting 5 seconds...")
    time.sleep(5)
    print("Test completed.")

if __name__ == '__main__':
    main()