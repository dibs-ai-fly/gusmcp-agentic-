#!/bin/bash

echo "🚀 GUSMCP Enhanced - Environment Setup"
echo "======================================"

if [ -f ".env" ]; then
    echo "✅ .env file already exists"
else
    if [ -f ".env.example" ]; then
        echo "📝 Creating .env from template..."
        cp .env.example .env
        echo "✅ .env file created"
        echo "📋 Please edit .env file with your actual configuration:"
        echo "   nano .env  # or your favorite editor"
    else
        echo "❌ .env.example not found"
        exit 1
    fi
fi

# Set secure permissions
chmod 600 .env
echo "🔒 Set secure permissions on .env file"

echo ""
echo "🎯 Next steps:"
echo "   1. Edit .env file with your API keys (optional)"
echo "   2. Run: python database/init_db.py"
echo "   3. Run: streamlit run app.py"
