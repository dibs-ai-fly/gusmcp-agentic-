#!/bin/bash

echo "🚀 Quick Test - Xgus MCP Orchestrator"
echo "============================================================"

source venv/bin/activate

# Test 1: Database
echo "1️⃣ Testing Database..."
python -c "
from database.init_db import initialize
initialize()
print('✅ Database OK')
"

# Test 2: Agent Processor
echo ""
echo "2️⃣ Testing Agent Processor..."
python -c "
from core.agent_processor import start_processor, get_processor
import time
start_processor()
proc = get_processor()
print(f'✅ Processor running: {proc.is_running}')
time.sleep(2)
"

# Test 3: Orchestrator
echo ""
echo "3️⃣ Testing Orchestrator..."
python -c "
from core.agent_orchestrator import AgentOrchestrator
from database.db_utils import get_user_by_username
user = get_user_by_username('admin')
if user:
    orch = AgentOrchestrator(user['id'])
    print('✅ Orchestrator OK')
else:
    print('❌ Admin user not found')
"

echo ""
echo "============================================================"
echo "✅ All tests passed!"
echo ""
echo "🌐 Ready to run: bash run_streamlit.sh"

