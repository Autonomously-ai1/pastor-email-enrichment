# Pastor Email Enrichment - Usage Guide

This system automatically finds and enriches pastor email addresses for churches in your CSV file.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys (Optional but Recommended)

Edit [.env](.env) and add your API keys:

```bash
# Recommended: Google Custom Search API
GOOGLE_API_KEY=your_google_api_key
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id

# Optional: Hunter.io for email finding
HUNTER_API_KEY=your_hunter_api_key
```

**Note:** The system will work without API keys using web scraping fallbacks, but API keys improve accuracy and reliability.

### 3. Prepare Your CSV File

Your CSV should contain church data with at minimum:
- Church name (required)
- Location info (city, state) - helpful
- Any existing email/website data

Example CSV structure:
```csv
Church Name,City,State,Email,Website
First Baptist Church,Austin,TX,,
Grace Community,Dallas,TX,info@gracedallas.org,
```

### 4. Run the Enrichment

```bash
cd tools
python main_enrich_emails.py --input /path/to/your/churches.csv
```

The system will:
1. Parse your CSV
2. Search for each church online
3. Find church websites
4. Discover pastor names
5. Extract/find pastor email addresses
6. Generate an enriched CSV with results

### 5. Get Your Results

Output will be saved to `.tmp/churches_enriched_[timestamp].csv` with these new columns:
- `pastor_name_found` - Discovered pastor name
- `pastor_email_found` - Found email address
- `email_source` - How we found it (website_scraping/hunter_api/pattern_guess)
- `email_confidence` - Confidence level (high/medium/low)
- `website_found` - Church website URL
- `last_updated` - Timestamp
- `notes` - Any relevant notes

## Advanced Usage

### Specify Output File

```bash
python main_enrich_emails.py --input churches.csv --output results.csv
```

### Adjust Request Delay (Be Respectful)

```bash
# Wait 5 seconds between requests (default is 2)
python main_enrich_emails.py --input churches.csv --delay 5
```

### Resume After Interruption

If the process is interrupted, you can resume:

```bash
python main_enrich_emails.py --input churches.csv --resume
```

## How It Works

### Strategy 1: Website Scraping (High Confidence)
- Searches for church website
- Checks staff/leadership/contact pages
- Extracts emails from HTML
- Prioritizes emails containing pastor names

### Strategy 2: Hunter.io API (Medium Confidence)
- Searches email patterns for the church domain
- Filters for pastor/minister positions
- Returns verified email addresses

### Strategy 3: Pattern Matching (Low Confidence)
- Generates common email patterns based on pastor name
- Examples: pastor@church.org, firstname.lastname@church.org
- These are unverified guesses

## Understanding Results

### Email Confidence Levels

**High Confidence:**
- Email found directly on church website
- Usually on staff/leadership pages
- Associated with pastor name/title

**Medium Confidence:**
- Found via Hunter.io API
- Matches domain and position
- Verified to exist but not confirmed as current pastor

**Low Confidence:**
- Generated pattern (not verified)
- Needs manual verification
- May or may not be correct

### Email Sources

- `website_scraping` - Found on church website (most reliable)
- `hunter_api` - Found via Hunter.io API
- `pattern_guess` - Generated based on common patterns (verify manually)

## Testing Individual Tools

You can test each tool independently:

### Test Church Search
```bash
python find_church_info.py "First Baptist Church" "Austin, TX"
```

### Test Email Finding
```bash
python find_pastor_email.py "https://churchwebsite.com" "John Smith"
```

### Test CSV Parsing
```bash
python parse_church_csv.py churches.csv
```

## API Key Setup Instructions

### Google Custom Search API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable "Custom Search API"
4. Create credentials (API key)
5. Go to [Programmable Search Engine](https://programmablesearchengine.google.com/)
6. Create a new search engine
7. Set "Search the entire web" option
8. Copy the Search Engine ID (CX)

Add to `.env`:
```
GOOGLE_API_KEY=your_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_cx_here
```

### Hunter.io API

1. Sign up at [Hunter.io](https://hunter.io/)
2. Go to API section
3. Copy your API key
4. Free tier: 25 searches/month

Add to `.env`:
```
HUNTER_API_KEY=your_hunter_key_here
```

## Troubleshooting

### "No module named 'dotenv'"
```bash
pip install python-dotenv
```

### "Rate limited" or "Too many requests"
- Increase the delay: `--delay 5`
- Add API keys to avoid web scraping
- Process in smaller batches

### "No website found"
- Church may not have a website
- Try adding more location details to CSV
- Manual research may be needed

### Low success rate
- Add Google API key for better search
- Add Hunter.io key for email discovery
- Ensure church names are accurate in CSV

## Best Practices

1. **Start Small**: Test with 5-10 churches first
2. **Use API Keys**: Much more reliable than scraping
3. **Be Respectful**: Don't set delay below 2 seconds
4. **Review Results**: Check low-confidence emails manually
5. **Save Progress**: The system auto-saves progress every row
6. **Backup Original**: Always keep your original CSV

## Output Example

```csv
Church Name,City,State,pastor_name_found,pastor_email_found,email_source,email_confidence,website_found,notes
First Baptist Church,Austin,TX,John Smith,jsmith@fbc-austin.org,website_scraping,high,https://fbc-austin.org,
Grace Community,Dallas,TX,Sarah Johnson,pastor@gracedallas.org,website_scraping,high,https://gracedallas.org,
Hope Church,Houston,TX,,,,,,"No website found"
```

## Support

For issues or questions:
1. Check the [workflow documentation](workflows/enrich_pastor_emails.md)
2. Review individual tool scripts in `tools/` directory
3. Check `.tmp/progress.txt` if process was interrupted

## Privacy & Ethics

- Only scrapes publicly available information
- Respects website robots.txt
- Adds delays to avoid overwhelming servers
- Finds business emails, not personal contact info
- Use responsibly and in compliance with applicable laws
