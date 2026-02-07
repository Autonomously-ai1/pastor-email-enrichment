# Pastor Email Enrichment Dashboard

A user-friendly web interface for enriching church CSV files with pastor email addresses.

## 🚀 Quick Start

### 1. Install Streamlit (if not already installed)

```bash
pip3 install streamlit
```

Or install all requirements:

```bash
pip3 install -r requirements.txt
```

### 2. Launch the Dashboard

```bash
streamlit run dashboard.py
```

The dashboard will automatically open in your web browser at `http://localhost:8501`

## 📖 How to Use

### Step 1: Upload Your CSV

1. Click on "Browse files" or drag and drop your CSV file
2. The system will automatically detect your church data
3. Preview the first few rows to verify the data loaded correctly

### Step 2: Configure Settings (Optional)

In the sidebar, you can:
- Adjust the **Request Delay** (default: 2 seconds)
  - Higher delay = more respectful to websites but slower processing
  - Lower delay = faster but may get rate-limited
- Check which API keys are configured

### Step 3: Start Processing

1. Click the **"Start Processing"** button
2. Watch the progress bar and statistics update in real-time
3. See live counts of:
   - Churches processed
   - Emails found
   - High confidence matches
   - Websites discovered

### Step 4: Download Results

1. Switch to the **"Results"** tab
2. View final statistics and breakdowns
3. Click **"Download Enriched CSV"** to save your results
4. Preview the results with various filters:
   - All results
   - Only emails found
   - Only no emails
   - By confidence level

## 📊 Dashboard Features

### Real-Time Progress Tracking
- Live progress bar showing current status
- Real-time statistics updating as each church is processed
- Current church being processed

### Comprehensive Statistics
- **Total processed**: Number of churches completed
- **Emails found**: Count and success rate percentage
- **High confidence**: Emails found directly on websites
- **Websites found**: Churches with discoverable websites

### Results Analysis
- **Filter results**: View specific subsets of data
- **Source breakdown**: See where emails were found
- **Confidence breakdown**: Distribution of confidence levels
- **Preview table**: Sortable, searchable results

### Download Options
- Download enriched CSV with timestamp
- All original data preserved
- New columns added:
  - `pastor_name_found`
  - `pastor_email_found`
  - `email_source`
  - `email_confidence`
  - `website_found`
  - `last_updated`
  - `notes`

## 🎨 Dashboard Screenshots

### Upload & Process Tab
- Clean, simple file upload
- Data preview
- Start button
- Real-time progress tracking

### Results Tab
- Final statistics dashboard
- Download button
- Filterable data preview
- Visual breakdowns

## ⚙️ Configuration

### API Keys (Optional but Recommended)

Edit the [.env](.env) file to add your API keys:

```bash
# Google Custom Search API (Recommended for better results)
GOOGLE_API_KEY=your_google_api_key
GOOGLE_SEARCH_ENGINE_ID=your_cx_id

# Hunter.io API (Optional - for additional email discovery)
HUNTER_API_KEY=your_hunter_key
```

The dashboard will show which APIs are configured in the sidebar.

### Performance Settings

**Request Delay:**
- **1 second**: Fastest, but may get rate-limited
- **2 seconds**: Recommended balance (default)
- **3-5 seconds**: Most respectful, slowest

**Processing Time Estimates:**
- 50 churches: ~3-5 minutes (2s delay)
- 100 churches: ~6-10 minutes
- 200 churches: ~12-20 minutes

## 🔧 Troubleshooting

### Dashboard won't start
```bash
# Make sure Streamlit is installed
pip3 install streamlit

# Try running with full path
streamlit run "/Users/admin/Claude code/Lead scraping/dashboard.py"
```

### "Module not found" errors
```bash
# Reinstall all requirements
pip3 install -r requirements.txt
```

### Dashboard is slow
- Increase the request delay in settings
- Check your internet connection
- Add Google API key for faster searches

### Can't upload CSV
- Make sure file is a valid CSV
- Check that CSV has a column with church names
- Try opening the CSV in Excel/Numbers to verify format

## 💡 Tips for Best Results

1. **Prepare Your CSV**
   - Ensure church names are accurate
   - Include city and state columns if possible
   - Remove duplicate entries

2. **Use API Keys**
   - Google Custom Search dramatically improves accuracy
   - Hunter.io finds additional emails

3. **Review Results**
   - Check "High Confidence" emails first
   - Manually verify "Medium" and "Low" confidence results
   - Use the filter to focus on specific subsets

4. **Process in Batches**
   - For large files (500+ churches), consider processing in smaller batches
   - The dashboard saves results after processing

## 🆚 Dashboard vs Command Line

### Use the Dashboard When:
- ✅ You prefer a visual interface
- ✅ You want to see real-time progress
- ✅ You need to review results immediately
- ✅ You're processing small to medium datasets (<500 churches)

### Use Command Line When:
- ✅ Processing very large datasets (1000+ churches)
- ✅ You want to run in the background
- ✅ You need to automate/schedule processing
- ✅ You're comfortable with terminal commands

## 📞 Need Help?

- Check the main [USAGE_GUIDE.md](USAGE_GUIDE.md) for detailed information
- Review [workflows/enrich_pastor_emails.md](workflows/enrich_pastor_emails.md) for process details
- Check the [README.md](README.md) for system overview

## 🔒 Privacy & Security

- All processing happens locally on your computer
- No data is sent to external servers (except for web searches and API calls)
- CSV files are not stored by the dashboard
- Results are only saved when you click Download

---

**Enjoy enriching your church data! 📧✨**
