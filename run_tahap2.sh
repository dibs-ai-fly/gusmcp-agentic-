#!/bin/bash

echo "=" 
echo "🚀 XGUS MCP ORCHESTRATOR - TAHAP 2 SETUP"
echo "="

# Aktivasi virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Initialize database
echo ""
echo "🗄️  Initializing database..."
python database/init_db.py

# Run tests
echo ""
echo "🧪 Running database tests..."
python test_database.py

echo ""
echo "=" 
echo "✅ TAHAP 2 SELESAI!"
echo "="
echo ""
echo "📋 Yang sudah dibuat:"
echo "   ✓ Database models (User, Project, AgentContext, dll)"
echo "   ✓ Database connection & session management"
echo "   ✓ MCP Context Manager"
echo "   ✓ MCP Protocol definitions"
echo "   ✓ Database utility functions"
echo "   ✓ Initialization scripts"
echo ""
echo "🎯 Selanjutnya: TAHAP 3 - Agent Implementation"

