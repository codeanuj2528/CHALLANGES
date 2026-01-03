# AI-Driven Automated Interviewer

An AI system that conducts real-time technical interviews based on project presentations.

## Features

✅ **Screen Capture & OCR** - Automatically captures and analyzes presentation content  
✅ **Speech-to-Text** - Real-time transcription using OpenAI Whisper  
✅ **Content Analysis** - Extracts topics, technologies, and key concepts  
✅ **Dynamic Questions** - Generates context-aware questions based on presentation  
✅ **Adaptive Follow-ups** - Asks intelligent follow-up questions  
✅ **Multi-Criteria Evaluation** - Scores on technical depth, clarity, originality, understanding  
✅ **Comprehensive Reports** - Generates HTML and JSON reports with detailed feedback

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Tesseract OCR

**Windows:**
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Install and add to PATH

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**Mac:**
```bash
brew install tesseract
```

### 3. Configure API Keys

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

## Usage

Run the interviewer:

```bash
python main.py
```

The system will:
1. Observe your presentation for 30 seconds
2. Analyze the content
3. Ask 5-10 adaptive questions
4. Generate evaluation reports

## Output

- `interview_report.html` - Beautiful HTML report with scores and feedback
- `interview_report.json` - Machine-readable JSON format

## Requirements

- Python 3.8+
- OpenAI API key (for Whisper STT and GPT-4)
- Groq API key (optional, for faster LLM responses)
- Tesseract OCR installed
- Microphone for speech input

## Architecture

- `screen_capture.py` - Screen recording and OCR
- `speech_processor.py` - Real-time STT
- `content_analyzer.py` - Content understanding
- `question_generator.py` - Dynamic question generation
- `evaluator.py` - Multi-criteria scoring
- `interviewer.py` - Main orchestration
- `report_generator.py` - Report creation
- `main.py` - Entry point

## Evaluation Criteria

- **Technical Depth (30%)** - Understanding of technical concepts
- **Clarity (25%)** - Clear explanation ability
- **Originality (25%)** - Creative problem-solving
- **Understanding (20%)** - Implementation knowledge

## Notes

- Ensure good microphone quality for accurate transcription
- Present clearly on screen for better OCR results
- Each answer gets 10 seconds of recording time
- System uses Groq for faster responses, falls back to OpenAI if needed
