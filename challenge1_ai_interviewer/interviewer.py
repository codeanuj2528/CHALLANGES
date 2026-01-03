"""Main interviewer orchestration module"""
import time
import random
from typing import Optional, Dict, List
from screen_capture import ScreenCapture
from speech_processor import SpeechProcessor
from content_analyzer import ContentAnalyzer
from question_generator import QuestionGenerator
from evaluator import Evaluator
import config

class Interviewer:
    """Orchestrates the entire interview process"""
    
    def __init__(self):
        self.screen_capture = ScreenCapture()
        self.speech_processor = SpeechProcessor()
        self.content_analyzer = ContentAnalyzer()
        self.question_generator = QuestionGenerator()
        self.evaluator = Evaluator()
        
        self.current_question = None
        self.waiting_for_answer = False
        self.current_answer = ""
        self.conversation_history = []
        self.content_context = {}
        
    def start_interview(self, observation_time: int = 30):
        """Start the interview process"""
        print("\n" + "="*60)
        print("🎯 AI INTERVIEWER SYSTEM STARTED")
        print("="*60 + "\n")
        
        # Phase 1: Observation
        print(f"📊 Phase 1: Observing presentation ({observation_time}s)...")
        self.screen_capture.start_capture()
        time.sleep(observation_time)
        
        # Analyze captured content
        print("\n🔍 Analyzing presentation content...")
        captured_content = self.screen_capture.get_all_content()
        self.content_context = self.content_analyzer.analyze_screen_content(captured_content)
        
        print(f"\n✓ Identified Topics: {', '.join(self.content_context.get('topics', [])[:5])}")
        print(f"✓ Technologies: {', '.join(self.content_context.get('technologies', [])[:5])}")
        
        # Phase 2: Interactive Interview
        print(f"\n💬 Phase 2: Starting interactive interview...")
        self._conduct_interview()
        
        # Phase 3: Evaluation
        print(f"\n📝 Phase 3: Generating evaluation...")
        final_score = self.evaluator.calculate_final_score()
        
        # Stop capture
        self.screen_capture.stop_capture()
        
        return final_score
        
    def _conduct_interview(self):
        """Conduct the interactive interview"""
        # Generate initial questions
        initial_questions = self.question_generator.generate_initial_questions(
            self.content_context, 
            num_questions=3
        )
        
        questions_asked = 0
        
        # Ask initial questions
        for question in initial_questions:
            if questions_asked >= config.MAX_QUESTIONS:
                break
                
            self._ask_question(question)
            questions_asked += 1
            
            # Decide whether to ask follow-up
            if random.random() < config.FOLLOW_UP_PROBABILITY and questions_asked < config.MAX_QUESTIONS:
                follow_up = self.question_generator.generate_follow_up(
                    question,
                    self.current_answer,
                    self.content_context
                )
                if follow_up:
                    self._ask_question(follow_up)
                    questions_asked += 1
        
        # Continue with adaptive questions based on recent screen content
        while questions_asked < config.MIN_QUESTIONS:
            # Get recent content
            recent_content = self.screen_capture.get_recent_content(seconds=20)
            if recent_content:
                recent_analysis = self.content_analyzer.analyze_screen_content(recent_content)
                topics = recent_analysis.get('topics', [])
                
                if topics:
                    question = self.question_generator.generate_deep_dive_question(
                        topics[0],
                        recent_analysis
                    )
                    self._ask_question(question)
                    questions_asked += 1
            else:
                break
                
    def _ask_question(self, question: str):
        """Ask a question and get the answer"""
        print(f"\n❓ Interviewer: {question}")
        
        self.current_question = question
        self.current_answer = ""
        
        # Get answer via speech
        print("🎤 Listening for your answer (speak for 15 seconds)...")
        answer = self.speech_processor.transcribe_once(duration=15)
        
        if answer:
            self.current_answer = answer
            print(f"💭 Student: {answer}")
            
            # Evaluate the response
            evaluation = self.evaluator.evaluate_response(
                question,
                answer,
                self.content_context
            )
            
            # Store in conversation history
            self.conversation_history.append({
                "question": question,
                "answer": answer,
                "evaluation": evaluation
            })
            
            # Also analyze the speech
            speech_analysis = self.content_analyzer.analyze_speech(answer)
            print(f"   [Clarity Score: {speech_analysis.get('clarity_score', 'N/A')}/10]")
        else:
            print("⚠ No answer detected. Moving to next question.")
            self.current_answer = "[No response]"
            
    def get_conversation_history(self) -> List[Dict]:
        """Get the full conversation history"""
        return self.conversation_history.copy()
        
    def generate_report(self) -> Dict:
        """Generate comprehensive interview report"""
        final_score = self.evaluator.calculate_final_score()
        detailed_feedback = self.evaluator.get_detailed_feedback()
        project_summary = self.content_analyzer.get_project_summary()
        
        report = {
            "project_summary": project_summary,
            "final_score": final_score,
            "detailed_feedback": detailed_feedback,
            "conversation_history": self.conversation_history,
            "questions_asked": self.question_generator.get_asked_questions()
        }
        
        return report
