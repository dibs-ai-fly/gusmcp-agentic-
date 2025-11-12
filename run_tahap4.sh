#!/bin/bash

echo "============================================================"
echo "🚀 XGUS MCP ORCHESTRATOR - TAHAP 4 SETUP"
echo "============================================================"

# Aktivasi virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Install additional dependencies
echo ""
echo "📥 Installing additional dependencies..."
pip install psutil==5.9.6

# Create .streamlit directory
echo ""
echo "📁 Creating Streamlit config..."
mkdir -p .streamlit

# Run complete system test
echo ""
echo "🧪 Running complete system test..."
python test_complete_system.py

echo ""
echo "============================================================"
echo "✅ TAHAP 4 SELESAI!"
echo "============================================================"
echo ""
echo "📋 Yang sudah dibuat:"
echo "   ✓ Main Streamlit App (app.py)"
echo "   ✓ Login Page"
echo "   ✓ Dashboard Page"
echo "   ✓ Project Manager Page"
echo "   ✓ Project Creator Page"
echo "   ✓ Project Runner Page"
echo "   ✓ Logs Viewer Page"
echo "   ✓ UI Components"
echo "   ✓ Streamlit Configuration"
echo ""
echo "🎯 Sistem LENGKAP dan siap digunakan!"
echo ""
echo "▶️  Untuk menjalankan:"
echo "   bash run_streamlit.sh"
echo ""
echo "🌐 Akses di: http://localhost:8501"
echo "🔐 Default login: admin / admin123"

