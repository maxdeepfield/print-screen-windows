# Open Paint on Print Screen (Windows)

This small Python utility listens for the Print Screen key and automatically opens Microsoft Paint (`mspaint`) and pastes the clipboard image into it.

New: press `Ctrl+Print Screen` to enter a snip-mode where you can draw a rectangle; only the selected area will be captured and pasted into Paint.

## Requirements
- Windows 10/11
- Python 3.8+

## Python dependencies
Install dependencies with:

```powershell
python -m pip install -r requirements.txt
```

Note: `requirements.txt` now includes `Pillow` and `pywin32` which are needed for the snip-mode clipboard support. Installing `pywin32` may produce build/install messages depending on your Python distribution.

## Run
Start the script from PowerShell:

```powershell
python .\open_paint_on_printscreen.py
```

The script runs in the foreground and prints `Listening for Print Screen. Press ESC to exit.`
Press `Print Screen` to open Paint and paste. Press `Esc` to stop the script.

Snip mode: hold `Ctrl` and press `Print Screen`, then draw a rectangle with the mouse. Release to capture and open Paint.

## Notes & Troubleshooting
- The script uses a global keyboard hook via the `keyboard` package. On some systems this may require running PowerShell as Administrator.
- If `pygetwindow` is installed the script will try to detect and activate the Paint window before pasting; otherwise it will wait briefly and then send `Ctrl+V`.
 - If `pygetwindow` is installed the script will try to detect and activate the Paint window before pasting; otherwise it will wait briefly and then send `Ctrl+V`.
 - Snip-mode requires `Pillow` and `pywin32` to copy images into the Windows clipboard. If snip-mode reports missing modules, install the full requirements file as above.

## Run on Startup (optional)
- Create a shortcut to run the script with your Python interpreter and place the shortcut in the Startup folder (`shell:startup`).
- Or create a scheduled task that runs at logon.

## Packaging
You can turn this into a single executable with `pyinstaller`:

```powershell
python -m pip install pyinstaller
python -m pyinstaller --onefile open_paint_on_printscreen.py
```

That produces an `.exe` in `dist/` you can add to Startup.

## Security
Be careful granting accessibility or admin privileges to apps that hook global keys.
