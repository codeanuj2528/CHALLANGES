"""Configuration management for AI Interviewer"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Model Configuration
USE_GROQ_FOR_LLM = os.getenv("USE_GROQ_FOR_LLM", "true").lower() == "true"
GROQ_MODEL = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")

# Screen Capture Settings
SCREEN_CAPTURE_INTERVAL = 3  # seconds
OCR_CONFIDENCE_THRESHOLD = 60

# Audio Settings
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_DURATION = 3  # seconds for audio chunks

# Evaluation Criteria Weights
EVALUATION_WEIGHTS = {
    "technical_depth": 0.30,
    "clarity": 0.25,
    "originality": 0.25,
    "understanding": 0.20
}

# Interview Settings
MAX_QUESTIONS = 10
MIN_QUESTIONS = 5
FOLLOW_UP_PROBABILITY = 0.6
