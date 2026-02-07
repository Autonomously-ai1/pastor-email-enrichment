#!/usr/bin/env python3
"""
Parse church CSV file and prepare data for processing.
"""

import pandas as pd
import sys
from pathlib import Path


def parse_church_csv(input_file):
    """
    Parse CSV file containing church data.

    Args:
        input_file: Path to input CSV file

    Returns:
        pandas.DataFrame with church data
    """
    try:
        # Read CSV file
        df = pd.read_csv(input_file)

        print(f"✓ Loaded {len(df)} churches from {input_file}")
        print(f"✓ Columns found: {', '.join(df.columns.tolist())}")

        # Try to identify key columns (case-insensitive)
        column_mapping = {}
        for col in df.columns:
            col_lower = col.lower()
            if 'church' in col_lower and 'name' in col_lower:
                column_mapping['church_name'] = col
            elif 'pastor' in col_lower and 'name' in col_lower:
                column_mapping['pastor_name'] = col
            elif 'email' in col_lower:
                column_mapping['email'] = col
            elif 'address' in col_lower or 'street' in col_lower:
                column_mapping['address'] = col
            elif 'city' in col_lower:
                column_mapping['city'] = col
            elif 'state' in col_lower:
                column_mapping['state'] = col
            elif 'zip' in col_lower or 'postal' in col_lower:
                column_mapping['zip'] = col
            elif 'phone' in col_lower:
                column_mapping['phone'] = col
            elif 'website' in col_lower or 'url' in col_lower:
                column_mapping['website'] = col

        print(f"\n✓ Identified columns:")
        for key, value in column_mapping.items():
            print(f"  - {key}: '{value}'")

        # Check for required fields
        if 'church_name' not in column_mapping:
            print("\n⚠ Warning: Could not identify 'church_name' column")
            print("  Please ensure CSV has a column with church names")
            # Try to use first column as church name
            column_mapping['church_name'] = df.columns[0]
            print(f"  Using '{df.columns[0]}' as church name")

        # Add row index for tracking
        df['row_id'] = range(1, len(df) + 1)

        # Check for missing data
        church_col = column_mapping.get('church_name')
        missing_names = df[church_col].isna().sum()
        if missing_names > 0:
            print(f"\n⚠ Warning: {missing_names} rows have missing church names")

        # Store mapping as metadata
        df.attrs['column_mapping'] = column_mapping

        return df

    except FileNotFoundError:
        print(f"✗ Error: File not found: {input_file}")
        sys.exit(1)
    except pd.errors.EmptyDataError:
        print(f"✗ Error: CSV file is empty")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error parsing CSV: {str(e)}")
        sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print("Usage: python parse_church_csv.py <input_csv_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    df = parse_church_csv(input_file)

    # Display sample data
    print(f"\n--- Sample Data (first 3 rows) ---")
    print(df.head(3).to_string())

    print(f"\n✓ Successfully parsed {len(df)} churches")


if __name__ == "__main__":
    main()
