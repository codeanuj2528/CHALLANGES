"""Convert PyTorch model to ONNX format"""
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import onnx
from onnxruntime.quantization import quantize_dynamic, QuantType
import os

class ONNXConverter:
    """Convert and optimize model to ONNX format"""
    
    def __init__(self, model_dir="models"):
        self.model_dir = model_dir
        self.onnx_path = os.path.join(model_dir, "model.onnx")
        self.quantized_path = os.path.join(model_dir, "model_quantized.onnx")
        
    def convert_to_onnx(self):
        """Convert PyTorch model to ONNX"""
        print("\n🔄 Converting model to ONNX format...")
        
        # Load model and tokenizer
        print("  • Loading model...")
        tokenizer = AutoTokenizer.from_pretrained(self.model_dir)
        # Force return_dict=True and use_cache=False to avoid custom cache objects in output
        model = AutoModelForSeq2SeqLM.from_pretrained(self.model_dir, return_dict=True)
        model.config.use_cache = False
        model.eval()
        
        # Create dummy input
        dummy_text = "summarize: This is a test."
        inputs = tokenizer(dummy_text, return_tensors="pt")
        
        # T5 requires decoder_input_ids for export
        decoder_input_ids = torch.tensor([[0, 1]], dtype=torch.long)
        
        # Export to ONNX
        print("  • Exporting to ONNX...")
        torch.onnx.export(
            model,
            (inputs["input_ids"], inputs["attention_mask"], decoder_input_ids),
            self.onnx_path,
            input_names=["input_ids", "attention_mask", "decoder_input_ids"],
            output_names=["logits", "encoder_last_hidden_state"], # Explicit output names for T5
            dynamic_axes={
                "input_ids": {0: "batch", 1: "sequence"},
                "attention_mask": {0: "batch", 1: "sequence"},
                "decoder_input_ids": {0: "batch", 1: "sequence"},
                "logits": {0: "batch", 1: "sequence"}
            },
            opset_version=18,
            do_constant_folding=True
        )
        
        print(f"✓ ONNX model saved: {self.onnx_path}")
        
        # Check size
        size_mb = os.path.getsize(self.onnx_path) / 1024 / 1024
        print(f"  Model size: {size_mb:.2f} MB")
        
        return self.onnx_path
        
    def quantize_onnx(self):
        """Apply quantization to ONNX model"""
        print("\n🔧 Quantizing ONNX model...")
        
        if not os.path.exists(self.onnx_path):
            print("  ⚠ ONNX model not found. Converting first...")
            self.convert_to_onnx()
        
        # Apply dynamic quantization
        print("  • Applying INT8 quantization...")
        quantize_dynamic(
            self.onnx_path,
            self.quantized_path,
            weight_type=QuantType.QUInt8
        )
        
        print(f"✓ Quantized model saved: {self.quantized_path}")
        
        # Check sizes
        original_size = os.path.getsize(self.onnx_path) / 1024 / 1024
        quantized_size = os.path.getsize(self.quantized_path) / 1024 / 1024
        
        if original_size > 0:
            reduction = ((original_size - quantized_size) / original_size) * 100
        else:
            reduction = 0
            
        print(f"  Original size: {original_size:.2f} MB")
        print(f"  Quantized size: {quantized_size:.2f} MB")
        print(f"  Size reduction: {reduction:.1f}%")
        
        if quantized_size <= 30:
            print(f"  ✓ Model is within 30MB target!")
        else:
            print(f"  ⚠ Model ({quantized_size:.2f} MB) exceeds 30MB target")
        
        return self.quantized_path
        
    def verify_onnx(self):
        """Verify ONNX model"""
        print("\n✅ Verifying ONNX model...")
        
        path = self.quantized_path if os.path.exists(self.quantized_path) else self.onnx_path
        model = onnx.load(path)
        onnx.checker.check_model(model)
        
        print("✓ ONNX model is valid")
        
    def test_onnx_inference(self):
        """Test ONNX model inference speed"""
        print("\n🧪 Testing ONNX inference...")
        
        import onnxruntime as ort
        import numpy as np
        from transformers import AutoTokenizer
        import time
        
        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(self.model_dir)
        
        # Create session
        model_path = self.quantized_path if os.path.exists(self.quantized_path) else self.onnx_path
        session = ort.InferenceSession(model_path)
        
        # Prepare input
        text = "summarize: This is a test conversation about AI and machine learning."
        inputs = tokenizer(text, return_tensors="np", padding=True, truncation=True, max_length=512)
        
        # Prepare decoder input (start token)
        decoder_input_ids = np.array([[tokenizer.pad_token_id]], dtype=np.int64)
        # Replicate for batch size if needed (here batch is 1)
        
        # Warm-up run
        session.run(None, {
            "input_ids": inputs["input_ids"].astype(np.int64),
            "attention_mask": inputs["attention_mask"].astype(np.int64),
            "decoder_input_ids": decoder_input_ids
        })
        
        # Timed runs
        times = []
        for _ in range(10):
            start = time.time()
            outputs = session.run(None, {
                "input_ids": inputs["input_ids"].astype(np.int64),
                "attention_mask": inputs["attention_mask"].astype(np.int64),
                "decoder_input_ids": decoder_input_ids
            })
            times.append((time.time() - start) * 1000)
        
        avg_time = sum(times) / len(times)
        min_time = min(times)
        
        print(f"  Average inference time: {avg_time:.2f} ms")
        print(f"  Minimum inference time: {min_time:.2f} ms")
        
        if avg_time < 50:
            print("  ✓ Latency is within target (<50ms)")
        else:
            print(f"  ⚠ Latency ({avg_time:.2f}ms) exceeds target (50ms)")
        
        return avg_time

def main():
    """Main conversion function"""
    print("\n" + "="*70)
    print("  🔄 ONNX MODEL CONVERTER")
    print("  Converting to browser-compatible format")
    print("="*70 + "\n")
    
    converter = ONNXConverter()
    
    # Convert to ONNX
    converter.convert_to_onnx()
    
    # Quantize
    converter.quantize_onnx()
    
    # Verify
    converter.verify_onnx()
    
    # Test
    converter.test_onnx_inference()
    
    print("\n" + "="*70)
    print("  ✓ ONNX CONVERSION COMPLETE")
    print("  Model ready for browser deployment")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
