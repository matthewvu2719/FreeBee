"""
Startup check script - validates configuration on backend startup
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_configuration():
    """Check and display configuration status"""
    print("\n" + "="*60)
    print("🐝 Freebee Backend - Configuration Check")
    print("="*60)
    
    # Check service mode
    service_mode = os.getenv("SERVICE_MODE", "mock").lower()
    print(f"\n📋 Service Mode: {service_mode.upper()}")
    
    if service_mode not in ["mock", "real"]:
        print("⚠️  WARNING: Invalid SERVICE_MODE. Using 'mock' as default.")
        service_mode = "mock"
    
    # Check API credentials
    has_api_key = bool(os.getenv("BAIDU_API_KEY"))
    has_secret_key = bool(os.getenv("BAIDU_SECRET_KEY"))
    
    print(f"\n🔑 API Credentials:")
    print(f"   BAIDU_API_KEY: {'✅ Set' if has_api_key else '❌ Not set'}")
    print(f"   BAIDU_SECRET_KEY: {'✅ Set' if has_secret_key else '❌ Not set'}")
    
    # Validate configuration
    if service_mode == "real":
        if not has_api_key or not has_secret_key:
            print("\n⚠️  WARNING: SERVICE_MODE is 'real' but API credentials are missing!")
            print("   OCR and ERNIE services will fail.")
            print("   Solutions:")
            print("   1. Add BAIDU_API_KEY and BAIDU_SECRET_KEY to .env file")
            print("   2. Or set SERVICE_MODE=mock for development")
            print("\n   Get API keys from: https://console.bce.baidu.com/")
        else:
            print("\n✅ Configuration valid for REAL mode")
            print("   Using Baidu APIs for OCR and ERNIE services")
    else:
        print("\n✅ Configuration valid for MOCK mode")
        print("   Using mock services (no API calls)")
        if has_api_key and has_secret_key:
            print("   💡 Tip: Set SERVICE_MODE=real to use actual APIs")
    
    # Check other settings
    debug = os.getenv("DEBUG", "True")
    log_level = os.getenv("LOG_LEVEL", "INFO")
    
    print(f"\n⚙️  Other Settings:")
    print(f"   DEBUG: {debug}")
    print(f"   LOG_LEVEL: {log_level}")
    
    print("\n" + "="*60)
    print("🚀 Starting FastAPI server...")
    print("="*60 + "\n")

if __name__ == "__main__":
    check_configuration()
