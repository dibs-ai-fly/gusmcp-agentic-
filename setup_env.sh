#!/bin/bash

echo "🔧 Setup Virtual Environment untuk Xgus MCP Orchestrator..."

# Cek apakah sudah ada venv
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment sudah ada. Menghapus yang lama..."
    rm -rf venv
fi

# Buat virtual environment baru
echo "📦 Membuat virtual environment baru..."
python3 -m venv venv

# Aktivasi venv
echo "✨ Mengaktifkan virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrade pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Menginstall dependencies dari requirements.txt..."
pip install -r requirements.txt

# Verifikasi instalasi
echo ""
echo "✅ Instalasi selesai! Berikut daftar package yang terinstall:"
pip list

echo ""
echo "🎉 Setup selesai!"
echo "💡 Untuk mengaktifkan venv di session berikutnya, jalankan:"
echo "   source venv/bin/activate"

