#!/bin/bash
# Launch the Pastor Email Enrichment Dashboard

echo "🚀 Launching Pastor Email Enrichment Dashboard..."
echo ""

# Navigate to script directory
cd "$(dirname "$0")"

# Launch Streamlit
streamlit run dashboard.py
