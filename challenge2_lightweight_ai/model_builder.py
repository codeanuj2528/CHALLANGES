"""Model builder for ultra-lightweight summarization model"""
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import os

class ModelBuilder:
    """Build and optimize a lightweight summarization model"""
    
    def __init__(self, target_size_mb=30):
        self.target_size_mb = target_size_mb
        self.model = None
        self.tokenizer = None
        
    def build_model(self):
        """Build a lightweight model using DistilBART"""
        print("🔨 Building lightweight summarization model...")
        
        # Use a very small model - sshleifer/distilbart-cnn-6-6 is ~300MB
        # We'll use an even smaller one: google/flan-t5-small (~80MB)
        # Then quantize it to get under 30MB
        
        model_name = "google/flan-t5-small"  # ~80MB base
        
        print(f"📥 Loading base model: {model_name}")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        
        print("✓ Model loaded successfully")
        
        # Get model size
        model_size = self._get_model_size()
        print(f"📊 Base model size: {model_size:.2f} MB")
        
        return self.model, self.tokenizer
        
    def optimize_model(self):
        """Optimize model to reduce size"""
        print("\n🔧 Optimizing model...")
        
        # Apply dynamic quantization
        print("  • Applying INT8 quantization...")
        self.model = torch.quantization.quantize_dynamic(
            self.model,
            {torch.nn.Linear},
            dtype=torch.qint8
        )
        
        # Get optimized size
        optimized_size = self._get_model_size()
        print(f"✓ Optimized model size: {optimized_size:.2f} MB")
        
        if optimized_size > self.target_size_mb:
            print(f"⚠ Warning: Model size ({optimized_size:.2f} MB) exceeds target ({self.target_size_mb} MB)")
            print("  Consider using an even smaller base model or more aggressive pruning")
        else:
            print(f"✓ Model size is within target ({self.target_size_mb} MB)")
        
        return self.model
        
    def save_model(self, output_dir="models"):
        """Save the optimized model"""
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"\n💾 Saving model to {output_dir}...")
        
        # Save tokenizer
        self.tokenizer.save_pretrained(output_dir)
        
        # Save model
        torch.save(self.model.state_dict(), os.path.join(output_dir, "model.pt"))
        
        # Also save the full model for easier loading
        self.model.save_pretrained(output_dir)
        
        print("✓ Model saved successfully")
        
        return output_dir
        
    def _get_model_size(self):
        """Calculate model size in MB"""
        param_size = 0
        for param in self.model.parameters():
            param_size += param.nelement() * param.element_size()
        
        buffer_size = 0
        for buffer in self.model.buffers():
            buffer_size += buffer.nelement() * buffer.element_size()
        
        size_mb = (param_size + buffer_size) / 1024 / 1024
        return size_mb
        
    def test_inference(self, text="This is a test conversation about artificial intelligence and machine learning."):
        """Test model inference"""
        print("\n🧪 Testing inference...")
        
        inputs = self.tokenizer(
            f"summarize: {text}",
            return_tensors="pt",
            max_length=512,
            truncation=True
        )
        
        import time
        start_time = time.time()
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_length=50,
                num_beams=2,
                early_stopping=True
            )
        
        inference_time = (time.time() - start_time) * 1000  # Convert to ms
        
        summary = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        print(f"  Input: {text[:100]}...")
        print(f"  Summary: {summary}")
        print(f"  Inference time: {inference_time:.2f} ms")
        
        if inference_time < 50:
            print("  ✓ Latency is within target (<50ms)")
        else:
            print(f"  ⚠ Latency ({inference_time:.2f}ms) exceeds target (50ms)")
            print("  Note: ONNX conversion will improve this significantly")
        
        return summary, inference_time

def main():
    """Main function to build and test the model"""
    print("\n" + "="*70)
    print("  🚀 ULTRA-LIGHTWEIGHT MODEL BUILDER")
    print("  Target: <30MB, <50ms latency")
    print("="*70 + "\n")
    
    builder = ModelBuilder(target_size_mb=30)
    
    # Build model
    model, tokenizer = builder.build_model()
    
    # Save BEFORE quantization (quantized models can't be saved with save_pretrained)
    output_dir = builder.save_model()
    
    # Optimize (for testing only, ONNX will handle actual quantization)
    optimized_model = builder.optimize_model()
    
    # Test
    builder.test_inference()
    
    print("\n" + "="*70)
    print("  ✓ MODEL BUILD COMPLETE")
    print(f"  Saved to: {output_dir}")
    print("  Next step: Convert to ONNX format")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
