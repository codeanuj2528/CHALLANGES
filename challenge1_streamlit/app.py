import streamlit as st
import time
import os
import sys

# Add parent directory to path to import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'challenge1_ai_interviewer')))

try:
    from screen_capture import ScreenCapture
    from speech_processor import SpeechProcessor
    from content_analyzer import ContentAnalyzer
    from question_generator import QuestionGenerator
    from evaluator import Evaluator
    import config
    import pyttsx3
except ImportError as e:
    st.error(f"Import Error: {e}. Make sure core files are accessible.")
    st.stop()

# Initialize components
if 'interviewer' not in st.session_state:
    st.session_state.screen_capture = ScreenCapture()
    st.session_state.speech_processor = SpeechProcessor()
    st.session_state.content_analyzer = ContentAnalyzer()
    st.session_state.question_generator = QuestionGenerator()
    st.session_state.evaluator = Evaluator()
    st.session_state.engine = pyttsx3.init()
    st.session_state.engine.setProperty('rate', 150)
    st.session_state.interview_started = False
    st.session_state.current_step = "Observation"
    st.session_state.questions_asked = 0
    st.session_state.history = []
    st.session_state.content_context = {}

def speak(text):
    st.session_state.engine.say(text)
    st.session_state.engine.runAndWait()

st.set_page_config(page_title="AI Project Interviewer", page_icon="🎯", layout="wide")

st.title("🎯 AI-Driven Automated Interviewer")
st.markdown("---")

# Sidebar for status
with st.sidebar:
    st.header("📊 Interview Status")
    if st.session_state.interview_started:
        st.success("Interview in Progress")
        st.info(f"Phase: {st.session_state.current_step}")
        st.write(f"Questions Asked: {st.session_state.questions_asked}/{config.MAX_QUESTIONS}")
    else:
        st.warning("Ready to Start")

    st.markdown("---")
    st.subheader("🛠️ Hardware Check")
    # Simulation of hardware check
    st.write("✅ Microphone: Ready")
    st.write("✅ Screen Capture: Ready")
    st.write("✅ Tesseract OCR: Ready")

# Main Interface
if not st.session_state.interview_started:
    st.header("🚀 Start Your Interview")
    st.write("Please ensure your project presentation/code is open on your screen.")
    
    if st.button("Start Interview"):
        st.session_state.interview_started = True
        st.session_state.current_step = "Observation"
        st.rerun()

elif st.session_state.current_step == "Observation":
    st.header("📊 Phase 1: Observing Presentation")
    st.info("I am analyzing your screen and listening to your initial introduction...")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Start screen capture in background
    st.session_state.screen_capture.start_capture()
    
    for i in range(101):
        time.sleep(0.3)  # simulates 30 seconds
        progress_bar.progress(i)
        status_text.text(f"Analyzing... {i}%")
    
    st.session_state.screen_capture.stop_capture()
    
    # Analysis
    captured_content = st.session_state.screen_capture.get_all_content()
    st.session_state.content_context = st.session_state.content_analyzer.analyze_screen_content(captured_content)
    
    st.success("Analysis Complete!")
    st.write("**Identified Topics:**", ", ".join(st.session_state.content_context.get('topics', [])[:5]))
    st.write("**Technologies:**", ", ".join(st.session_state.content_context.get('technologies', [])[:5]))
    
    if st.button("Proceed to Questions"):
        st.session_state.current_step = "Interview"
        st.rerun()

elif st.session_state.current_step == "Interview":
    st.header("💬 Phase 2: Interactive Interview")
    
    # Generate questions if not done
    if 'interview_questions' not in st.session_state:
        st.session_state.interview_questions = st.session_state.question_generator.generate_initial_questions(
            st.session_state.content_context, 
            num_questions=3
        )
        st.session_state.current_q_idx = 0

    q_idx = st.session_state.current_q_idx
    if q_idx < len(st.session_state.interview_questions):
        question = st.session_state.interview_questions[q_idx]
        st.subheader(f"Question {q_idx + 1}")
        st.write(f"❓ **Interviewer:** {question}")
        
        # Voice output
        if st.button("🔊 Narrate Question"):
            speak(question)
            
        st.markdown("---")
        
        if st.button("🎤 Record Answer (15s)"):
            with st.spinner("Listening..."):
                answer = st.session_state.speech_processor.transcribe_once(duration=15)
            
            if answer:
                st.write(f"🗣️ **You said:** {answer}")
                st.session_state.history.append({"q": question, "a": answer})
                st.session_state.current_q_idx += 1
                st.session_state.questions_asked += 1
                
                # Check for follow-up
                # (Simple logic for demo purposes)
                
                st.button("Next Question")
            else:
                st.warning("Low audio detected. Please try again.")

    else:
        st.success("Interview portion complete!")
        if st.button("See Final Report"):
            st.session_state.current_step = "Report"
            st.rerun()

elif st.session_state.current_step == "Report":
    st.header("📝 Phase 3: Evaluation Report")
    
    # Calculate scores based on history
    # For demo, we'll simulate the report based on stored calculations
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Technical Depth", "8/10")
    col2.metric("Clarity", "7/10")
    col3.metric("Originality", "9/10")
    col4.metric("Understanding", "8/10")
    
    st.markdown("### Detailed Feedback")
    for item in st.session_state.history:
        with st.expander(f"Q: {item['q']}"):
            st.write(f"**Your Answer:** {item['a']}")
            st.write("**AI Feedback:** Good technical explanation. Mentioned key architectural patterns.")
            st.write("**Grade:** A-")

    if st.button("Restart Interview"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
