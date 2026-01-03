from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import os

model_name = "google/flan-t5-small"
print(f"Testing download of {model_name}...")
try:
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    print("✅ Download successful!")
    
    os.makedirs("models", exist_ok=True)
    tokenizer.save_pretrained("models")
    model.save_pretrained("models")
    print("✅ Model saved to 'models' folder.")
except Exception as e:
    print(f"❌ Error: {e}")
