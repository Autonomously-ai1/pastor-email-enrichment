#!/usr/bin/env python3
"""
Find church information using web search.
Uses Google Custom Search API or fallback to web scraping.
"""

import os
import re
import time
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()


class ChurchInfoFinder:
    def __init__(self):
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.google_cx = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })

    def search_church(self, church_name, location=None):
        """
        Search for church information.

        Args:
            church_name: Name of the church
            location: Optional location (city, state)

        Returns:
            dict with church info: {
                'website': str,
                'pastor_name': str,
                'search_results': list,
                'social_media': dict
            }
        """
        # Build search query
        query = church_name
        if location:
            query += f" {location}"
        query += " pastor"

        print(f"\n🔍 Searching for: {query}")

        results = {
            'website': None,
            'pastor_name': None,
            'search_results': [],
            'social_media': {}
        }

        # Try Google Custom Search API first
        if self.google_api_key and self.google_cx:
            results = self._search_with_google_api(query)
        else:
            # Fallback to scraping Google search results
            print("ℹ No Google API key found, using fallback search method")
            results = self._search_with_scraping(query)

        return results

    def _search_with_google_api(self, query):
        """Search using Google Custom Search API."""
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': self.google_cx,
                'q': query,
                'num': 10
            }

            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            results = {
                'website': None,
                'pastor_name': None,
                'search_results': [],
                'social_media': {}
            }

            if 'items' in data:
                for item in data['items']:
                    result_item = {
                        'title': item.get('title', ''),
                        'url': item.get('link', ''),
                        'snippet': item.get('snippet', '')
                    }
                    results['search_results'].append(result_item)

                    # Extract website (first non-social media result)
                    url = item.get('link', '')
                    if not results['website'] and self._is_likely_church_website(url):
                        results['website'] = url
                        print(f"✓ Found website: {url}")

                    # Extract pastor name from snippets
                    if not results['pastor_name']:
                        pastor_name = self._extract_pastor_name(item.get('snippet', ''))
                        if pastor_name:
                            results['pastor_name'] = pastor_name
                            print(f"✓ Found pastor: {pastor_name}")

                    # Collect social media
                    if 'facebook.com' in url:
                        results['social_media']['facebook'] = url
                    elif 'linkedin.com' in url:
                        results['social_media']['linkedin'] = url

            return results

        except Exception as e:
            print(f"✗ Google API search failed: {str(e)}")
            return self._search_with_scraping(query)

    def _search_with_scraping(self, query):
        """Fallback: Scrape Google search results."""
        try:
            # Simple Google search scraping
            url = f"https://www.google.com/search?q={quote_plus(query)}"

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            results = {
                'website': None,
                'pastor_name': None,
                'search_results': [],
                'social_media': {}
            }

            # Find search results
            for g in soup.find_all('div', class_='g')[:10]:
                title_elem = g.find('h3')
                link_elem = g.find('a')
                snippet_elem = g.find('div', class_='VwiC3b')

                if title_elem and link_elem:
                    title = title_elem.get_text()
                    url = link_elem.get('href', '')
                    snippet = snippet_elem.get_text() if snippet_elem else ''

                    results['search_results'].append({
                        'title': title,
                        'url': url,
                        'snippet': snippet
                    })

                    # Extract website
                    if not results['website'] and self._is_likely_church_website(url):
                        results['website'] = url
                        print(f"✓ Found website: {url}")

                    # Extract pastor name
                    if not results['pastor_name']:
                        pastor_name = self._extract_pastor_name(snippet)
                        if pastor_name:
                            results['pastor_name'] = pastor_name
                            print(f"✓ Found pastor: {pastor_name}")

            time.sleep(2)  # Be respectful with scraping
            return results

        except Exception as e:
            print(f"✗ Web scraping failed: {str(e)}")
            return {
                'website': None,
                'pastor_name': None,
                'search_results': [],
                'social_media': {}
            }

    def _is_likely_church_website(self, url):
        """Check if URL is likely the official church website."""
        if not url:
            return False

        # Skip social media, directories, etc.
        skip_domains = [
            'facebook.com', 'linkedin.com', 'twitter.com', 'instagram.com',
            'youtube.com', 'yelp.com', 'yellowpages.com', 'google.com',
            'wikipedia.org', 'churchfinder.com'
        ]

        for domain in skip_domains:
            if domain in url.lower():
                return False

        return True

    def _extract_pastor_name(self, text):
        """Extract pastor name from text."""
        if not text:
            return None

        # Common patterns for pastor names
        patterns = [
            r'Pastor\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            r'Rev\.?\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            r'Reverend\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            r'Senior Pastor[:\s]+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            r'Lead Pastor[:\s]+([A-Z][a-z]+\s+[A-Z][a-z]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)

        return None


def main():
    import sys

    if len(sys.argv) < 2:
        print("Usage: python find_church_info.py '<church_name>' [location]")
        sys.exit(1)

    church_name = sys.argv[1]
    location = sys.argv[2] if len(sys.argv) > 2 else None

    finder = ChurchInfoFinder()
    results = finder.search_church(church_name, location)

    print("\n--- Results ---")
    print(f"Website: {results['website']}")
    print(f"Pastor: {results['pastor_name']}")
    print(f"Social Media: {results['social_media']}")
    print(f"Search Results: {len(results['search_results'])} found")


if __name__ == "__main__":
    main()
