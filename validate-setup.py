#!/usr/bin/env python3
"""
Validation script to check if the project setup is correct
This can be run without Docker to validate the structure
"""
import os
import json
import sys
from pathlib import Path

def check_file_exists(filepath, description):
    """Check if a file exists and print status"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (missing)")
        return False

def check_directory_structure():
    """Validate the project directory structure"""
    print("🔍 Checking project structure...")
    
    required_files = [
        # Backend files
        ("backend/app/main.py", "Backend main application"),
        ("backend/app/models/__init__.py", "Backend models package"),
        ("backend/app/models/timeblock.py", "TimeBlock model"),
        ("backend/app/models/event.py", "Event model"),
        ("backend/app/models/freetime.py", "FreeTimeSlot model"),
        ("backend/app/models/ocr.py", "OCR models"),
        ("backend/requirements.txt", "Backend dependencies"),
        ("backend/Dockerfile", "Backend Docker configuration"),
        ("backend/tests/test_models.py", "Backend tests"),
        
        # Frontend files
        ("frontend/package.json", "Frontend dependencies"),
        ("frontend/App.tsx", "Frontend main app"),
        ("frontend/src/types/index.ts", "Frontend type definitions"),
        ("frontend/src/services/apiClient.ts", "API client"),
        ("frontend/src/store/store.ts", "Redux store"),
        ("frontend/Dockerfile", "Frontend Docker configuration"),
        
        # Docker files
        ("docker-compose.yml", "Docker Compose configuration"),
        ("docker-compose.dev.yml", "Development Docker Compose"),
        
        # Documentation
        ("README.md", "Project documentation"),
    ]
    
    all_good = True
    for filepath, description in required_files:
        if not check_file_exists(filepath, description):
            all_good = False
    
    return all_good

def validate_package_json():
    """Validate frontend package.json has required dependencies"""
    print("\n📦 Checking frontend dependencies...")
    
    try:
        with open("frontend/package.json", "r") as f:
            package_data = json.load(f)
        
        required_deps = [
            "react", "react-native", "expo", "@react-navigation/native",
            "@reduxjs/toolkit", "react-redux", "axios"
        ]
        
        required_dev_deps = [
            "typescript", "@types/react", "jest", "fast-check", "detox"
        ]
        
        deps = package_data.get("dependencies", {})
        dev_deps = package_data.get("devDependencies", {})
        
        all_good = True
        
        for dep in required_deps:
            if dep in deps:
                print(f"✅ Frontend dependency: {dep}")
            else:
                print(f"❌ Missing frontend dependency: {dep}")
                all_good = False
        
        for dep in required_dev_deps:
            if dep in dev_deps:
                print(f"✅ Frontend dev dependency: {dep}")
            else:
                print(f"❌ Missing frontend dev dependency: {dep}")
                all_good = False
        
        return all_good
        
    except Exception as e:
        print(f"❌ Error reading package.json: {e}")
        return False

def validate_requirements_txt():
    """Validate backend requirements.txt has required dependencies"""
    print("\n🐍 Checking backend dependencies...")
    
    try:
        with open("backend/requirements.txt", "r") as f:
            requirements = f.read()
        
        required_packages = [
            "fastapi", "uvicorn", "pydantic", "paddleocr", 
            "erniebot", "pytest", "hypothesis", "httpx"
        ]
        
        all_good = True
        for package in required_packages:
            if package in requirements:
                print(f"✅ Backend dependency: {package}")
            else:
                print(f"❌ Missing backend dependency: {package}")
                all_good = False
        
        return all_good
        
    except Exception as e:
        print(f"❌ Error reading requirements.txt: {e}")
        return False

def main():
    """Main validation function"""
    print("🐊 Gator Time Project Setup Validation")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists(".kiro/specs/gator-time"):
        print("❌ Not in the correct project directory. Please run from the project root.")
        sys.exit(1)
    
    structure_ok = check_directory_structure()
    frontend_deps_ok = validate_package_json()
    backend_deps_ok = validate_requirements_txt()
    
    print("\n" + "=" * 50)
    
    if structure_ok and frontend_deps_ok and backend_deps_ok:
        print("🎉 All validations passed! Project setup is complete.")
        print("\n📋 Next steps:")
        print("1. Start Docker Desktop")
        print("2. Run: docker-compose -f docker-compose.dev.yml up -d")
        print("3. Access backend at: http://localhost:8000")
        print("4. Access frontend at: http://localhost:19000")
        print("\nOr use the setup scripts:")
        print("- Windows: scripts\\dev-setup.bat")
        print("- macOS/Linux: ./scripts/dev-setup.sh")
    else:
        print("❌ Some validations failed. Please check the missing files/dependencies.")
        sys.exit(1)

if __name__ == "__main__":
    main()