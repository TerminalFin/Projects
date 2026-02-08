# VA Disability Parser - Simple & Cross-Platform

A streamlined, cross-platform tool to view and analyze your VA disability ratings data. Works on **Windows**, **Linux**, **macOS**, and **WSL2**.

## ✨ Features

- 🌐 **Load from VA.gov** - Opens login page, then provides clickable link to API
- 📁 **Load from File** - Import saved JSON files
- 🔍 **Search & Filter** - Find specific conditions, filter by service connection and static status
- 📊 **Sort** - Click any column to sort, default sorts Service Connected first
- 🧮 **VA Math Calculator** - See exactly how your combined rating is calculated
- 💾 **Export** - Save to CSV, TXT, Markdown, or Excel formats
- 🖥️ **Cross-Platform** - Works everywhere Python runs

## 🚀 Quick Start

### Installation

#### All Platforms (Windows, Linux, macOS, WSL2)

**Step 1: Install System Packages**

- **Debian/Ubuntu/WSL2:**
  ```bash
  sudo apt update
  sudo apt install python3-tk python3-pip
  ```

- **macOS:**
  ```bash
  # Python 3 from python.org includes Tkinter
  # Or via Homebrew:
  brew install python-tk
  ```

- **Windows:**
  ```powershell
  # Python from python.org includes Tkinter
  # No additional system packages needed
  ```

**Step 2: Install Python Packages**

```bash
pip install -r requirements_simple.txt
```

Or install individually:
```bash
pip install pandas openpyxl tabulate
```

**Step 3: Run the Application**

```bash
python3 ratingsEval_GUI_simple.py
```

On Windows you can also use:
```powershell
python ratingsEval_GUI_simple.py
```

## 📖 How to Use

### Method 1: Load from VA.gov (Recommended)

This is the easiest method and works on all platforms!

1. Click **"Load from VA.gov"** button
2. Your web browser will open to the VA.gov **login page**
3. **Log in to VA.gov** (ID.me, Login.gov, DS Logon, or My HealtheVet)
4. Complete any authentication steps (2FA, etc.)
5. Once logged in, **click the blue "Open API Page" link** in the app dialog
6. A new browser tab will open showing JSON data
7. **Select all text** on that page (Ctrl+A on Windows/Linux, Cmd+A on Mac)
8. **Copy** (Ctrl+C on Windows/Linux, Cmd+C on Mac)
9. Return to the app and **paste** into the text box (Ctrl+V or Cmd+V)
10. Click **"Load Data"**

**That's it!** Your data will be displayed in the app.

### Method 2: Load from File

If you prefer to save the JSON first:

1. In your web browser, log in to va.gov
2. Navigate to: `https://api.va.gov/v0/rated_disabilities`
3. Save the page (Right-click → Save As → save as .json or .txt)
4. In the app, click **"Open File"**
5. Select your saved file

## 🎯 Using the App

### Understanding Your Combined Rating

After loading your data, you'll see **"Total VA Rating: XX% (click for details)"** in the top right of the window.

Click on this text to see:
- **Step-by-step calculation** showing how each disability is combined
- **VA Math formula** explanation
- **Summary table** of all service connected disabilities
- **Final combined rating** rounded to nearest 10%

The VA doesn't simply add disability percentages together. Instead, they use a specific formula that considers how much of you remains "able-bodied" after each disability. The calculator shows you exactly how this works for your specific disabilities.

**Note:** Only Service Connected disabilities are included in the combined rating calculation, and they're combined from highest to lowest percentage.

### Filtering

- **Service Connection:** Show only Service Connected or Not Service Connected disabilities
- **Static Status:** Show only Static or Non-Static disabilities
- Combine filters to narrow down results

### Searching

- Type in the search box to filter across all fields
- Searches: Decision, Rating %, Condition, Description, and Static status
- Results update as you type

### Sorting

- Click any column header to sort by that column
- Click again to reverse the sort order
- Click **"Reset Sort"** to return to default (Service Connected first, then by rating % descending)

### Exporting

1. Click **"Export"** button
2. Choose format:
   - **1** - CSV (for spreadsheets, databases)
   - **2** - TXT (tab-separated, plain text)
   - **3** - Markdown (for documentation, GitHub)
   - **4** - XLSX (Excel format)
3. Choose save location
4. Done!

## 🔧 Troubleshooting

### GUI Doesn't Open

**Debian/Ubuntu/WSL2:**
```bash
sudo apt install python3-tk
```

**macOS:**
- Make sure Python was installed from python.org or Homebrew
- Tkinter should be included

**Windows:**
- Reinstall Python from python.org
- Make sure "tcl/tk and IDLE" is checked during installation

### Browser Doesn't Open

The app uses Python's `webbrowser` module which should work automatically. If it doesn't open:

1. Manually navigate to: `https://api.va.gov/v0/rated_disabilities`
2. Follow the same steps (log in, copy JSON, paste in app)

### "No module named 'pandas'" (or openpyxl, tabulate)

```bash
pip install pandas openpyxl tabulate
```

Or:
```bash
pip install -r requirements_simple.txt
```

### Can't Find Windows Downloads in WSL2

The path is usually:
```
/mnt/c/Users/YourUsername/Downloads
```

Replace `YourUsername` with your actual Windows username.

### JSON Parse Error

Make sure you copied **ALL** the text from the browser:
- The JSON should start with `{` and end with `}`
- Use Select All (Ctrl+A) to ensure you got everything
- Don't copy any browser chrome or extra text

### Export to Excel Fails

Make sure openpyxl is installed:
```bash
pip install openpyxl
```

## 🖥️ Platform-Specific Notes

### Windows
- Works with Python 3.6+
- Opens default browser (usually Edge or Chrome)
- File paths use backslashes: `C:\Users\Name\file.json`

### Linux
- Works with Python 3.6+
- Opens default browser (Firefox, Chrome, etc.)
- Requires `python3-tk` package

### macOS
- Works with Python 3.6+
- Opens default browser (Safari, Chrome, etc.)
- Tkinter included with official Python.org installer

### WSL2
- Opens Windows browser automatically (this is correct!)
- Can access Windows files at `/mnt/c/`
- Use **📁 Windows Downloads** button for quick access
- Requires WSLg (Windows 11 or recent Windows 10) for GUI

## 📝 What Gets Loaded

The app displays:
- **Decision** - Service Connected or Not Service Connected
- **Rating %** - Disability rating percentage
- **Code** - VA diagnostic type code
- **Condition** - Diagnostic type name (capitalized for readability)
- **Description** - Detailed diagnostic text (capitalized for readability)
- **Static** - Whether the rating is static (Yes/No)

## 🔐 Privacy & Security

- **No data is stored** by the application
- **No network requests** are made by the app (only your browser)
- All data processing happens **locally** on your computer
- Your VA.gov credentials are **never** entered in this app
- The app only parses the JSON data you provide

## ❓ FAQ

**Q: Do I need to install Chrome or Chromium?**  
A: No! This version doesn't use Selenium. It just opens your default browser.

**Q: Can I use Firefox/Edge/Safari?**  
A: Yes! Any browser works since you're just copying and pasting.

**Q: Does this work offline?**  
A: Yes, if you've saved the JSON file. The "Load from VA.gov" option requires internet to log in.

**Q: How often should I refresh my data?**  
A: Whenever you want current data. VA disability ratings don't change frequently.

**Q: Can I share my exported files?**  
A: The exports contain your personal disability information. Share carefully!

**Q: Will this work on Raspberry Pi?**  
A: Yes! As long as you can install Python 3 and Tkinter.

## 🆘 Getting Help

If you encounter issues:

1. Check the Troubleshooting section above
2. Make sure you have the latest version of the script
3. Verify Python 3.6+ is installed: `python3 --version`
4. Verify Tkinter works: `python3 -c "import tkinter"`
5. Verify pandas works: `python3 -c "import pandas"`

## 📄 License

This tool is provided as-is for personal use in accessing and analyzing your own VA disability data.

## 🙏 Acknowledgments

Thanks to all veterans for your service! This tool aims to make it easier to understand and manage your VA benefits information.
