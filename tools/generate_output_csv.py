#!/usr/bin/env python3
"""
Generate output CSV with enriched pastor email data.
"""

import pandas as pd
from datetime import datetime
from pathlib import Path


def generate_output_csv(original_df, enriched_data, output_file=None):
    """
    Generate output CSV with enriched data.

    Args:
        original_df: Original pandas DataFrame
        enriched_data: List of dicts with enriched data for each row
        output_file: Optional output file path

    Returns:
        Path to output file
    """
    # Create a copy of the original dataframe
    output_df = original_df.copy()

    # Add new columns for enriched data
    output_df['pastor_name_found'] = None
    output_df['pastor_email_found'] = None
    output_df['email_source'] = None
    output_df['email_confidence'] = None
    output_df['website_found'] = None
    output_df['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    output_df['notes'] = None

    # Populate enriched data
    for idx, data in enumerate(enriched_data):
        if idx < len(output_df):
            output_df.at[idx, 'pastor_name_found'] = data.get('pastor_name')
            output_df.at[idx, 'pastor_email_found'] = data.get('email')
            output_df.at[idx, 'email_source'] = data.get('email_source')
            output_df.at[idx, 'email_confidence'] = data.get('confidence')
            output_df.at[idx, 'website_found'] = data.get('website')
            output_df.at[idx, 'notes'] = data.get('notes')

    # Generate output filename if not provided
    if not output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f".tmp/churches_enriched_{timestamp}.csv"

    # Ensure .tmp directory exists
    Path(".tmp").mkdir(exist_ok=True)

    # Save to CSV
    output_df.to_csv(output_file, index=False)

    print(f"\n✓ Output saved to: {output_file}")

    # Generate summary statistics
    total_rows = len(output_df)
    emails_found = output_df['pastor_email_found'].notna().sum()
    high_confidence = (output_df['email_confidence'] == 'high').sum()
    medium_confidence = (output_df['email_confidence'] == 'medium').sum()
    low_confidence = (output_df['email_confidence'] == 'low').sum()
    pastors_found = output_df['pastor_name_found'].notna().sum()

    print("\n--- Summary Statistics ---")
    print(f"Total churches processed: {total_rows}")
    print(f"Pastor names found: {pastors_found} ({pastors_found/total_rows*100:.1f}%)")
    print(f"Emails found: {emails_found} ({emails_found/total_rows*100:.1f}%)")
    print(f"  High confidence: {high_confidence}")
    print(f"  Medium confidence: {medium_confidence}")
    print(f"  Low confidence: {low_confidence}")

    return output_file


def main():
    import sys

    if len(sys.argv) < 2:
        print("Usage: python generate_output_csv.py <input_csv>")
        print("(This is a library script, mainly used by the main orchestrator)")
        sys.exit(1)

    # Test with sample data
    input_file = sys.argv[1]
    df = pd.read_csv(input_file)

    # Create sample enriched data
    enriched = []
    for idx in range(len(df)):
        enriched.append({
            'pastor_name': 'Test Pastor',
            'email': 'test@example.com',
            'email_source': 'test',
            'confidence': 'high',
            'website': 'https://example.com',
            'notes': 'Test entry'
        })

    output_file = generate_output_csv(df, enriched)
    print(f"\nTest output created: {output_file}")


if __name__ == "__main__":
    main()
