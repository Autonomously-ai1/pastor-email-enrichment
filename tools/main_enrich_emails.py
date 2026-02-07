#!/usr/bin/env python3
"""
Main orchestration script to enrich pastor email addresses.

This script coordinates all the tools to:
1. Parse input CSV
2. Search for church information
3. Find pastor emails
4. Generate output CSV with results
"""

import argparse
import sys
import time
from pathlib import Path
from datetime import datetime

# Import our custom tools
from parse_church_csv import parse_church_csv
from find_church_info import ChurchInfoFinder
from find_pastor_email import PastorEmailFinder
from generate_output_csv import generate_output_csv


class PastorEmailEnricher:
    def __init__(self, delay=2):
        """
        Initialize the enricher.

        Args:
            delay: Delay between requests in seconds (to be respectful)
        """
        self.church_finder = ChurchInfoFinder()
        self.email_finder = PastorEmailFinder()
        self.delay = delay
        self.progress_file = ".tmp/progress.txt"

    def enrich_churches(self, input_file, output_file=None, resume=False):
        """
        Enrich church data with pastor emails.

        Args:
            input_file: Path to input CSV file
            output_file: Optional path to output CSV file
            resume: Whether to resume from saved progress
        """
        print("=" * 60)
        print("PASTOR EMAIL ENRICHMENT SYSTEM")
        print("=" * 60)

        # Parse input CSV
        print("\n[1/4] Parsing input CSV...")
        df = parse_church_csv(input_file)
        column_mapping = df.attrs.get('column_mapping', {})

        # Determine which row to start from
        start_idx = 0
        if resume and Path(self.progress_file).exists():
            with open(self.progress_file, 'r') as f:
                start_idx = int(f.read().strip())
            print(f"\n✓ Resuming from row {start_idx}")

        # Process each church
        print(f"\n[2/4] Processing {len(df)} churches...")
        enriched_data = []

        for idx, row in df.iterrows():
            if idx < start_idx:
                # Skip already processed (when resuming)
                enriched_data.append({})
                continue

            print(f"\n--- Processing {idx + 1}/{len(df)} ---")

            # Extract church info from row
            church_name = self._get_value(row, column_mapping.get('church_name'))
            city = self._get_value(row, column_mapping.get('city'))
            state = self._get_value(row, column_mapping.get('state'))
            existing_website = self._get_value(row, column_mapping.get('website'))

            if not church_name:
                print("⚠ Skipping row with no church name")
                enriched_data.append({'notes': 'No church name provided'})
                continue

            print(f"Church: {church_name}")

            # Build location string
            location = None
            if city and state:
                location = f"{city}, {state}"
            elif city:
                location = city
            elif state:
                location = state

            result = {
                'pastor_name': None,
                'email': None,
                'email_source': None,
                'confidence': None,
                'website': existing_website,
                'notes': None
            }

            try:
                # Search for church information
                print("\n🔍 Step 1: Finding church information...")
                church_info = self.church_finder.search_church(church_name, location)

                # Use found website or existing one
                website = church_info.get('website') or existing_website
                result['website'] = website
                result['pastor_name'] = church_info.get('pastor_name')

                if website:
                    # Find pastor email
                    print("\n📧 Step 2: Finding pastor email...")
                    email_info = self.email_finder.find_email(
                        website,
                        pastor_name=result['pastor_name'],
                        church_name=church_name
                    )

                    result['email'] = email_info.get('email')
                    result['email_source'] = email_info.get('source')
                    result['confidence'] = email_info.get('confidence')

                    # Success message
                    if result['email']:
                        print(f"\n✓ SUCCESS: Found {result['email']} (confidence: {result['confidence']})")
                    else:
                        print(f"\n⚠ No email found")
                        result['notes'] = 'Website found but no email discovered'
                else:
                    print("\n⚠ No website found")
                    result['notes'] = 'Could not find church website'

            except Exception as e:
                print(f"\n✗ Error processing church: {str(e)}")
                result['notes'] = f'Error: {str(e)}'

            enriched_data.append(result)

            # Save progress
            with open(self.progress_file, 'w') as f:
                f.write(str(idx + 1))

            # Respectful delay between requests
            if idx < len(df) - 1:
                time.sleep(self.delay)

        # Generate output CSV
        print(f"\n[3/4] Generating output CSV...")
        output_path = generate_output_csv(df, enriched_data, output_file)

        print(f"\n[4/4] Complete!")
        print(f"✓ Results saved to: {output_path}")

        # Clean up progress file
        if Path(self.progress_file).exists():
            Path(self.progress_file).unlink()

        return output_path

    def _get_value(self, row, column_name):
        """Safely get value from row."""
        if not column_name or column_name not in row:
            return None
        value = row[column_name]
        if pd.isna(value):
            return None
        return str(value).strip()


def main():
    parser = argparse.ArgumentParser(
        description='Enrich church CSV with pastor email addresses'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Input CSV file with church data'
    )
    parser.add_argument(
        '--output',
        help='Output CSV file (default: auto-generated in .tmp/)'
    )
    parser.add_argument(
        '--delay',
        type=int,
        default=2,
        help='Delay between requests in seconds (default: 2)'
    )
    parser.add_argument(
        '--resume',
        action='store_true',
        help='Resume from last saved progress'
    )

    args = parser.parse_args()

    # Validate input file exists
    if not Path(args.input).exists():
        print(f"✗ Error: Input file not found: {args.input}")
        sys.exit(1)

    # Run enrichment
    enricher = PastorEmailEnricher(delay=args.delay)
    enricher.enrich_churches(
        input_file=args.input,
        output_file=args.output,
        resume=args.resume
    )


if __name__ == "__main__":
    # Need to import pandas here for the _get_value method
    import pandas as pd
    main()
