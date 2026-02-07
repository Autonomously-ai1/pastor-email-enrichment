#!/usr/bin/env python3
"""
Find pastor email addresses using multiple strategies.
"""

import os
import re
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from urllib.parse import urljoin, urlparse

load_dotenv()


class PastorEmailFinder:
    def __init__(self):
        self.hunter_api_key = os.getenv('HUNTER_API_KEY')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })

    def find_email(self, website_url, pastor_name=None, church_name=None):
        """
        Find pastor email using multiple strategies.

        Args:
            website_url: Church website URL
            pastor_name: Pastor's name (if known)
            church_name: Church name

        Returns:
            dict: {
                'email': str or None,
                'source': str (website/hunter/pattern/etc),
                'confidence': str (high/medium/low),
                'all_emails': list of all emails found
            }
        """
        result = {
            'email': None,
            'source': None,
            'confidence': 'low',
            'all_emails': []
        }

        if not website_url:
            print("⚠ No website URL provided")
            return result

        print(f"\n📧 Searching for email on {website_url}")

        # Strategy 1: Scrape website for emails
        scraped_emails = self._scrape_website_for_emails(website_url, pastor_name)
        if scraped_emails:
            result['all_emails'].extend(scraped_emails)
            result['email'] = scraped_emails[0]
            result['source'] = 'website_scraping'
            result['confidence'] = 'high'
            print(f"✓ Found email via scraping: {result['email']}")
            return result

        # Strategy 2: Try Hunter.io API
        if self.hunter_api_key:
            domain = self._extract_domain(website_url)
            hunter_emails = self._search_hunter(domain, pastor_name)
            if hunter_emails:
                result['all_emails'].extend(hunter_emails)
                result['email'] = hunter_emails[0]
                result['source'] = 'hunter_api'
                result['confidence'] = 'medium'
                print(f"✓ Found email via Hunter.io: {result['email']}")
                return result

        # Strategy 3: Pattern matching
        if pastor_name:
            domain = self._extract_domain(website_url)
            pattern_emails = self._generate_email_patterns(pastor_name, domain)
            result['all_emails'].extend(pattern_emails)
            result['email'] = pattern_emails[0] if pattern_emails else None
            result['source'] = 'pattern_guess'
            result['confidence'] = 'low'
            if result['email']:
                print(f"⚠ Generated pattern email: {result['email']} (unverified)")

        return result

    def _scrape_website_for_emails(self, website_url, pastor_name=None):
        """Scrape website for email addresses."""
        emails = []

        try:
            # Pages to check
            pages_to_check = [
                website_url,
                urljoin(website_url, '/staff'),
                urljoin(website_url, '/leadership'),
                urljoin(website_url, '/about'),
                urljoin(website_url, '/contact'),
                urljoin(website_url, '/pastor'),
                urljoin(website_url, '/team'),
            ]

            for page_url in pages_to_check[:4]:  # Limit to 4 pages
                try:
                    print(f"  Checking: {page_url}")
                    response = self.session.get(page_url, timeout=10)

                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, 'html.parser')

                        # Find all email addresses
                        page_emails = self._extract_emails_from_html(soup, pastor_name)
                        emails.extend(page_emails)

                        if emails:
                            break  # Found emails, no need to check more pages

                    time.sleep(1)  # Be respectful

                except requests.RequestException:
                    continue

            # Remove duplicates and filter
            emails = list(set(emails))
            emails = self._filter_emails(emails, pastor_name)

            return emails

        except Exception as e:
            print(f"  ✗ Scraping error: {str(e)}")
            return []

    def _extract_emails_from_html(self, soup, pastor_name=None):
        """Extract email addresses from HTML."""
        emails = []

        # Method 1: Find mailto links
        for mailto in soup.find_all('a', href=re.compile(r'^mailto:')):
            email = mailto.get('href').replace('mailto:', '').split('?')[0]
            emails.append(email)

        # Method 2: Regex search in text
        text_content = soup.get_text()
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        found_emails = re.findall(email_pattern, text_content)
        emails.extend(found_emails)

        # Method 3: Look for obfuscated emails (e.g., "email [at] domain [dot] com")
        obfuscated_pattern = r'([A-Za-z0-9._%+-]+)\s*\[at\]\s*([A-Za-z0-9.-]+)\s*\[dot\]\s*([A-Za-z]{2,})'
        obfuscated = re.findall(obfuscated_pattern, text_content, re.IGNORECASE)
        for match in obfuscated:
            email = f"{match[0]}@{match[1]}.{match[2]}"
            emails.append(email)

        return emails

    def _filter_emails(self, emails, pastor_name=None):
        """Filter and prioritize emails."""
        if not emails:
            return []

        # Remove common non-pastor emails
        skip_patterns = [
            'info@', 'office@', 'admin@', 'contact@', 'webmaster@',
            'noreply@', 'newsletter@', 'events@', 'support@'
        ]

        filtered = []
        for email in emails:
            email_lower = email.lower()
            if not any(pattern in email_lower for pattern in skip_patterns):
                filtered.append(email)

        # If we have pastor name, prioritize matching emails
        if pastor_name and filtered:
            name_parts = pastor_name.lower().split()
            prioritized = []

            for email in filtered:
                email_local = email.split('@')[0].lower()
                if any(part in email_local for part in name_parts):
                    prioritized.insert(0, email)  # Add to front
                elif 'pastor' in email_local:
                    prioritized.insert(0, email)
                else:
                    prioritized.append(email)

            return prioritized

        return filtered

    def _search_hunter(self, domain, pastor_name=None):
        """Search for email using Hunter.io API."""
        try:
            url = "https://api.hunter.io/v2/domain-search"
            params = {
                'domain': domain,
                'api_key': self.hunter_api_key
            }

            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            emails = []
            if 'data' in data and 'emails' in data['data']:
                for email_data in data['data']['emails']:
                    email = email_data.get('value')
                    if email:
                        # Prioritize if matches pastor name or position
                        position = email_data.get('position', '').lower()
                        if 'pastor' in position or 'minister' in position:
                            emails.insert(0, email)
                        else:
                            emails.append(email)

            return emails

        except Exception as e:
            print(f"  ✗ Hunter.io error: {str(e)}")
            return []

    def _generate_email_patterns(self, pastor_name, domain):
        """Generate common email patterns."""
        if not pastor_name or not domain:
            return []

        # Parse name
        name_parts = pastor_name.lower().split()
        if len(name_parts) < 2:
            return []

        first_name = name_parts[0]
        last_name = name_parts[-1]

        # Common patterns
        patterns = [
            f"pastor@{domain}",
            f"{first_name}@{domain}",
            f"{first_name}.{last_name}@{domain}",
            f"{first_name[0]}{last_name}@{domain}",
            f"{last_name}@{domain}",
        ]

        return patterns

    def _extract_domain(self, url):
        """Extract domain from URL."""
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path
        return domain.replace('www.', '')


def main():
    import sys

    if len(sys.argv) < 2:
        print("Usage: python find_pastor_email.py <website_url> [pastor_name]")
        sys.exit(1)

    website_url = sys.argv[1]
    pastor_name = sys.argv[2] if len(sys.argv) > 2 else None

    finder = PastorEmailFinder()
    result = finder.find_email(website_url, pastor_name)

    print("\n--- Results ---")
    print(f"Email: {result['email']}")
    print(f"Source: {result['source']}")
    print(f"Confidence: {result['confidence']}")
    print(f"All emails found: {result['all_emails']}")


if __name__ == "__main__":
    main()
