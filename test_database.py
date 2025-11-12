#!/usr/bin/env python3
"""
Script untuk testing database setup
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test import semua models"""
    print("🔍 Testing imports...")
    try:
        from database.models import (
            User, Project, ProjectStatus,
            AgentContext, AgentType, MessageType,
            ProjectLog, LogLevel,
            ProjectReview, ProjectExecution, UserSession
        )
        print("✅ All models imported successfully")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_database_connection():
    """Test database connection"""
    print("\n🔍 Testing database connection...")
    try:
        from database.connection import engine
        connection = engine.connect()
        connection.close()
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def test_create_tables():
    """Test table creation"""
    print("\n🔍 Testing table creation...")
    try:
        from database.init_db import initialize
        result = initialize()
        if result:
            print("✅ Tables created successfully")
        return result
    except Exception as e:
        print(f"❌ Table creation failed: {e}")
        return False

def test_crud_operations():
    """Test basic CRUD operations"""
    print("\n🔍 Testing CRUD operations...")
    try:
        from database.db_utils import create_user, create_project, get_user_by_username
        from database.models import ProjectStatus
        
        # Create test user - sekarang return dict
        user_dict = create_user(
            username="test_user",
            email="test@test.com",
            password="test123"
        )
        print(f"✅ User created: {user_dict['username']}")
        
        # Create test project
        project_dict = create_project(
            user_id=user_dict['id'],
            project_id="test_project_001",
            name="Test Project",
            description="Testing database operations"
        )
        print(f"✅ Project created: {project_dict['project_id']}")
        
        # Read user
        retrieved_user = get_user_by_username("test_user")
        if retrieved_user:
            print(f"✅ User retrieved: {retrieved_user['username']}")
        
        return True
    except Exception as e:
        print(f"❌ CRUD operations failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_mcp_context():
    """Test MCP Context Manager"""
    print("\n🔍 Testing MCP Context Manager...")
    try:
        from core.mcp_context import MCPContextManager
        from database.models import AgentType, MessageType
        from database.db_utils import get_user_by_username
        
        user_dict = get_user_by_username("test_user")
        if not user_dict:
            print("⚠️  No test user found, skipping MCP test")
            return True
        
        # Create MCP context - gunakan dict
        mcp = MCPContextManager(user_id=user_dict['id'])
        
        # Send test message
        context_id = mcp.send_message(
            from_agent=AgentType.DIALOG,
            to_agent=AgentType.CODER,
            message="Test message",
            message_type=MessageType.REQUEST,
            metadata={"test": "data"}
        )
        print(f"✅ Message sent: context_id={context_id}")
        
        # Get pending messages
        pending = mcp.get_pending_messages(for_agent=AgentType.CODER)
        print(f"✅ Pending messages retrieved: {len(pending)}")
        
        # Get session summary
        summary = mcp.get_session_summary()
        print(f"✅ Session summary: {summary['total_messages']} messages")
        
        return True
    except Exception as e:
        print(f"❌ MCP context test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 XGUS MCP ORCHESTRATOR - DATABASE TESTING")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_database_connection,
        test_create_tables,
        test_crud_operations,
        test_mcp_context
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {sum(results)}/{len(results)} passed")
    
    if all(results):
        print("✅ ALL TESTS PASSED!")
        print("\n🎉 Tahap 2 selesai dengan sempurna!")
        print("🚀 Siap lanjut ke Tahap 3: Agent Implementation")
    else:
        print("❌ SOME TESTS FAILED!")
    print("=" * 60)

if __name__ == "__main__":
    main()
