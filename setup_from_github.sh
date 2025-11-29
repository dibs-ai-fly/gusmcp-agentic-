#!/bin/bash

echo "🚀 GUSMCP Enhanced - Setup from GitHub"
echo "======================================"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Get repository URL from user
if [ -z "$1" ]; then
    read -p "Enter GitHub repository URL: " repo_url
else
    repo_url="$1"
fi

if [ -z "$repo_url" ]; then
    echo -e "${RED}❌ Repository URL is required${NC}"
    echo "Usage: $0 [repository_url]"
    exit 1
fi

# Extract repository name
repo_name=$(basename -s .git "$repo_url")
target_dir="./gusmcp-${repo_name}"

echo -e "${YELLOW}📥 Cloning repository...${NC}"
git clone "$repo_url" "$target_dir"

cd "$target_dir"

echo -e "${YELLOW}🐍 Setting up Python environment...${NC}"
python3 -m venv venv
source venv/bin/activate

echo -e "${YELLOW}📦 Installing dependencies...${NC}"
pip install -r requirements.txt

echo -e "${YELLOW}🔧 Setting up environment configuration...${NC}"
if [ -f "setup_env.sh" ]; then
    ./setup_env.sh
else
    echo -e "${YELLOW}📝 Please create .env file from .env.example template${NC}"
    cp .env.example .env 2>/dev/null || echo "❌ .env.example not found"
fi

echo -e "${YELLOW}🗄️ Initializing database...${NC}"
python database/init_db.py

echo -e "${YELLOW}🧪 Running tests...${NC}"
python test_complete_system.py || echo "⚠️ Tests failed or not available"

echo -e "${GREEN}✅ Setup completed!${NC}"
echo ""
echo -e "${GREEN}🚀 To start the application:${NC}"
echo "cd $target_dir"
echo "source venv/bin/activate"
echo "# Edit .env file if needed: nano .env"
echo "streamlit run app.py"
echo ""
echo -e "${YELLOW}📝 Default credentials:${NC}"
echo "Username: admin"
echo "Password: admin123"
