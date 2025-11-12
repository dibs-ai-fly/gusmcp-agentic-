#!/bin/bash

echo "============================================================"
echo "🚀 XGUS MCP ORCHESTRATOR - STARTING STREAMLIT UI"
echo "============================================================"

# Aktivasi virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if database exists
if [ ! -f "xgus_mcp.db" ]; then
    echo "🗄️  Database not found. Initializing..."
    python database/init_db.py
fi

# Start Streamlit
echo ""
echo "🌐 Starting Streamlit on http://localhost:8501"
echo "============================================================"
echo ""

streamlit run app.py

