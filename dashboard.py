#!/usr/bin/env python3
"""
Pastor Email Enrichment Dashboard
A Streamlit web interface for enriching church CSV files with pastor email addresses.
"""

import streamlit as st
import pandas as pd
import sys
import os
import time
from pathlib import Path
from datetime import datetime

# Add tools directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'tools'))

from find_church_info import ChurchInfoFinder
from find_pastor_email import PastorEmailFinder

# Page configuration
st.set_page_config(
    page_title="Pastor Email Enrichment",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stat-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .stat-label {
        font-size: 0.9rem;
        color: #666;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def parse_csv(uploaded_file):
    """Parse uploaded CSV file."""
    try:
        df = pd.read_csv(uploaded_file)
        return df, None
    except Exception as e:
        return None, str(e)


def process_churches(df, delay=2):
    """Process churches and enrich with pastor emails."""

    # Initialize finders
    church_finder = ChurchInfoFinder()
    email_finder = PastorEmailFinder()

    # Identify columns
    column_mapping = {}
    for col in df.columns:
        col_lower = col.lower()
        if 'church' in col_lower and 'name' in col_lower:
            column_mapping['church_name'] = col
        elif 'city' in col_lower:
            column_mapping['city'] = col
        elif 'state' in col_lower:
            column_mapping['state'] = col
        elif 'website' in col_lower or 'url' in col_lower:
            column_mapping['website'] = col

    # Create progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    stats_container = st.empty()

    enriched_data = []
    stats = {
        'total': len(df),
        'processed': 0,
        'emails_found': 0,
        'high_confidence': 0,
        'medium_confidence': 0,
        'low_confidence': 0,
        'websites_found': 0
    }

    for idx, row in df.iterrows():
        # Update progress
        progress = (idx + 1) / len(df)
        progress_bar.progress(progress)

        # Get church info
        church_name = row.get(column_mapping.get('church_name', df.columns[0]))
        city = row.get(column_mapping.get('city', ''))
        state = row.get(column_mapping.get('state', ''))
        existing_website = row.get(column_mapping.get('website', ''))

        status_text.text(f"Processing {idx + 1}/{len(df)}: {church_name}")

        # Initialize result
        result = {
            'pastor_name': None,
            'email': None,
            'email_source': None,
            'confidence': None,
            'website': existing_website if pd.notna(existing_website) else None,
            'notes': None
        }

        if pd.isna(church_name):
            result['notes'] = 'No church name provided'
            enriched_data.append(result)
            continue

        # Build location
        location = None
        if pd.notna(city) and pd.notna(state):
            location = f"{city}, {state}"
        elif pd.notna(city):
            location = city
        elif pd.notna(state):
            location = state

        try:
            # Search for church
            church_info = church_finder.search_church(church_name, location)
            website = church_info.get('website') or result['website']
            result['website'] = website
            result['pastor_name'] = church_info.get('pastor_name')

            if website:
                stats['websites_found'] += 1

                # Find email
                email_info = email_finder.find_email(
                    website,
                    pastor_name=result['pastor_name'],
                    church_name=church_name
                )

                result['email'] = email_info.get('email')
                result['email_source'] = email_info.get('source')
                result['confidence'] = email_info.get('confidence')

                if result['email']:
                    stats['emails_found'] += 1
                    if result['confidence'] == 'high':
                        stats['high_confidence'] += 1
                    elif result['confidence'] == 'medium':
                        stats['medium_confidence'] += 1
                    elif result['confidence'] == 'low':
                        stats['low_confidence'] += 1
                else:
                    result['notes'] = 'Website found but no email discovered'
            else:
                result['notes'] = 'Could not find church website'

        except Exception as e:
            result['notes'] = f'Error: {str(e)}'

        enriched_data.append(result)
        stats['processed'] = idx + 1

        # Update stats display
        display_stats(stats_container, stats)

        # Delay between requests
        if idx < len(df) - 1:
            time.sleep(delay)

    progress_bar.progress(1.0)
    status_text.text(f"✓ Complete! Processed all {len(df)} churches")

    return enriched_data, stats


def display_stats(container, stats):
    """Display statistics in a nice format."""
    with container.container():
        cols = st.columns(4)

        with cols[0]:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{stats['processed']}/{stats['total']}</div>
                <div class="stat-label">Churches Processed</div>
            </div>
            """, unsafe_allow_html=True)

        with cols[1]:
            success_rate = (stats['emails_found'] / stats['processed'] * 100) if stats['processed'] > 0 else 0
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{stats['emails_found']}</div>
                <div class="stat-label">Emails Found ({success_rate:.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)

        with cols[2]:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{stats['high_confidence']}</div>
                <div class="stat-label">High Confidence</div>
            </div>
            """, unsafe_allow_html=True)

        with cols[3]:
            st.markdown(f"""
            <div class="stat-box">
                <div class="stat-number">{stats['websites_found']}</div>
                <div class="stat-label">Websites Found</div>
            </div>
            """, unsafe_allow_html=True)


def generate_enriched_csv(original_df, enriched_data):
    """Generate enriched CSV with results."""
    output_df = original_df.copy()

    # Add new columns
    output_df['pastor_name_found'] = [d.get('pastor_name') for d in enriched_data]
    output_df['pastor_email_found'] = [d.get('email') for d in enriched_data]
    output_df['email_source'] = [d.get('email_source') for d in enriched_data]
    output_df['email_confidence'] = [d.get('confidence') for d in enriched_data]
    output_df['website_found'] = [d.get('website') for d in enriched_data]
    output_df['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    output_df['notes'] = [d.get('notes') for d in enriched_data]

    return output_df


def main():
    """Main dashboard application."""

    # Header
    st.markdown('<h1 class="main-header">📧 Pastor Email Enrichment Dashboard</h1>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")

        delay = st.slider(
            "Request Delay (seconds)",
            min_value=1,
            max_value=5,
            value=2,
            help="Delay between requests to be respectful to websites"
        )

        st.markdown("---")

        st.header("📖 About")
        st.markdown("""
        This tool enriches church CSV files with pastor email addresses by:
        1. Searching for church websites
        2. Scraping for pastor information
        3. Finding email addresses

        **Tip:** Add Google API key to `.env` for better results!
        """)

        # Check for API keys
        if os.getenv('GOOGLE_API_KEY'):
            st.success("✓ Google API configured")
        else:
            st.info("ℹ️ No Google API key (using fallback)")

        if os.getenv('HUNTER_API_KEY'):
            st.success("✓ Hunter.io API configured")
        else:
            st.info("ℹ️ No Hunter.io API key")

    # Main content
    tab1, tab2 = st.tabs(["📤 Upload & Process", "📊 Results"])

    with tab1:
        st.markdown("""
        <div class="info-box">
        <strong>Instructions:</strong>
        <ol>
            <li>Upload your CSV file with church data</li>
            <li>Click "Start Processing" to begin enrichment</li>
            <li>Wait for processing to complete (this may take several minutes)</li>
            <li>Download the enriched CSV from the Results tab</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)

        # File upload
        uploaded_file = st.file_uploader(
            "Upload Church CSV File",
            type=['csv'],
            help="Upload a CSV file containing church data"
        )

        if uploaded_file is not None:
            # Parse CSV
            df, error = parse_csv(uploaded_file)

            if error:
                st.error(f"Error parsing CSV: {error}")
            else:
                # Display preview
                st.success(f"✓ Loaded {len(df)} churches")

                with st.expander("Preview Data", expanded=False):
                    st.dataframe(df.head(10), use_container_width=True)

                # Process button
                if st.button("🚀 Start Processing", type="primary", use_container_width=True):
                    st.markdown("---")

                    # Store original df in session state
                    st.session_state['original_df'] = df

                    # Process churches
                    with st.spinner("Processing churches..."):
                        enriched_data, stats = process_churches(df, delay)

                    # Generate output
                    output_df = generate_enriched_csv(df, enriched_data)

                    # Store results in session state
                    st.session_state['output_df'] = output_df
                    st.session_state['stats'] = stats
                    st.session_state['processed'] = True

                    # Success message
                    st.markdown("""
                    <div class="success-box">
                        <strong>✓ Processing Complete!</strong><br>
                        Go to the Results tab to download your enriched CSV.
                    </div>
                    """, unsafe_allow_html=True)

    with tab2:
        if 'processed' in st.session_state and st.session_state['processed']:
            output_df = st.session_state['output_df']
            stats = st.session_state['stats']

            # Display final statistics
            st.header("📊 Final Statistics")
            display_stats(st.container(), stats)

            # Download button
            st.markdown("---")
            st.header("📥 Download Results")

            csv = output_df.to_csv(index=False).encode('utf-8')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            st.download_button(
                label="⬇️ Download Enriched CSV",
                data=csv,
                file_name=f"churches_enriched_{timestamp}.csv",
                mime="text/csv",
                type="primary",
                use_container_width=True
            )

            # Preview results
            st.markdown("---")
            st.header("👀 Preview Results")

            # Filter options
            col1, col2 = st.columns(2)
            with col1:
                filter_option = st.selectbox(
                    "Filter by:",
                    ["All", "Emails Found", "No Emails", "High Confidence", "Medium Confidence", "Low Confidence"]
                )

            # Apply filter
            if filter_option == "Emails Found":
                preview_df = output_df[output_df['pastor_email_found'].notna()]
            elif filter_option == "No Emails":
                preview_df = output_df[output_df['pastor_email_found'].isna()]
            elif filter_option == "High Confidence":
                preview_df = output_df[output_df['email_confidence'] == 'high']
            elif filter_option == "Medium Confidence":
                preview_df = output_df[output_df['email_confidence'] == 'medium']
            elif filter_option == "Low Confidence":
                preview_df = output_df[output_df['email_confidence'] == 'low']
            else:
                preview_df = output_df

            st.dataframe(preview_df, use_container_width=True, height=400)

            # Breakdown
            st.markdown("---")
            st.header("📈 Detailed Breakdown")

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Email Sources")
                source_counts = output_df['email_source'].value_counts()
                if not source_counts.empty:
                    st.bar_chart(source_counts)
                else:
                    st.info("No emails found")

            with col2:
                st.subheader("Confidence Levels")
                confidence_counts = output_df['email_confidence'].value_counts()
                if not confidence_counts.empty:
                    st.bar_chart(confidence_counts)
                else:
                    st.info("No confidence data")

        else:
            st.info("👆 Upload and process a CSV file in the Upload & Process tab to see results here.")


if __name__ == "__main__":
    main()
