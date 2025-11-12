#!/usr/bin/env python3
"""
Complete system test
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def test_all_imports():
    """Test all imports"""
    print("🔍 Testing all system imports...")
    try:
        # Core
        from core.agent_orchestrator import AgentOrchestrator
        from core.mcp_context import MCPContextManager
        from core.mcp_protocol import MCPRequest, MCPResponse
        
        # Database
        from database.connection import get_db
        from database.models import User, Project, AgentContext
        from database.db_utils import create_user, create_project
        
        # Agents
        from agents import AgentDialog, AgentCoder, AgentReviewer, AgentRunner, AgentAdmin
        
        # UI (just check if files exist)
        from ui.pages import login_page, dashboard_page
        
        print("✅ All imports successful!")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database():
    """Test database"""
    print("\n🔍 Testing database...")
    try:
        from database.init_db import initialize
        initialize()
        print("✅ Database initialized!")
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_orchestrator():
    """Test orchestrator"""
    print("\n🔍 Testing orchestrator...")
    try:
        from core.agent_orchestrator import AgentOrchestrator
        from database.db_utils import get_user_by_username, create_user
        
        # Get or create test user
        user = get_user_by_username("test_user")
        if not user:
            user = create_user("test_user", "test@test.com", "test123")
        
        # Initialize orchestrator
        orchestrator = AgentOrchestrator(user_id=user['id'])
        
        # Test chat
        response = orchestrator.chat("help")
        print(f"✅ Chat response: {response['status']}")
        
        # Test system status
        status = orchestrator.get_system_status()
        print(f"✅ System status: {status['status']}")
        
        return True
    except Exception as e:
        print(f"❌ Orchestrator test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 XGUS MCP ORCHESTRATOR - COMPLETE SYSTEM TEST")
    print("=" * 60)
    
    tests = [
        test_all_imports,
        test_database,
        test_orchestrator
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {sum(results)}/{len(results)} passed")
    
    if all(results):
        print("✅ ALL TESTS PASSED!")
        print("\n🎉 System is ready to use!")
        print("\n📝 Next steps:")
        print("   1. Run: bash run_streamlit.sh")
        print("   2. Open browser: http://localhost:8501")
        print("   3. Login with: admin / admin123")
        print("   4. Create your first project!")
    else:
        print("❌ SOME TESTS FAILED!")
    print("=" * 60)

if __name__ == "__main__":
    main()
