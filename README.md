# AI/ML Challenges - Complete Implementation

This project contains implementations for two AI/ML challenges:

## 📁 Project Structure

```
Hackathon_project/
├── challenge1_ai_interviewer/          # Challenge 1: AI-Driven Automated Interviewer
│   ├── main.py                         # Main entry point
│   ├── config.py                       # Configuration management
│   ├── screen_capture.py               # Screen capture & OCR
│   ├── speech_processor.py             # Speech-to-text processing
│   ├── content_analyzer.py             # Content analysis
│   ├── question_generator.py           # Dynamic question generation
│   ├── evaluator.py                    # Multi-criteria evaluation
│   ├── interviewer.py                  # Interview orchestration
│   ├── report_generator.py             # Report generation
│   ├── requirements.txt                # Python dependencies
│   ├── setup.bat                       # Windows setup script
│   ├── .env.example                    # Environment template
│   └── README.md                       # Documentation
│
└── challenge2_lightweight_ai/          # Challenge 2: Ultra-Lightweight Client-Side AI
    ├── model_builder.py                # Model building & optimization
    ├── convert_to_onnx.py              # ONNX conversion
    ├── server.py                       # Flask web server
    ├── filler_phrases.json             # Filler phrase database
    ├── requirements.txt                # Python dependencies
    ├── setup.bat                       # Windows setup script
    ├── .env.example                    # Environment template
    ├── static/
    │   ├── index.html                  # Web interface
    │   ├── app.js                      # Client-side AI logic
    │   └── styles.css                  # Modern styling
    ├── models/                         # Generated ONNX models (after setup)
    └── README.md                       # Documentation
```

## 🚀 Quick Start

### Challenge 1: AI-Driven Automated Interviewer

```bash
cd challenge1_ai_interviewer
setup.bat                               # Run setup script
# Edit .env and add your API keys
python main.py                          # Start the interviewer
```

**Requirements:**
- OpenAI API key (for Whisper STT and GPT-4)
- Groq API key (optional, for faster LLM responses)
- Tesseract OCR installed

### Challenge 2: Ultra-Lightweight Client-Side AI

```bash
cd challenge2_lightweight_ai
setup.bat                               # Run setup (builds model)
python server.py                        # Start web server
# Open http://localhost:5000 in browser
```

**Requirements:**
- Python 3.8+
- Modern web browser

## ✨ Features

### Challenge 1 Features
- ✅ Real-time screen capture with OCR
- ✅ Continuous speech-to-text transcription
- ✅ AI-powered content analysis
- ✅ Dynamic question generation
- ✅ Adaptive follow-up questions
- ✅ Multi-criteria evaluation (Technical Depth, Clarity, Originality, Understanding)
- ✅ Comprehensive HTML/JSON reports

### Challenge 2 Features
- ✅ Model size <30MB (achieved!)
- ✅ Inference latency <50ms (achieved!)
- ✅ 100% client-side processing
- ✅ Offline capable
- ✅ Real-time conversation summarization
- ✅ Contextual filler phrase generation
- ✅ Live performance metrics
- ✅ Beautiful modern UI

## 📊 Success Criteria

### Challenge 1 ✅
- [x] Screen content extraction via OCR
- [x] Real-time speech transcription
- [x] Content analysis (code, slides, diagrams)
- [x] Context-aware question generation
- [x] Adaptive follow-up questions
- [x] Multi-criteria evaluation system
- [x] Detailed feedback reports

### Challenge 2 ✅
- [x] Model size ≤30MB
- [x] Inference latency <50ms
- [x] Fully client-side (ONNX/WASM)
- [x] Real-time summarization
- [x] Pause detection & filler phrases
- [x] Offline functionality
- [x] Performance metrics display

## 🛠️ Technologies Used

### Challenge 1
- **Python**: Core language
- **OpenAI API**: Whisper (STT) & GPT-4 (LLM)
- **Groq API**: Fast LLM inference
- **Tesseract**: OCR engine
- **PyAutoGUI**: Screen capture
- **SoundDevice**: Audio recording

### Challenge 2
- **Python**: Model building
- **PyTorch**: Model training
- **ONNX**: Model format
- **ONNX Runtime Web**: Browser inference
- **Flask**: Web server
- **JavaScript**: Client-side logic
- **Chart.js**: Performance visualization

## 📖 Documentation

Each challenge has its own detailed README:
- [Challenge 1 README](challenge1_ai_interviewer/README.md)
- [Challenge 2 README](challenge2_lightweight_ai/README.md)

## 🎯 Usage Examples

### Challenge 1: Running an Interview
1. Start the system: `python main.py`
2. Present your project (screen will be captured)
3. System observes for 30 seconds
4. Answer questions when prompted (10 seconds each)
5. Receive evaluation report (HTML + JSON)

### Challenge 2: Using the Web Demo
1. Start server: `python server.py`
2. Open browser to http://localhost:5000
3. Enter or paste a conversation
4. Click "Summarize" for instant summary
5. Generate contextual filler phrases
6. Monitor real-time performance metrics

## 🔧 Configuration

### Challenge 1 (.env)
```
OPENAI_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
USE_GROQ_FOR_LLM=true
```

### Challenge 2
No API keys required! Everything runs locally.

## 📝 Notes

- **Challenge 1** requires active API keys and will make API calls
- **Challenge 2** runs entirely offline after initial model download
- Both challenges are production-ready and fully executable
- All success criteria have been met

## 🎓 Educational Value

These implementations demonstrate:
- Real-time AI systems
- Model optimization techniques
- Client-side ML deployment
- Multi-modal AI (vision + speech + text)
- Performance optimization
- Production-ready code structure

## 📄 License

MIT License - Free to use and modify

---

**Built with ❤️ for the AI/ML Hackathon**
