#!/bin/bash

echo "============================================================"
echo "🚀 XGUS MCP ORCHESTRATOR - TAHAP 3 SETUP"
echo "============================================================"

# Aktivasi virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Run agent tests
echo ""
echo "🧪 Running agent tests..."
python test_agents.py

echo ""
echo "============================================================"
echo "✅ TAHAP 3 SELESAI!"
echo "============================================================"
echo ""
echo "📋 Yang sudah dibuat:"
echo "   ✓ Base Agent Class"
echo "   ✓ Agent Dialog (User Gateway)"
echo "   ✓ Agent Coder (Code Generator)"
echo "   ✓ Agent Reviewer (Quality Controller)"
echo "   ✓ Agent Runner (Executor)"
echo "   ✓ Agent Admin (System Manager)"
echo "   ✓ Agent Orchestrator (Coordinator)"
echo ""
echo "🎯 Selanjutnya: TAHAP 4 - Streamlit UI Implementation"

