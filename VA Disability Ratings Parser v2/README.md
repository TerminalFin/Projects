# VA Disability Parser - Simple & Cross-Platform

A streamlined, cross-platform tool to view and analyze your VA disability ratings data. Works on **Windows**, **Linux**, **macOS**, and **WSL2**.

## ✨ Features

- 🌐 **Load from VA.gov** - Opens login page, then provides clickable link to API
- 📁 **Load from File** - Import saved JSON files
- 🔍 **Search & Filter** - Find specific conditions, filter by service connection and static status
- 📊 **Sort** - Click any column to sort, default sorts Service Connected first
- 🧮 **VA Math Calculator** - See exactly how your combined rating is calculated
- 💾 **Export** - Save to CSV, TXT, Markdown, or Excel formats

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

**Q: Can I use Firefox/Edge/Safari?**  
A: Yes! Any browser works since you're just copying and pasting.

**Q: Does this work offline?**  
A: Yes, if you've saved the JSON file. The "Load from VA.gov" option requires internet to log in.

**Q: Can I share my exported files?**  
A: The exports contain your personal disability information. Share carefully!

## 📄 License

This tool is provided as-is for personal use in accessing and analyzing your own VA disability data.

## 🙏 Acknowledgments

Thanks to all veterans for your service! This tool aims to make it easier to understand and manage your VA benefits information.
