#!/bin/bash

echo "🚀 GUSMCP Enhanced - Backup to GitHub"
echo "======================================"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if we're in the right directory
if [ ! -f "app.py" ] || [ ! -d "agents" ]; then
    echo -e "${RED}❌ Error: Please run this script from the gusmcp project directory${NC}"
    exit 1
fi

# Remove any .env files from staging
git reset HEAD .env 2>/dev/null || true

# Add all files except .env
echo -e "${YELLOW}📦 Adding files to git (excluding .env)...${NC}"
git add .

# Remove .env if it was accidentally added
git reset -- .env 2>/dev/null || true

# Double check .env is not tracked
if git ls-files | grep -q '.env'; then
    echo -e "${RED}❌ ERROR: .env file is still being tracked!${NC}"
    echo -e "${YELLOW}💡 Run: git rm --cached .env${NC}"
    exit 1
fi

# Check if there are changes
if git diff --cached --quiet; then
    echo -e "${YELLOW}📝 No changes to commit${NC}"
else
    # Commit changes
    echo -e "${YELLOW}💾 Committing changes...${NC}"
    git commit -m "Backup: $(date '+%Y-%m-%d %H:%M:%S')
    
- Enhanced agent monitoring system
- Port detection and management  
- Real-time project tracking
- Improved UI/UX with Streamlit
- Multi-agent orchestration
- Database integration
- Environment configuration template"

    # Push to GitHub
    echo -e "${YELLOW}🚀 Pushing to GitHub...${NC}"
    git branch -M main
    git push -u origin main
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Successfully backed up to GitHub!${NC}"
        echo -e "${GREEN}🌐 Repository: https://github.com/$(git remote get-url origin | cut -d':' -f2 | sed 's/.git$//')${NC}"
        echo -e "${YELLOW}📝 Remember: .env file is NOT included in backup (security)${NC}"
    else
        echo -e "${RED}❌ Failed to push to GitHub${NC}"
        echo -e "${YELLOW}💡 Tip: Check your GitHub credentials and repository URL${NC}"
    fi
fi
