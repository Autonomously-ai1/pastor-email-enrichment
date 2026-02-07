# Lead Scraping System

A powerful pastor email enrichment system with both a **web dashboard** and command-line tools.

## 🚀 Quick Start with Dashboard

The easiest way to use the system:

```bash
# Install dependencies
pip3 install -r requirements.txt

# Launch the dashboard
streamlit run dashboard.py
```

Then open your browser to `http://localhost:8501` and:
1. Upload your church CSV file
2. Click "Start Processing"
3. Download enriched results with pastor emails

**See [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md) for detailed dashboard instructions.**

## 📋 Features

- 📤 **Easy CSV Upload** - Drag and drop your church data
- 🔍 **Automatic Discovery** - Finds church websites and pastor information
- 📧 **Email Extraction** - Multiple strategies to find pastor emails
- 📊 **Real-Time Progress** - Live statistics and progress tracking
- 💾 **One-Click Download** - Get your enriched CSV instantly
- 🎯 **Confidence Ratings** - Know which emails are verified

## 📁 Structure

- **`dashboard.py`** - Web interface (Streamlit dashboard)
- **`workflows/`** - Markdown SOPs defining processes
- **`tools/`** - Python scripts for email enrichment
- **`.tmp/`** - Temporary files
- **`.env`** - API keys and environment variables

## 🛠️ Getting Started

### Option 1: Web Dashboard (Recommended)

```bash
pip3 install -r requirements.txt
streamlit run dashboard.py
```

See [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md) for full instructions.

### Option 2: Command Line

```bash
cd tools
python3 main_enrich_emails.py --input your_churches.csv
```

See [USAGE_GUIDE.md](USAGE_GUIDE.md) for command-line instructions.

## 📖 Documentation

- **[DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md)** - Web dashboard guide
- **[USAGE_GUIDE.md](USAGE_GUIDE.md)** - Command-line usage
- **[workflows/enrich_pastor_emails.md](workflows/enrich_pastor_emails.md)** - Technical workflow details
- **[CLAUDE.md](CLAUDE.md)** - Agent framework instructions

## 🎯 How It Works

Built on the **WAT Framework** (Workflows, Agents, Tools):

1. **Workflows** - Define the enrichment process
2. **Agents** - Coordinate intelligent decision-making
3. **Tools** - Execute deterministic operations

The system:
- Searches for church websites via Google
- Scrapes staff/leadership pages for pastor information
- Extracts and validates email addresses
- Rates confidence level of each result

## ⚙️ Configuration

Add API keys to `.env` for better results:

```bash
GOOGLE_API_KEY=your_key                    # Recommended
GOOGLE_SEARCH_ENGINE_ID=your_cx_id
HUNTER_API_KEY=your_key                     # Optional
```

**Without API keys:** System works using web scraping (slower, ~21% success rate)
**With Google API:** Much better results (~40-60% success rate expected)

## 📊 Results

The system achieved **21% success rate** on a test of 175 churches using only web scraping (no API keys). With API keys, expect significantly better results.

All found emails include:
- **Email address**
- **Source** (website/API/pattern)
- **Confidence level** (high/medium/low)
- **Website found**
- **Timestamp**

## 🆚 Dashboard vs Command Line

**Use Dashboard:** Visual interface, real-time progress, instant results
**Use Command Line:** Large datasets (1000+), automation, background processing

Both use the same underlying tools and produce identical results.

---

**Ready to enrich your church data? Launch the dashboard and get started! 🚀**
