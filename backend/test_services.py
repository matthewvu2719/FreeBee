"""
Test script for OCR and ERNIE services
Run this to verify your API configuration
"""
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_ocr_service():
    """Test OCR service (mock or real)"""
    from app.services.service_factory import get_ocr_service
    
    print("\n" + "="*60)
    print("Testing OCR Service")
    print("="*60)
    
    ocr_service = get_ocr_service()
    
    # Create a simple test image (mock data)
    test_data = b"fake image data"
    filename = "test_schedule.jpg"
    
    try:
        result = await ocr_service.process_image(test_data, filename)
        
        print(f"✅ OCR Service: {type(ocr_service).__name__}")
        print(f"📄 Document ID: {result.document_id}")
        print(f"📝 Extracted Text: {result.extracted_text[:100]}...")
        print(f"🎯 Confidence: {result.confidence_score:.2f}")
        print(f"🔍 Fields Found: {len(result.identified_fields)}")
        
        for field in result.identified_fields:
            print(f"   - {field.field_name}: {field.value} (confidence: {field.confidence:.2f})")
        
        return True
        
    except Exception as e:
        print(f"❌ OCR Service Error: {str(e)}")
        return False


async def test_ernie_service():
    """Test ERNIE service (mock or real)"""
    from app.services.service_factory import get_ernie_service
    
    print("\n" + "="*60)
    print("Testing ERNIE Service")
    print("="*60)
    
    ernie_service = get_ernie_service()
    
    try:
        # Test 1: Duration suggestion
        print("\n📊 Test 1: Duration Suggestion")
        duration = await ernie_service.suggest_duration("Math Class", "education")
        print(f"   Event: 'Math Class' (education)")
        print(f"   Suggested Duration: {duration} minutes ({duration/60:.1f} hours)")
        
        # Test 2: Natural language parsing
        print("\n💬 Test 2: Natural Language Parsing")
        text = "Schedule a gym session on Monday at 2pm for 90 minutes"
        result = await ernie_service.parse_natural_language(text)
        print(f"   Input: '{text}'")
        print(f"   Parsed:")
        print(f"      - Title: {result.get('title')}")
        print(f"      - Duration: {result.get('duration')} minutes")
        print(f"      - Day: {result.get('day')}")
        print(f"      - Time: {result.get('time')}")
        print(f"      - Category: {result.get('category')}")
        print(f"      - Confidence: {result.get('confidence', 0):.2f}")
        
        # Test 3: Category suggestion
        print("\n🏷️  Test 3: Category Suggestion")
        category = await ernie_service.suggest_event_category("Team Meeting")
        print(f"   Event: 'Team Meeting'")
        print(f"   Suggested Category: {category}")
        
        print(f"\n✅ ERNIE Service: {type(ernie_service).__name__}")
        return True
        
    except Exception as e:
        print(f"❌ ERNIE Service Error: {str(e)}")
        return False


async def test_service_switching():
    """Test switching between mock and real services"""
    from app.services.service_factory import service_factory
    
    print("\n" + "="*60)
    print("Testing Service Switching")
    print("="*60)
    
    original_mode = service_factory.service_mode
    
    try:
        # Test mock mode
        service_factory.set_service_mode("mock")
        ocr = service_factory.get_ocr_service()
        print(f"✅ Mock Mode: {type(ocr).__name__}")
        
        # Test real mode (will use mock if no API keys)
        service_factory.set_service_mode("real")
        ocr = service_factory.get_ocr_service()
        print(f"✅ Real Mode: {type(ocr).__name__}")
        
        return True
        
    except Exception as e:
        print(f"❌ Service Switching Error: {str(e)}")
        return False
    finally:
        # Restore original mode
        service_factory.set_service_mode(original_mode)


async def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 Freebee API Services Test Suite")
    print("="*60)
    
    # Show configuration
    service_mode = os.getenv("SERVICE_MODE", "mock")
    has_api_key = bool(os.getenv("BAIDU_API_KEY"))
    
    print(f"\n⚙️  Configuration:")
    print(f"   SERVICE_MODE: {service_mode}")
    print(f"   BAIDU_API_KEY: {'✅ Set' if has_api_key else '❌ Not set'}")
    
    if service_mode == "real" and not has_api_key:
        print("\n⚠️  WARNING: SERVICE_MODE is 'real' but BAIDU_API_KEY is not set!")
        print("   Services will fail. Set your API keys in .env file.")
    
    # Run tests
    results = []
    
    results.append(await test_ocr_service())
    results.append(await test_ernie_service())
    results.append(await test_service_switching())
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")
    
    print("\n💡 Tips:")
    print("   - Use SERVICE_MODE=mock for development")
    print("   - Use SERVICE_MODE=real with API keys for production")
    print("   - Get API keys from: https://console.bce.baidu.com/")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
