# VA Disability Parser - Quick Start Guide

## One-Minute Setup

### Windows
1. Open Command Prompt or PowerShell
2. Run: `install.bat`
3. Run: `python ratingsEval_GUI_simple.py`

### Linux / macOS / WSL2
1. Open Terminal
2. Run: `chmod +x install.sh && ./install.sh`
3. Run: `python3 ratingsEval_GUI_simple.py`

## One-Minute Usage

1. Click **"Load from VA.gov"**
2. Log in when browser opens
3. Click **"Open API Page"** link in the dialog
4. Press **Ctrl+A** (select all JSON)
5. Press **Ctrl+C** (copy)
6. Return to app and press **Ctrl+V** (paste)
7. Click **"Load Data"**

Done! Your VA disability data is now loaded.

## That's It!

For more details, see README_simple.md

## Common Issues

**"No module named tkinter"**
- Windows: Reinstall Python, check "tcl/tk and IDLE"
- Linux/WSL2: `sudo apt install python3-tk`
- macOS: Use Python from python.org

**"No module named pandas"**
```bash
pip install pandas openpyxl tabulate
```

**Browser doesn't open**
- Manually go to: https://api.va.gov/v0/rated_disabilities
- Follow same steps (copy/paste JSON)

## File Locations

### Windows
- Run from: Anywhere
- Downloads: `C:\Users\YourName\Downloads\`
- Save exports: Anywhere you choose

### Linux/macOS
- Run from: Anywhere
- Downloads: `~/Downloads/`
- Save exports: Anywhere you choose

### WSL2
- Run from: Anywhere in WSL2
- Windows Downloads: `/mnt/c/Users/YourName/Downloads/`
- Save exports: Anywhere in WSL2 or `/mnt/c/` for Windows access

## Features at a Glance

- 🔍 **Search**: Type to filter all data
- 📊 **Sort**: Click column headers
- 🎯 **Filter**: Dropdowns for Service Connection and Static status
- 🧮 **VA Math**: Click "Total VA Rating" to see calculation breakdown
- 💾 **Export**: CSV, TXT, Markdown, or Excel
- 🖥️ **Cross-Platform**: Works everywhere

## Tips

**WSL2 Users:**
- The app opens your Windows browser (this is correct!)
- You can save exports to `/mnt/c/` to access from Windows

**First Time Users:**
- The default sort shows Service Connected disabilities first
- Ratings are sorted highest to lowest
- You can click any column header to re-sort
- Click the blue "Total VA Rating" text to see how your rating is calculated

**Understanding Your Rating:**
- The VA uses "VA Math" to combine disabilities (not simple addition)
- Click your total rating to see the step-by-step calculation
- Only Service Connected disabilities count toward your combined rating

**Privacy:**
- No data is sent anywhere
- Everything runs locally
- Your VA credentials are never entered in this app

## Need Help?

See the full README_simple.md for detailed troubleshooting and platform-specific information.
