"""Question generation module for adaptive interviewing"""
from typing import List, Dict, Optional
from openai import OpenAI
from groq import Groq
import config
import random

class QuestionGenerator:
    """Generates context-aware questions based on presentation content"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.groq_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None
        self.asked_questions = []
        
    def generate_initial_questions(self, content_analysis: Dict, num_questions: int = 3) -> List[str]:
        """Generate initial questions based on content analysis"""
        topics = content_analysis.get("topics", [])
        technologies = content_analysis.get("technologies", [])
        key_points = content_analysis.get("key_points", [])
        
        context = f"""Based on a presentation about:
Topics: {', '.join(topics)}
Technologies: {', '.join(technologies)}
Key Points: {', '.join(key_points)}

Generate {num_questions} insightful technical questions that would help evaluate:
1. Technical depth and understanding
2. Implementation details
3. Design decisions
4. Problem-solving approach

Make questions specific, technical, and open-ended. Avoid yes/no questions.
Return only the questions, one per line, numbered."""

        try:
            response = self._call_llm(context)
            questions = self._parse_questions(response)
            self.asked_questions.extend(questions)
            return questions
        except Exception as e:
            print(f"⚠ Question generation error: {e}")
            return self._get_fallback_questions(topics, technologies)
            
    def generate_follow_up(self, 
                          previous_question: str, 
                          student_answer: str, 
                          content_context: Dict) -> Optional[str]:
        """Generate a follow-up question based on the student's answer"""
        
        prompt = f"""You are interviewing a student about their project.

Previous Question: {previous_question}
Student's Answer: {student_answer}

Project Context:
Topics: {', '.join(content_context.get('topics', []))}
Technologies: {', '.join(content_context.get('technologies', []))}

Based on the student's answer, generate ONE insightful follow-up question that:
1. Probes deeper into their understanding
2. Asks about implementation details they mentioned
3. Explores edge cases or challenges
4. Tests their knowledge of underlying concepts

Return only the question, no numbering or extra text."""

        try:
            question = self._call_llm(prompt, temperature=0.7).strip()
            # Remove any numbering or prefixes
            question = question.lstrip('0123456789.-) ')
            self.asked_questions.append(question)
            return question
        except Exception as e:
            print(f"⚠ Follow-up generation error: {e}")
            return None
            
    def generate_clarification_question(self, unclear_point: str) -> str:
        """Generate a question to clarify an unclear point"""
        prompt = f"""The student mentioned: "{unclear_point}"

This needs clarification. Generate a polite question asking them to explain this more clearly.
Return only the question."""

        try:
            return self._call_llm(prompt, temperature=0.5).strip()
        except Exception as e:
            print(f"⚠ Clarification question error: {e}")
            return f"Could you please explain more about {unclear_point}?"
            
    def generate_deep_dive_question(self, topic: str, context: Dict) -> str:
        """Generate a deep technical question about a specific topic"""
        prompt = f"""Generate a deep technical question about {topic} in the context of:
{context}

The question should test advanced understanding and implementation knowledge.
Return only the question."""

        try:
            question = self._call_llm(prompt, temperature=0.6).strip()
            self.asked_questions.append(question)
            return question
        except Exception as e:
            print(f"⚠ Deep dive question error: {e}")
            return f"Can you explain the technical details of how you implemented {topic}?"
            
    def _call_llm(self, prompt: str, temperature: float = 0.7) -> str:
        """Call LLM for question generation"""
        try:
            if config.USE_GROQ_FOR_LLM and self.groq_client:
                response = self.groq_client.chat.completions.create(
                    model=config.GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert technical interviewer. Ask insightful, specific questions."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=temperature,
                    max_tokens=500
                )
                return response.choices[0].message.content
            else:
                response = self.openai_client.chat.completions.create(
                    model=config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert technical interviewer. Ask insightful, specific questions."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=temperature,
                    max_tokens=500
                )
                return response.choices[0].message.content
        except Exception as e:
            print(f"⚠ LLM error: {e}")
            if config.USE_GROQ_FOR_LLM:
                # Fallback to OpenAI
                response = self.openai_client.chat.completions.create(
                    model=config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert technical interviewer."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=temperature,
                    max_tokens=500
                )
                return response.choices[0].message.content
            raise
            
    def _parse_questions(self, response: str) -> List[str]:
        """Parse questions from LLM response"""
        lines = response.strip().split('\n')
        questions = []
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 10:  # Filter out empty or very short lines
                # Remove numbering
                line = line.lstrip('0123456789.-) ')
                if line.endswith('?'):
                    questions.append(line)
        
        return questions
        
    def _get_fallback_questions(self, topics: List[str], technologies: List[str]) -> List[str]:
        """Generate fallback questions if LLM fails"""
        questions = []
        
        if topics:
            questions.append(f"Can you explain the main technical challenges you faced with {topics[0]}?")
        if technologies:
            questions.append(f"Why did you choose {technologies[0]} for this project?")
        questions.append("How did you approach testing and validation?")
        
        return questions[:3]
        
    def get_asked_questions(self) -> List[str]:
        """Get all questions that have been asked"""
        return self.asked_questions.copy()
