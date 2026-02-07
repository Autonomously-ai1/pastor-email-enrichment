# Workflow: Enrich Pastor Email Addresses

## Objective
Take a CSV file containing church data with missing or incorrect pastor email addresses and enrich it with verified personal pastor email addresses.

## Input Requirements
- CSV file with church data containing at minimum:
  - Church name (required)
  - Church address/location (helpful)
  - Current email field (may be blank, admin email, or incorrect)
  - Any other identifying information

## Process Steps

### 1. Parse Input CSV
**Tool:** `tools/parse_church_csv.py`
- Read the CSV file
- Validate required fields (church name)
- Create a data structure for processing
- Log any rows with missing critical data

### 2. Search for Church Information
**Tool:** `tools/find_church_info.py`
- For each church:
  - Search Google for: "[Church Name] [Location] pastor"
  - Extract church website URL
  - Find social media profiles (Facebook, LinkedIn)
  - Identify pastor's name from search results

### 3. Scrape Church Website
**Tool:** `tools/scrape_church_website.py`
- Visit church website
- Look for:
  - Staff/Leadership page
  - About page
  - Contact page
- Extract pastor name and email if present
- Common patterns: "Pastor [Name]", "Lead Pastor", "Senior Pastor"

### 4. Find Pastor Email
**Tool:** `tools/find_pastor_email.py`
- Multiple strategies:
  1. **Direct scraping**: Email found on church website
  2. **Pattern matching**: Try common formats (pastor@church.org, firstname.lastname@church.org)
  3. **Hunter.io API**: Search for email patterns for the domain
  4. **LinkedIn search**: Find pastor's LinkedIn profile for contact info
  5. **Social media**: Check Facebook for contact methods

### 5. Validate Email Addresses
**Tool:** `tools/validate_email.py`
- Check email format is valid
- Verify domain exists (DNS MX record check)
- Optional: Use email verification API (ZeroBounce, NeverBounce)
- Flag confidence level (high/medium/low)

### 6. Generate Output CSV
**Tool:** `tools/generate_output_csv.py`
- Create new CSV with original data plus:
  - `pastor_name` - Discovered pastor name
  - `pastor_email` - Found email address
  - `email_source` - Where we found it (website/hunter/linkedin/etc)
  - `confidence` - Confidence level (high/medium/low)
  - `last_updated` - Timestamp
  - `notes` - Any relevant notes or issues

## Output
- New CSV file: `{original_filename}_enriched_{timestamp}.csv`
- Saved to `.tmp/` directory
- Summary report showing:
  - Total churches processed
  - Emails found (with confidence breakdown)
  - Emails not found
  - Errors encountered

## Error Handling

### Common Issues
1. **Church website not found**
   - Try alternative searches
   - Check if church has merged/closed
   - Log as "no website found"

2. **Pastor name found but no email**
   - Save pastor name anyway
   - Try email pattern guessing
   - Flag for manual review

3. **Rate limiting**
   - Implement delays between requests (2-3 seconds)
   - For APIs: respect rate limits
   - Option to pause and resume

4. **Multiple pastors**
   - Prioritize: Senior Pastor > Lead Pastor > Pastor
   - Can optionally return all found pastors

## API Keys Required
Add to `.env`:
```
GOOGLE_API_KEY=your_key          # For Google Custom Search API
HUNTER_API_KEY=your_key          # For Hunter.io email finding
ZEROBOUNCE_API_KEY=your_key      # Optional: email validation
```

## Usage
```bash
python tools/main_enrich_emails.py --input churches.csv --output enriched_churches.csv
```

## Optimization Notes
- Process in batches to manage rate limits
- Cache website content to avoid re-scraping
- Save progress periodically (every 10 churches) in case of interruption
- Parallel processing option for faster results

## Success Criteria
- At least 70% of churches have pastor information discovered
- At least 50% have validated email addresses
- All original data preserved in output
- Clear confidence indicators for manual review
