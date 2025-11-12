#!/bin/bash

echo "🔧 Rebuilding Database dengan Admin Baru"
echo "============================================================"

# Aktivasi venv
source venv/bin/activate

# Backup database lama (optional)
if [ -f "xgus_mcp.db" ]; then
    echo "💾 Backing up old database..."
    cp xgus_mcp.db xgus_mcp.db.backup
fi

# Hapus database lama
echo "🗑️  Removing old database..."
rm -f xgus_mcp.db

# Rebuild database
echo "🔄 Rebuilding database..."
python database/init_db.py

echo ""
echo "============================================================"
echo "✅ Database rebuilt!"
echo ""
echo "🔐 Default credentials:"
echo "   Username: admin"
echo "   Password: admin123"
echo ""
echo "⚠️  IMPORTANT: Change password immediately using:"
echo "   python reset_admin_password.py"
echo "============================================================"

