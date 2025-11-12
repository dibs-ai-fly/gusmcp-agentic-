#!/usr/bin/env python3
"""
Script verifikasi instalasi Xgus MCP Orchestrator
"""

import sys
from pathlib import Path

def check_dependencies():
    """Cek apakah semua dependency terinstall"""
    required_packages = [
        'streamlit',
        'dotenv',
        'requests',
        'bs4',
        'selenium',
        'pandas',
        'numpy',
        'moviepy',
        'cv2',
        'PIL',
        'textblob',
        'wordcloud',
        'pytube',
        'matplotlib',
        'sqlalchemy',
        'pydantic'
    ]
    
    print("🔍 Memeriksa dependencies...\n")
    missing = []
    
    for package in required_packages:
        try:
            if package == 'bs4':
                __import__('bs4')
            elif package == 'PIL':
                __import__('PIL')
            elif package == 'cv2':
                __import__('cv2')
            elif package == 'dotenv':
                __import__('dotenv')
            else:
                __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Package yang hilang: {', '.join(missing)}")
        return False
    else:
        print("\n✅ Semua dependencies terinstall dengan baik!")
        return True

def check_structure():
    """Cek struktur direktori"""
    print("\n🔍 Memeriksa struktur direktori...\n")
    
    required_dirs = [
        'agents/dialog',
        'agents/coder',
        'agents/reviewer',
        'agents/runner',
        'agents/admin',
        'core',
        'database/migrations',
        'database/models',
        'ui/components',
        'ui/pages',
        'logs',
        'projects/user_projects',
        'utils',
        'config'
    ]
    
    missing_dirs = []
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✅ {dir_path}")
        else:
            print(f"❌ {dir_path}")
            missing_dirs.append(dir_path)
    
    if missing_dirs:
        print(f"\n⚠️  Direktori yang hilang: {', '.join(missing_dirs)}")
        return False
    else:
        print("\n✅ Struktur direktori lengkap!")
        return True

def check_config():
    """Cek file konfigurasi"""
    print("\n🔍 Memeriksa file konfigurasi...\n")
    
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from config.settings import validate_config
        
        errors = validate_config()
        if errors:
            print("⚠️  Warning konfigurasi:")
            for error in errors:
                print(f"   - {error}")
            print("\n💡 Edit file .env untuk mengisi konfigurasi yang diperlukan")
        else:
            print("✅ Konfigurasi valid!")
        
        return True
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return False

def main():
    """Main verification"""
    print("=" * 60)
    print("🚀 XGUS MCP ORCHESTRATOR - VERIFIKASI SETUP")
    print("=" * 60)
    
    results = []
    
    # Check dependencies
    results.append(check_dependencies())
    
    # Check structure
    results.append(check_structure())
    
    # Check config
    results.append(check_config())
    
    print("\n" + "=" * 60)
    if all(results):
        print("✅ SETUP BERHASIL! Siap lanjut ke Tahap 2")
    else:
        print("⚠️  Ada beberapa masalah. Perbaiki sebelum lanjut.")
    print("=" * 60)

if __name__ == "__main__":
    main()
