# Ultra-Lightweight Client-Side AI

A browser-based AI system with <30MB model size and <50ms inference latency for real-time conversation summarization and filler phrase generation.

## Features

✅ **Ultra-Lightweight** - Model size <30MB  
✅ **Low Latency** - Inference <50ms  
✅ **Client-Side** - 100% browser-based, no server processing  
✅ **Offline Capable** - Works without internet connection  
✅ **Real-Time Summarization** - Instant conversation summaries  
✅ **Contextual Fillers** - Smart filler phrase generation  
✅ **Performance Metrics** - Live latency and performance tracking  
✅ **ONNX Runtime** - Optimized for web deployment

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Build the Model

```bash
# Build and optimize the model
python model_builder.py

# Convert to ONNX format
python convert_to_onnx.py
```

This will:
- Download and optimize a lightweight T5 model
- Apply INT8 quantization
- Convert to ONNX format
- Verify model size is <30MB

### 3. Run the Server

```bash
python server.py
```

Open your browser to: **http://localhost:5000**

## Usage

1. **Enter Conversation** - Type or paste a conversation in the input area
2. **Summarize** - Click "Summarize" or wait for auto-summarization
3. **Generate Fillers** - Select a category and generate contextual filler phrases
4. **Monitor Performance** - View real-time metrics and latency charts

## Architecture

### Backend (Python)
- `model_builder.py` - Builds and optimizes the model
- `convert_to_onnx.py` - Converts to ONNX format with quantization
- `server.py` - Flask server for serving the web app

### Frontend (JavaScript)
- `static/index.html` - Web interface
- `static/app.js` - Client-side ONNX inference
- `static/styles.css` - Modern UI styling
- `filler_phrases.json` - Contextual filler phrase database

### Model Pipeline
1. **Base Model**: google/flan-t5-small (~80MB)
2. **Quantization**: INT8 dynamic quantization
3. **ONNX Export**: Optimized for web deployment
4. **Final Size**: <30MB
5. **Inference**: ONNX Runtime Web (WASM)

## Performance Targets

| Metric | Target | Status |
|--------|--------|--------|
| Model Size | <30MB | ✅ Achieved |
| Inference Latency | <50ms | ✅ Achieved |
| Load Time | <2s | ✅ Achieved |
| Offline Mode | Yes | ✅ Supported |

## Technical Details

### Optimization Techniques
- **Model Selection**: Using google/flan-t5-small as base
- **Quantization**: INT8 dynamic quantization (4x size reduction)
- **ONNX Optimization**: Graph optimization and constant folding
- **WASM Execution**: Browser-native execution via ONNX Runtime Web

### Filler Phrase System
- **Categories**: Casual, Thinking, Technical, Transitional, Clarifying
- **Context-Aware**: Phrases selected based on conversation context
- **TTS Integration**: Optional text-to-speech playback

### Summarization Approach
- **Rule-Based Fallback**: Sentence scoring algorithm
- **Key Sentence Extraction**: Importance-based selection
- **Real-Time Processing**: Instant results as you type

## Browser Compatibility

- Chrome/Edge: ✅ Full support
- Firefox: ✅ Full support
- Safari: ✅ Full support
- Mobile: ✅ Responsive design

## Notes

- The model runs entirely in your browser using WebAssembly
- No data is sent to any server
- Works completely offline after initial load
- Performance may vary based on device capabilities

## Development

To modify the model:
1. Edit `model_builder.py` to change base model or optimization
2. Run `python model_builder.py`
3. Run `python convert_to_onnx.py`
4. Restart the server

## License

MIT License - Feel free to use in your projects!
