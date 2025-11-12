#!/usr/bin/env python3
"""
Test script untuk agent system
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def test_agent_imports():
    """Test import all agents"""
    print("🔍 Testing agent imports...")
    try:
        from agents import (
            BaseAgent, AgentDialog, AgentCoder,
            AgentReviewer, AgentRunner, AgentAdmin
        )
        from core.agent_orchestrator import AgentOrchestrator
        print("✅ All agents imported successfully")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_orchestrator_init():
    """Test orchestrator initialization"""
    print("\n🔍 Testing orchestrator initialization...")
    try:
        from core.agent_orchestrator import AgentOrchestrator
        from database.db_utils import get_user_by_username
        
        # Get test user
        user = get_user_by_username("test_user")
        if not user:
            print("⚠️  No test user, creating one...")
            from database.db_utils import create_user
            user = create_user(
                username="test_user_agent",
                email="test_agent@test.com",
                password="test123"
            )
        
        # Initialize orchestrator
        orchestrator = AgentOrchestrator(user_id=user['id'])
        print(f"✅ Orchestrator initialized for user {user['username']}")
        
        return True
    except Exception as e:
        print(f"❌ Orchestrator init failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dialog_agent():
    """Test dialog agent"""
    print("\n🔍 Testing Dialog Agent...")
    try:
        from agents.dialog.agent_dialog import AgentDialog
        from database.db_utils import get_user_by_username
        
        user = get_user_by_username("test_user")
        if not user:
            print("⚠️  No test user")
            return False
        
        dialog = AgentDialog(user_id=user['id'])
        
        # Test chat
        response = dialog.chat("help")
        print(f"✅ Dialog response: {response['message'][:100]}...")
        
        return True
    except Exception as e:
        print(f"❌ Dialog test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_full_workflow():
    """Test complete workflow"""
    print("\n🔍 Testing Full Workflow...")
    try:
        from core.agent_orchestrator import AgentOrchestrator
        from database.db_utils import get_user_by_username
        
        user = get_user_by_username("test_user")
        if not user:
            print("⚠️  No test user")
            return False
        
        orchestrator = AgentOrchestrator(user_id=user['id'])
        
        # Test create project
        result = orchestrator.create_project(
            project_type="video_generator",
            description="Test video generator",
            auto_generate=False  # Don't auto-generate for test
        )
        
        print(f"✅ Project creation: {result['status']}")
        if result['status'] == 'success':
            print(f"   Project ID: {result['data']['project_id']}")
        
        return True
    except Exception as e:
        print(f"❌ Workflow test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 XGUS MCP ORCHESTRATOR - AGENT TESTING")
    print("=" * 60)
    
    tests = [
        test_agent_imports,
        test_orchestrator_init,
        test_dialog_agent,
        test_full_workflow
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {sum(results)}/{len(results)} passed")
    
    if all(results):
        print("✅ ALL AGENT TESTS PASSED!")
        print("\n🎉 Tahap 3 selesai dengan sempurna!")
        print("🚀 Siap lanjut ke Tahap 4: Streamlit UI")
    else:
        print("❌ SOME TESTS FAILED!")
    print("=" * 60)

if __name__ == "__main__":
    main()
