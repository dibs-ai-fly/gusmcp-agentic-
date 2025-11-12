#!/bin/bash

echo "🔧 Rebuilding Database dengan Fix..."

# Aktivasi venv
source venv/bin/activate

# Hapus database lama
if [ -f "xgus_mcp.db" ]; then
    echo "🗑️  Removing old database..."
    rm xgus_mcp.db
fi

# Rebuild
echo "🔄 Rebuilding database..."
python database/init_db.py

echo ""
echo "🧪 Running tests..."
python test_database.py

echo ""
echo "✅ Database rebuilt successfully!"

