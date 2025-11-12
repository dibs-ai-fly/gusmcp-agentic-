#!/usr/bin/env python3
"""
Test background processor
"""

import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def test_processor():
    """Test agent processor"""
    print("🧪 Testing Agent Processor")
    print("=" * 60)
    
    from core.agent_processor import start_processor, get_processor
    from core.agent_orchestrator import AgentOrchestrator
    from database.db_utils import get_user_by_username
    
    # Start processor
    print("🚀 Starting background processor...")
    start_processor()
    
    processor = get_processor()
    print(f"✅ Processor running: {processor.is_running}")
    
    # Get user
    user = get_user_by_username("admin")
    if not user:
        print("❌ Admin user not found")
        return
    
    # Create orchestrator
    orchestrator = AgentOrchestrator(user_id=user['id'])
    
    # Create test project
    print("\n📦 Creating test project...")
    result = orchestrator.create_project(
        project_type="general",
        description="Test project for processor",
        auto_generate=True
    )
    
    print(f"✅ Project created: {result['status']}")
    if result['status'] == 'success':
        project_id = result['data']['project_id']
        print(f"   Project ID: {project_id}")
        
        # Wait for processor to work
        print("\n⏳ Waiting for background processor (10 seconds)...")
        for i in range(10):
            time.sleep(1)
            print(f"   {i+1}/10 seconds...")
        
        # Check project status
        print("\n🔍 Checking project status...")
        project_info = orchestrator.get_project_info(project_id)
        
        if project_info['status'] == 'success':
            project = project_info['data']['project']
            print(f"✅ Project status: {project['status']}")
            print(f"   Version: v{project['version']}")
            
            # Check logs
            logs = project_info['data']['logs']
            print(f"\n📋 Recent logs ({len(logs)}):")
            for log in logs[:5]:
                print(f"   - [{log['level']}] {log['message'][:60]}")
    
    print("\n" + "=" * 60)
    print("✅ Processor test completed!")

if __name__ == "__main__":
    test_processor()
