"""
Service Factory - Switch between mock and real services
"""
import os
from typing import Union

# Import mock services
from .mock_ocr import MockOCRService
from .mock_ernie import MockERNIEService

# Import real services
from .novita_ocr_service import NovitaOCRService
from .novita_ernie_service import NovitaERNIEService
from .paddleocr_service import PaddleOCRService  # Legacy Baidu support
from .ernie_service import ERNIEService  # Legacy Baidu support


class ServiceFactory:
    """
    Factory for creating service instances
    Switches between mock and real services based on configuration
    """
    
    def __init__(self):
        self.service_mode = os.getenv("SERVICE_MODE", "mock").lower()
        self._ocr_service = None
        self._ernie_service = None
    
    def get_ocr_service(self) -> Union[MockOCRService, NovitaOCRService, PaddleOCRService]:
        """
        Get OCR service instance (mock or real)
        
        Returns:
            OCR service instance
        """
        if self._ocr_service is None:
            if self.service_mode == "real":
                # Use Novita AI (OpenAI-compatible, much simpler!)
                print("🚀 Using Novita AI PaddleOCR service (OpenAI-compatible)")
                self._ocr_service = NovitaOCRService()
            elif self.service_mode == "baidu":
                # Legacy Baidu support
                print("🚀 Using Baidu PaddleOCR service (legacy)")
                self._ocr_service = PaddleOCRService()
            else:
                print("🔧 Using MOCK OCR service (set SERVICE_MODE=real for production)")
                self._ocr_service = MockOCRService()
        
        return self._ocr_service
    
    def get_ernie_service(self) -> Union[MockERNIEService, NovitaERNIEService, ERNIEService]:
        """
        Get ERNIE service instance (mock or real)
        
        Returns:
            ERNIE service instance
        """
        if self._ernie_service is None:
            if self.service_mode == "real":
                # Use Novita AI ERNIE (OpenAI-compatible, much simpler!)
                print("🚀 Using Novita AI ERNIE service (OpenAI-compatible)")
                self._ernie_service = NovitaERNIEService()
            elif self.service_mode == "baidu":
                # Legacy Baidu support
                print("🚀 Using Baidu ERNIE service (legacy)")
                self._ernie_service = ERNIEService()
            else:
                print("🔧 Using MOCK ERNIE service (set SERVICE_MODE=real for production)")
                self._ernie_service = MockERNIEService()
        
        return self._ernie_service
    
    def set_service_mode(self, mode: str):
        """
        Change service mode at runtime
        
        Args:
            mode: "mock" or "real"
        """
        if mode.lower() not in ["mock", "real"]:
            raise ValueError("Service mode must be 'mock' or 'real'")
        
        self.service_mode = mode.lower()
        # Reset cached instances
        self._ocr_service = None
        self._ernie_service = None
        print(f"✅ Service mode changed to: {self.service_mode}")


# Global factory instance
service_factory = ServiceFactory()


# Convenience functions
def get_ocr_service():
    """Get OCR service (mock or real based on config)"""
    return service_factory.get_ocr_service()


def get_ernie_service():
    """Get ERNIE service (mock or real based on config)"""
    return service_factory.get_ernie_service()
