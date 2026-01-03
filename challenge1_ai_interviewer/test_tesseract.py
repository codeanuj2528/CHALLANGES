import pytesseract
import os

tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
print(f"Checking path: {tesseract_path}")
print(f"Exists: {os.path.exists(tesseract_path)}")

pytesseract.pytesseract.tesseract_cmd = tesseract_path

try:
    version = pytesseract.get_tesseract_version()
    print(f"Tesseract version found by Python: {version}")
    print("✅ SUCCESS: Python can use Tesseract!")
except Exception as e:
    print(f"❌ ERROR: {e}")
