# 🤖 Xgus MCP Orchestrator

**Agentic Code Orchestration System** - Sistem otomatis untuk membuat, review, dan menjalankan proyek Python menggunakan arsitektur Multi-Agent dengan Model Context Protocol (MCP).

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.12-green)
![License](https://img.shields.io/badge/license-MIT-orange)

---

## 📋 Daftar Isi

- [Overview](#-overview)
- [Features](#-features)
- [Arsitektur](#-arsitektur)
- [Instalasi](#-instalasi)
- [Penggunaan](#-penggunaan)
- [Agent System](#-agent-system)
- [Known Issues](#-known-issues)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

Xgus MCP Orchestrator adalah sistem agentic yang mengotomatisasi seluruh lifecycle pengembangan proyek Python, dari ide hingga eksekusi. Sistem ini menggunakan 5 specialized agents yang berkomunikasi via Model Context Protocol (MCP) untuk:

1. **Membuat proyek** dari deskripsi natural language
2. **Generate kode** otomatis dengan template
3. **Review kode** untuk bugs dan security issues
4. **Execute proyek** dengan monitoring real-time
5. **Manage sistem** dan user access

---

## ✨ Features

### ✅ Sudah Berfungsi

- **User Authentication** - Login/register dengan password hashing
- **Project Management** - CRUD operations untuk proyek
- **Agent Dialog** - Natural language interface
- **Agent Coder** - Automatic code generation
  - Video Generator templates
  - Web Scraper templates
  - YouTube Tool templates
  - General purpose templates
- **Agent Reviewer** - Automated code review
  - Syntax checking
  - Import validation
  - Security scanning
  - Best practices suggestions
- **Agent Runner** - Project execution
  - Process monitoring
  - Output capture (stdout/stderr)
  - Error handling
- **Agent Admin** - System management
  - User management (no password change for security)
  - Project control
  - Access management
- **Background MCP Processor** - Automatic message handling between agents
- **Web UI (Streamlit)** - Interactive dashboard
  - Dashboard dengan stats
  - Project manager
  - Project creator dengan chat
  - Project runner dengan monitoring
  - Logs viewer dengan history
- **Database Persistence** - SQLite dengan SQLAlchemy
- **Logging System** - Comprehensive logging

### 🚧 Known Issues

1. **UI Responsiveness**
   - Multiple orchestrator initialization dapat terjadi
   - Button clicks kadang stuck
   - **Workaround**: Refresh browser jika UI tidak responsif

2. **Agent Chat**
   - Chat interface dapat trigger project creation loop
   - **Workaround**: Gunakan FORM untuk create project, CHAT hanya untuk Q&A

3. **Session Management**
   - SQLAlchemy detached instance errors di background processor
   - **Status**: Fixed dengan `expire_on_commit=False`

4. **Process Monitoring**
   - Long-running projects belum ada auto-stop mechanism
   - **Workaround**: Manual stop via UI

---
## 🏗️ Arsitektur

### System Architecture
┌─────────────────────────────────────────────────────┐
│                  Streamlit UI                        │
│  (Dashboard, Projects, Creator, Runner, Logs)       │
└──────────────────┬──────────────────────────────────┘
│
┌──────────────────▼──────────────────────────────────┐
│            Agent Orchestrator                        │
│         (Central Coordination Layer)                 │
└──────────────────┬──────────────────────────────────┘
│
┌──────────┴──────────┐
│   MCP Protocol      │
│  (Message Passing)  │
└──────────┬──────────┘
│
┌──────────────┼──────────────┐
│              │              │
┌───▼────┐  ┌─────▼─────┐  ┌────▼─────┐
│ Dialog │  │   Coder   │  │ Reviewer │
│ Agent  │  │   Agent   │  │  Agent   │
└────────┘  └───────────┘  └──────────┘
│              │              │
└──────────────┼──────────────┘
│
┌─────────▼─────────┐
│  Runner  │ Admin  │
│  Agent   │ Agent  │
└──────────┴────────┘
│
┌─────────▼─────────┐
│     Database      │
│  (SQLite/SQLAlch) │
└───────────────────┘
### Agent Workflow
User Request
│
▼
Agent Dialog (Parse Intent)
│
▼
Agent Coder (Generate Code)
│
▼
Agent Reviewer (Check Quality)
│
├─── ✅ Approved ──────► Agent Runner (Execute)
│
└─── ❌ Issues ────────► Agent Coder (Fix) ──┐
│
└──► Loop until approved
---

## 🚀 Instalasi

### Requirements

- Python 3.12+
- pip
- Virtual environment support
- 2GB RAM minimum
- Linux/MacOS (Windows dengan WSL)

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/yourusername/xgus-mcp-orchestrator.git
cd xgus-mcp-orchestrator

# 2. Setup virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize database
python database/init_db.py

# 5. Run Streamlit app
streamlit run app.py
Alternatif: Automated Setup
# Run final setup script
bash final_setup.sh

# Start application
bash run_streamlit.sh
Default Credentials
Username: admin
Password: admin123
⚠️ IMPORTANT: Change password immediately!
python reset_admin_password.py
📖 Penggunaan
1. Login
Buka browser: http://localhost:8501
Login dengan credentials default
Change password (recommended)
2. Create Project
Via Form (Recommended):
Navigate to "New Project"
Select Project Type:
Video Generator
Web Scraper
YouTube Tool
General
Fill description
Check "Auto-generate code"
Click "Create Project"
Wait 10-15 seconds for background processing
Via Chat (Information Only):
User: help
User: list projects
User: status
3. Monitor Project
Navigate to "Projects"
Project status will auto-update:
DRAFT → BUILDING → REVIEWING → READY
View details, logs, or code
4. Run Project
Navigate to "Run Project"
Select project from dropdown
Click "Run Project"
Monitor output in real-time
View logs in "Logs" page
5. Manage Projects
Stop: Stop running project
Restart: Restart project
View Logs: See execution history
View Code: See generated code
🤖 Agent System
Agent Dialog (User Gateway)
Responsibilities:
Parse natural language input
Suggest dependencies
Route requests to appropriate agents
Provide help and information
Capabilities:
Intent recognition
Project type detection
Dependency suggestion
Q&A interface
Agent Coder (Code Generator)
Responsibilities:
Generate Python code from description
Create project files
Add dependency comments
Fix code based on review feedback
Templates:
Video generators (MoviePy, OpenCV)
Web scrapers (BeautifulSoup, Selenium)
YouTube tools (pytube, yt-dlp)
General purpose scripts
Agent Reviewer (Quality Controller)
Responsibilities:
Syntax validation
Import checking
Security scanning
Best practices review
Checks:
Python syntax errors
Missing imports
Dangerous functions (eval, exec)
Security vulnerabilities
Code structure
Agent Runner (Executor)
Responsibilities:
Execute projects in venv
Monitor processes
Capture stdout/stderr
Handle runtime errors
Process control (start/stop)
Features:
Background execution
Real-time monitoring
Error detection
Auto-restart on fix
Agent Admin (System Manager)
Responsibilities:
User management
Project lifecycle control
Access control
System monitoring
Restrictions:
Cannot change user passwords (security)
Admin-only features clearly marked
🐛 Known Issues & Workarounds
Issue 1: UI Stuck on Button Click
Symptom: UI hangs when clicking navigation buttons
Cause: Multiple orchestrator initialization
Workaround:
Refresh browser
Use browser back button
Restart Streamlit if persistent
Status: Fixed in latest version with caching
Issue 2: Chat Creates Multiple Projects
Symptom: Chat input triggers project creation loop
Cause: Form submission in chat context
Workaround:
Use FORM to create projects
Use CHAT only for Q&A
Don't use "buat" or "create" keywords in chat
Status: Fixed - chat now only provides information
Issue 3: Background Processor Errors
Symptom: DetachedInstanceError in logs
Cause: SQLAlchemy session management
Solution Applied:
expire_on_commit=False in session config
Query only needed fields
Separate transactions for processing
Status: Fixed
Issue 4: Project Status Not Updating
Symptom: Project stuck in BUILDING status
Cause: Background processor not processing messages
Debug:
# Check processor status
python -c "
from core.agent_processor import get_processor
print(get_processor().is_running)
"

# Check pending messages
python -c "
from database.connection import get_db
from database.models import AgentContext
with get_db() as db:
    count = db.query(AgentContext).filter(AgentContext.is_processed == False).count()
    print(f'Pending messages: {count}')
"
Workaround: Restart Streamlit
🗺️ Roadmap
Version 1.1 (Q1 2025)
[ ] Fix UI responsiveness issues
[ ] Improve background processor stability
[ ] Add project templates management
[ ] Enhanced error recovery
Version 1.2 (Q2 2025)
[ ] LLM integration for smarter code generation
[ ] Real-time collaboration features
[ ] Docker containerization
[ ] API endpoints for external access
Version 2.0 (Q3 2025)
[ ] Multi-language support (not just Python)
[ ] Cloud deployment support
[ ] Advanced monitoring dashboard
[ ] Plugin system for custom agents
📁 Project Structure
xgus_mcp_orchestrator/
├── agents/                  # Agent implementations
│   ├── base_agent.py       # Base agent class
│   ├── dialog/             # Dialog agent
│   ├── coder/              # Coder agent
│   ├── reviewer/           # Reviewer agent
│   ├── runner/             # Runner agent
│   └── admin/              # Admin agent
├── core/                    # Core system
│   ├── agent_orchestrator.py  # Central coordinator
│   ├── agent_processor.py     # Background processor
│   ├── mcp_context.py         # MCP context manager
│   └── mcp_protocol.py        # MCP protocol definitions
├── database/                # Database layer
│   ├── connection.py       # DB connection
│   ├── models/             # SQLAlchemy models
│   ├── db_utils.py         # Helper functions
│   └── init_db.py          # Initialization
├── ui/                      # Streamlit UI
│   ├── pages/              # UI pages
│   └── components/         # Reusable components
├── config/                  # Configuration
│   └── settings.py         # Settings management
├── projects/                # User projects storage
├── logs/                    # System logs
├── app.py                   # Main Streamlit app
├── requirements.txt         # Dependencies
├── .env                     # Environment variables
└── README.md               # This file
🛠️ Development
Setup Development Environment
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Run linter
flake8 .

# Format code
black .
Run Tests
# All tests
python test_complete_system.py

# Specific component
python test_agents.py
python test_database.py
python test_processor.py
Debug Mode
# Enable debug logging
export LOG_LEVEL=DEBUG

# Run with verbose output
streamlit run app.py --logger.level=debug
🤝 Contributing
Contributions are welcome! Please follow these steps:
Fork the repository
Create a feature branch (git checkout -b feature/amazing-feature)
Commit your changes (git commit -m 'Add amazing feature')
Push to the branch (git push origin feature/amazing-feature)
Open a Pull Request
Code Style
Follow PEP 8
Use type hints
Add docstrings
Write tests for new features
📄 License
This project is licensed under the MIT License - see the LICENSE file for details.
👥 Authors
Your Name - Initial work - YourGitHub
🙏 Acknowledgments
Anthropic for Claude and MCP concepts
Streamlit for the amazing UI framework
SQLAlchemy for database ORM
All open source contributors
📞 Support & Contact
Getting Help
Issues: GitHub Issues
Discussions: GitHub Discussions
Email: support@xgus.dev
FAQ
Q: Kenapa project stuck di status BUILDING?
A: Background processor mungkin belum memproses. Tunggu 15-30 detik atau refresh browser.
Q: Bagaimana cara menambah project type baru?
A: Edit agents/coder/agent_coder.py dan tambahkan template di method _generate_*_code().
Q: Apakah bisa deploy ke production?
A: Saat ini masih development version. Untuk production, perlu:
PostgreSQL (replace SQLite)
Redis (untuk message queue)
Nginx reverse proxy
SSL certificates
Better authentication (OAuth2)
Q: Apakah support multiple users concurrent?
A: Ya, tapi ada limitations karena SQLite. Untuk scale, gunakan PostgreSQL.
🔧 Troubleshooting
Common Problems
1. Database Locked Error
# Solution: Rebuild database
rm xgus_mcp.db
python database/init_db.py
2. Import Errors
# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall
3. Port Already in Use
# Solution: Change port
streamlit run app.py --server.port 8502
4. Agent Not Responding
# Solution: Restart processor
python -c "
from core.agent_processor import stop_processor, start_processor
stop_processor()
start_processor()
"
5. Session State Issues
# Solution: Clear browser cache or use incognito
# Or restart Streamlit completely
📊 Performance Tips
Database Optimization
# Enable WAL mode (already default)
PRAGMA journal_mode=WAL;

# Vacuum database periodically
python -c "
from database.connection import engine
with engine.connect() as conn:
    conn.execute('VACUUM')
"
Background Processor Tuning
Edit core/agent_processor.py:
# Adjust check interval (default: 3 seconds)
self.check_interval = 5  # Less frequent = less CPU

# Adjust batch size (default: 10)
.limit(5)  # Process fewer messages at once
UI Performance
# Reduce auto-refresh frequency in monitoring
time.sleep(2)  # Increase sleep time
🔒 Security Considerations
Current Implementation
✅ Implemented:
Password hashing (SHA-256 with salt)
SQL injection protection (SQLAlchemy ORM)
CSRF protection (Streamlit built-in)
Session management
Admin vs User role separation
⚠️ Limitations:
No password change via agents (by design)
SQLite file permissions
No rate limiting
No 2FA support
Production Recommendations
# 1. Use environment variables for secrets
export DATABASE_URL="postgresql://..."
export SECRET_KEY="random-secure-key"

# 2. Enable HTTPS
streamlit run app.py --server.enableCORS=false --server.enableXsrfProtection=true

# 3. Use proper password hashing
pip install bcrypt
# Update User model to use bcrypt instead of SHA-256

# 4. Add rate limiting
pip install streamlit-ratelimit
🧪 Testing Guide
Manual Testing Checklist
Authentication
[ ] Register new user
[ ] Login with valid credentials
[ ] Login with invalid credentials
[ ] Logout
[ ] Reset password
Project Creation
[ ] Create video generator project
[ ] Create web scraper project
[ ] Create youtube tool project
[ ] Create general project
[ ] Verify auto code generation
[ ] Check dependency suggestions
Project Management
[ ] List all projects
[ ] View project details
[ ] Check project status updates
[ ] View project logs
[ ] Delete project (if implemented)
Project Execution
[ ] Run ready project
[ ] Stop running project
[ ] Restart project
[ ] View execution output
[ ] Check error handling
Agent System
[ ] Dialog agent responses
[ ] Code generation quality
[ ] Code review accuracy
[ ] Background processing
[ ] Error recovery
Automated Tests
# Run all tests
bash -c "
python test_database.py
python test_agents.py
python test_processor.py
python test_complete_system.py
"
📈 Monitoring & Logs
Log Files
# System logs
tail -f logs/system.log
# Agent logs
tail -f logs/agents.log

# Database logs
tail -f logs/database.log
Health Check
# Check system health
python -c "
from core.agent_processor import get_processor
from database.connection import engine

# Check processor
proc = get_processor()
print(f'Processor running: {proc.is_running}')

# Check database
try:
    with engine.connect() as conn:
        print('Database: OK')
except Exception as e:
    print(f'Database: ERROR - {e}')
"
Metrics Dashboard (Future)
Coming in v1.2:
Active users count
Project creation rate
Success/failure ratio
Average execution time
Agent response time
Queue depth
🌐 Deployment Guide
Local Development
Already covered in Installation
VPS Deployment (Ubuntu 22.04)
# 1. Update system
sudo apt update && sudo apt upgrade -y

# 2. Install Python 3.12
sudo apt install python3.12 python3.12-venv python3-pip -y

# 3. Clone repository
git clone https://github.com/yourusername/xgus-mcp-orchestrator.git
cd xgus-mcp-orchestrator

# 4. Setup
bash final_setup.sh

# 5. Install systemd service
sudo tee /etc/systemd/system/xgus-mcp.service << EOF
[Unit]
Description=Xgus MCP Orchestrator
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment="PATH=$(pwd)/venv/bin"
ExecStart=$(pwd)/venv/bin/streamlit run app.py --server.port=8501 --server.address=0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
Install nginx
sudo apt install nginx -y

# Configure
sudo tee /etc/nginx/sites-available/xgus-mcp << 'EOF'
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/xgus-mcp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
SSL with Let's Encrypt
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal (already configured by certbot)
sudo certbot renew --dry-run
📦 Docker Support (Coming Soon)
# Dockerfile (preview)
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python database/init_db.py

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
# docker-compose.yml (preview)
version: '3.8'

services:
  xgus-mcp:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    environment:
      - DATABASE_URL=sqlite:///./data/xgus_mcp.db
    restart: unless-stopped
🔄 Migration Guide
From v0.9 to v1.0
# 1. Backup database
cp xgus_mcp.db xgus_mcp.db.backup

# 2. Update code
git pull origin main

# 3. Update dependencies
pip install -r requirements.txt --upgrade

# 4. Run migrations (if any)
python database/migrations/migrate_v1.py

# 5. Restart application
bash run_streamlit.sh
📚 Additional Resources
Documentation
Architecture Deep Dive (coming soon)
Agent Development Guide (coming soon)
API Reference (coming soon)
Database Schema (coming soon)
Tutorials
Creating Custom Agents (coming soon)
Adding Project Templates (coming soon)
Extending MCP Protocol (coming soon)
Community
Discord Server (coming soon)
Twitter (coming soon)
Blog (coming soon)
🎓 Learning Resources
Understanding MCP (Model Context Protocol)
Anthropic MCP Docs
Multi-Agent Systems
Agent Communication Languages
Related Projects
AutoGPT
LangChain Agents
CrewAI
💡 Best Practices
For Users
Always describe projects clearly - Better description = better code
Check dependencies - Make sure they're installed before running
Monitor logs - Check logs page for errors
Use appropriate project types - Choose the right template
Test incrementally - Start simple, then add complexity
For Developers
Follow agent protocol - Use MCP for all inter-agent communication
Handle errors gracefully - Always catch and log exceptions
Use transactions - Wrap database operations in transactions
Test thoroughly - Write tests for new features
Document code - Add docstrings and comments
🏆 Credits & Attribution
Technologies Used
Python 3.12 - Core language
Streamlit - Web UI framework
SQLAlchemy - Database ORM
SQLite - Database engine
MoviePy - Video processing
BeautifulSoup4 - Web scraping
Selenium - Browser automation
pytube/yt-dlp - YouTube tools
Inspiration
Anthropic's Claude and MCP concepts
Multi-agent AI systems research
DevOps automation tools
Low-code/no-code platforms
📝 Changelog
Version 1.0.0 (December 2024)
Initial Release
Features:
✅ 5 Specialized agents (Dialog, Coder, Reviewer, Runner, Admin)
✅ MCP-based communication
✅ Background message processor
✅ Streamlit web UI
✅ User authentication
✅ Project lifecycle management
✅ Automatic code generation
✅ Code review system
✅ Project execution monitoring
✅ Comprehensive logging
Known Issues:
UI responsiveness on multiple clicks
Chat interface project creation loop (fixed)
Background processor errors (fixed)
🔮 Future Vision
Xgus MCP Orchestrator aims to become:
Universal Code Generator - Support multiple languages (JS, Go, Rust)
Cloud-Native Platform - Kubernetes deployment, microservices
AI-Powered - LLM integration for smarter code generation
Collaborative - Real-time multi-user support
Extensible - Plugin ecosystem for custom agents
Enterprise-Ready - SSO, RBAC, audit logs
🎉 Thank You!
Terima kasih telah menggunakan Xgus MCP Orchestrator!
Jika project ini berguna, please:
⭐ Star the repository
🐛 Report bugs
💡 Suggest features
🤝 Contribute code
📢 Share with others
Happy Coding! 🚀
Last Updated: December 2024
Version: 1.0.0
Status: Beta
EOF
---

## 🎁 BONUS: Quick Reference Card

```bash
cat > QUICK_REFERENCE.md << 'EOF'
# Xgus MCP Orchestrator - Quick Reference

## 🚀 Quick Start

```bash
bash final_setup.sh
bash run_streamlit.sh
# Open: http://localhost:8501
# Login: admin / admin123
📝 Common Commands
# Start app
bash run_streamlit.sh

# Reset password
python reset_admin_password.py

# Rebuild database
rm xgus_mcp.db && python database/init_db.py

# Run tests
python test_complete_system.py

# Check logs
tail -f logs/system.log

# Stop Streamlit
Ctrl+C or kill $(lsof -t -i:8501)
🐛 Quick Fixes
UI Stuck
# Refresh browser or:
Ctrl+R (in browser)
Database Locked
rm xgus_mcp.db
python database/init_db.py
Agent Not Working
# Restart Streamlit
Ctrl+C
bash run_streamlit.sh
📊 Project Workflow
1. Login → 2. New Project → 3. Fill Form → 4. Wait 15s → 5. Check Projects → 6. Run Project
🎯 Agent Roles
Dialog: Talk to users
Coder: Write code
Reviewer: Check quality
Runner: Execute projects
Admin: Manage system
💡 Tips
Use FORM for projects, CHAT for questions
Wait 15 seconds after creating project
Check Logs page for errors
Refresh browser if stuck
Use "help" in chat for info
EOF
---
## 🎬 Final Deployment Script

```bash
cat > deploy.sh << 'EOF'
#!/bin/bash

echo "🚀 Xgus MCP Orchestrator - Deployment Script"
echo "============================================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo -e "${RED}❌ Please do not run as root${NC}"
   exit 1
fi

# 1. Setup environment
echo -e "${YELLOW}1️⃣ Setting up environment...${NC}"
source venv/bin/activate || { echo -e "${RED}❌ Failed to activate venv${NC}"; exit 1; }

# 2. Database
echo -e "${YELLOW}2️⃣ Initializing database...${NC}"
python database/init_db.py || { echo -e "${RED}❌ Database init failed${NC}"; exit 1; }

# 3. Test system
echo -e "${YELLOW}3️⃣ Running system tests...${NC}"
python test_complete_system.py || { echo -e "${RED}❌ Tests failed${NC}"; exit 1; }

# 4. Start application
echo -e "${YELLOW}4️⃣ Starting application...${NC}"
echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}✅ DEPLOYMENT SUCCESSFUL!${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo -e "${GREEN}🌐 Application starting at: http://localhost:8501${NC}"
echo -e "${GREEN}🔐 Login: admin / admin123${NC}"
echo ""
echo -e "${YELLOW}⚠️  IMPORTANT: Change default password!${NC}"
echo ""

# Start Streamlit
streamlit run app.py

EOF

chmod +x deploy.sh
✅ Final Checklist
cat > CHECKLIST.md << 'EOF'
# Pre-Deployment Checklist

## 🔧 Setup
- [ ] Python 3.12 installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Database initialized
- [ ] Admin user created

## 🧪 Testing
- [ ] Database tests pass
- [ ] Agent tests pass
- [ ] Processor tests pass
- [ ] Complete system test pass
- [ ] Manual UI test done

## 🔒 Security
- [ ] Default password changed
- [ ] .env file configured
- [ ] Secret key generated
- [ ] File permissions set

## 📚 Documentation
- [ ] README.md complete
- [ ] QUICK_REFERENCE.md available
- [ ] Known issues documented
- [ ] Troubleshooting guide ready

## 🚀 Deployment
- [ ] Port 8501 available
- [ ] Firewall configured (if needed)
- [ ] Systemd service created (if VPS)
- [ ] Nginx configured (if public)
- [ ] SSL certificate installed (if public)

## ✅ Post-Deployment
- [ ] Health check passed
- [ ] Can login successfully
- [ ] Can create project
- [ ] Can run project
- [ ] Background processor running
- [ ] Logs are being written

EOF
🎉 SELESAI! Sistem sudah lengkap dengan:
✅ Complete application code
✅ Comprehensive README.md
✅ Quick reference guide
✅ Deployment scripts
✅ Testing suite
✅ Troubleshooting guide
✅ Security considerations
✅ Future roadmap
✅ Pre-deployment checklist
Untuk deploy sekarang:
# Final test
bash final_setup.sh

# Deploy
bash deploy.sh

## 🔧 Environment Setup

After cloning the repository, set up your environment:

```bash
# Copy environment template
cp .env.example .env

# Edit with your configuration
nano .env  # or your favorite editor

# Or use automated setup
python setup_env.py
# Database
DATABASE_URL=sqlite:///./gusmcp_enhanced.db

# Security (change in production!)
SECRET_KEY=your_very_secret_key_here
ADMIN_PASSWORD=admin123

# Optional API Keys for enhanced features
OPENROUTER_FREE_KEY=your_key_here
Z_AI_PREMIUM_KEY=your_key_here

### **7. HAPUS .env DARI GIT JIKA SUDAH TER-TRACK**

```bash
# Jika .env sudah ter-track sebelumnya, hapus dari git
git rm --cached .env

# Atau jika ingin keep file lokal tapi remove dari git
git rm --cached .env
echo ".env" >> .gitignore

# Commit perubahan ini
git add .gitignore
git commit -m "Remove .env from version control"
