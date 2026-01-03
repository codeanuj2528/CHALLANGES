"""Screen capture and OCR extraction module"""
import time
import pyautogui
import pytesseract
from PIL import Image
import io
import threading
from typing import List, Dict, Optional
import config

class ScreenCapture:
    """Handles screen capture and OCR text extraction"""
    
    def __init__(self):
        self.is_capturing = False
        self.captured_texts = []
        self.capture_thread = None
        self.last_screenshot = None
        
        # Explicitly set tesseract path for Windows
        import os
        tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        if os.path.exists(tesseract_path):
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
    def start_capture(self):
        """Start continuous screen capture"""
        self.is_capturing = True
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        print("✓ Screen capture started")
        
    def stop_capture(self):
        """Stop screen capture"""
        self.is_capturing = False
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        print("✓ Screen capture stopped")
        
    def _capture_loop(self):
        """Continuous capture loop"""
        while self.is_capturing:
            try:
                # Capture screenshot
                screenshot = pyautogui.screenshot()
                self.last_screenshot = screenshot
                
                # Extract text using OCR
                text = self._extract_text(screenshot)
                
                if text and len(text.strip()) > 20:  # Only store meaningful text
                    timestamp = time.time()
                    self.captured_texts.append({
                        "timestamp": timestamp,
                        "text": text,
                        "type": self._classify_content(text)
                    })
                    print(f"📸 Captured text ({len(text)} chars)")
                
                time.sleep(config.SCREEN_CAPTURE_INTERVAL)
                
            except Exception as e:
                print(f"⚠ Screen capture error: {e}")
                time.sleep(1)
                
    def _extract_text(self, image: Image.Image) -> str:
        """Extract text from image using OCR"""
        try:
            # Convert to grayscale for better OCR
            gray_image = image.convert('L')
            
            # Perform OCR
            text = pytesseract.image_to_string(gray_image)
            return text.strip()
            
        except Exception as e:
            print(f"⚠ OCR error: {e}")
            return ""
            
    def _classify_content(self, text: str) -> str:
        """Classify the type of content based on text patterns"""
        text_lower = text.lower()
        
        # Check for code patterns
        code_indicators = ['def ', 'class ', 'import ', 'function', 'const ', 'var ', 'let ', '{}', '[]', '=>']
        if any(indicator in text_lower for indicator in code_indicators):
            return "code"
            
        # Check for slide patterns
        slide_indicators = ['slide', 'agenda', 'introduction', 'conclusion', 'overview']
        if any(indicator in text_lower for indicator in slide_indicators):
            return "slide"
            
        # Check for diagram/architecture patterns
        diagram_indicators = ['architecture', 'diagram', 'flow', 'database', 'api', 'server', 'client']
        if any(indicator in text_lower for indicator in diagram_indicators):
            return "diagram"
            
        return "general"
        
    def get_recent_content(self, seconds: int = 30) -> List[Dict]:
        """Get content captured in the last N seconds"""
        current_time = time.time()
        cutoff_time = current_time - seconds
        
        return [
            item for item in self.captured_texts
            if item["timestamp"] >= cutoff_time
        ]
        
    def get_all_content(self) -> List[Dict]:
        """Get all captured content"""
        return self.captured_texts.copy()
        
    def clear_content(self):
        """Clear captured content"""
        self.captured_texts.clear()
        print("✓ Captured content cleared")
