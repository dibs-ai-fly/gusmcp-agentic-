#!/usr/bin/env python3
"""
Setup script for GUSMCP Enhanced environment configuration
"""

import os
import secrets
from pathlib import Path

def setup_environment():
    """Setup .env file from template"""
    
    env_file = Path('.env')
    example_file = Path('.env.example')
    
    if env_file.exists():
        print("✅ .env file already exists")
        return
    
    if not example_file.exists():
        print("❌ .env.example not found")
        return
    
    # Generate secure secret key
    secret_key = secrets.token_urlsafe(32)
    
    # Read template
    with open(example_file, 'r') as f:
        template = f.read()
    
    # Replace placeholder values
    env_content = template.replace('your_secret_key_here_change_this_in_production', secret_key)
    
    # Write .env file
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print("✅ .env file created successfully!")
    print("🔐 Generated secure SECRET_KEY")
    print("📝 Please review and edit .env file with your actual API keys if needed")

if __name__ == "__main__":
    setup_environment()
