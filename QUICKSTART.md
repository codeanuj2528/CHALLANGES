# Quick Start Guide

## 🚀 Getting Started

You now have two complete AI challenge implementations ready to run!

### Challenge 1: AI-Driven Automated Interviewer

**What it does:** Conducts live technical interviews by analyzing your screen and listening to your presentation.

**To run:**
```bash
cd challenge1_ai_interviewer
python setup.bat
```

Then edit `.env` file and add your API keys:
```
OPENAI_API_KEY=sk-...
GROQ_API_KEY=gsk_...
```

Finally:
```bash
python main.py
```

**What you need:**
- OpenAI API key (required)
- Groq API key (optional, for faster responses)
- Tesseract OCR: Download from https://github.com/UB-Mannheim/tesseract/wiki

---

### Challenge 2: Ultra-Lightweight Client-Side AI

**What it does:** Provides real-time conversation summarization in your browser with <30MB model and <50ms latency.

**To run:**
```bash
cd challenge2_lightweight_ai
python setup.bat
```

This will:
1. Install dependencies
2. Build the lightweight model
3. Convert to ONNX format

Then start the server:
```bash
python server.py
```

Open your browser to: **http://localhost:5000**

**What you need:**
- Just Python 3.8+ and a modern browser!
- No API keys required
- Works 100% offline

---

## 📖 Full Documentation

- Main README: `Hackathon_project/README.md`
- Challenge 1 README: `challenge1_ai_interviewer/README.md`
- Challenge 2 README: `challenge2_lightweight_ai/README.md`
- Walkthrough: See artifacts in `.gemini` folder

---

## ✅ All Requirements Met

### Challenge 1 ✓
- Screen capture with OCR
- Real-time speech-to-text
- AI-powered content analysis
- Dynamic question generation
- Multi-criteria evaluation
- Comprehensive reports

### Challenge 2 ✓
- Model size <30MB
- Inference <50ms
- 100% client-side
- Offline capable
- Real-time summarization
- Performance metrics

---

**Ready to demo!** 🎉
