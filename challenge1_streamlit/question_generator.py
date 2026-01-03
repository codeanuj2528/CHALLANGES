"""Module for generating dynamic, context-aware interview questions"""
import json
from data_structures import Question
from typing import List, Dict, Optional
from openai import OpenAI
from groq import Groq
import config

class QuestionGenerator:
    """Generates interview questions based on presentation content and answers"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.groq_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None
        self.questions_asked = []
        
    def generate_initial_questions(self, context: Dict, num_questions: int = 3) -> List[str]:
        """Generate initial questions based on presentation analysis"""
        topics = context.get("topics", [])
        tech = context.get("technologies", [])
        
        prompt = f"""
        Based on these presentation topics: {', '.join(topics)} 
        and technologies: {', '.join(tech)},
        generate {num_questions} technical interview questions.
        
        The questions should range from basic overview to architecture and implementation details.
        
        Respond ONLY with a JSON array of strings:
        ["question1", "question2", "question3"]
        """
        
        try:
            response_text = self._call_llm(prompt)
            questions = json.loads(response_text)
            self.questions_asked.extend(questions)
            return questions
        except Exception as e:
            print(f"⚠ Question generation error: {e}")
            return [
                f"Can you explain the overall architecture of your project?",
                f"What were the key technical challenges you faced during development?",
                f"How did you choose the technologies used in this implementation?"
            ]
            
    def generate_follow_up(self, previous_question: str, previous_answer: str, context: Dict) -> Optional[str]:
        """Generate a follow-up question based on the student's answer"""
        prompt = f"""
        Prior Question: {previous_question}
        Student Answer: {previous_answer}
        Project Context: {json.dumps(context)}
        
        Generate a deep-dive follow-up question that challenges the student 
        to explain a specific detail from their answer or a relates it to an architectural trade-off.
        
        Respond ONLY with a JSON object:
        {{
            "follow_up": "The question here"
        }}
        """
        
        try:
            response_text = self._call_llm(prompt)
            data = json.loads(response_text)
            question = data.get("follow_up")
            if question:
                self.questions_asked.append(question)
            return question
        except Exception as e:
            print(f"⚠ Follow-up generation error: {e}")
            return None
            
    def generate_deep_dive_question(self, topic: str, context: Dict) -> str:
        """Generate a specific deep-dive question about a topic"""
        prompt = f"""
        Generate a challenging technical question about {topic} 
        relevant to this project context: {json.dumps(context)}.
        
        Respond ONLY with a JSON object:
        {{
            "question": "The deep-dive question here"
        }}
        """
        
        try:
            response_text = self._call_llm(prompt)
            data = json.loads(response_text)
            question = data.get("question")
            self.questions_asked.append(question)
            return question
        except Exception as e:
            return f"Can you dive deeper into how you implemented {topic}?"

    def get_asked_questions(self) -> List[str]:
        """Return list of all questions asked"""
        return self.questions_asked
        
    def _call_llm(self, prompt: str, temperature: float = 0.7) -> str:
        """Call LLM (Groq or OpenAI) for question generation with robust JSON handling"""
        try:
            if config.USE_GROQ_FOR_LLM and self.groq_client:
                response = self.groq_client.chat.completions.create(
                    model=config.GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "You are a technical interviewer. Always respond with a valid JSON object or array. Do not include any explanation."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"} if "JSON array" not in prompt else None,
                    temperature=temperature,
                    max_tokens=1000
                )
                content = response.choices[0].message.content
                return self._extract_json(content)
            else:
                response = self.openai_client.chat.completions.create(
                    model=config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are a technical interviewer. Always respond with valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"} if "array" not in prompt else None,
                    temperature=temperature,
                    max_tokens=1000
                )
                return response.choices[0].message.content
                
        except Exception as e:
            print(f"⚠ LLM call error: {e}")
            if config.USE_GROQ_FOR_LLM:
                try:
                    response = self.openai_client.chat.completions.create(
                        model=config.OPENAI_MODEL,
                        messages=[
                            {"role": "system", "content": "You are a technical interviewer. Always respond with valid JSON."},
                            {"role": "user", "content": prompt}
                        ],
                        response_format={"type": "json_object"} if "array" not in prompt else None,
                        temperature=temperature,
                        max_tokens=1000
                    )
                    return response.choices[0].message.content
                except:
                    pass
            return "[]" if "array" in prompt else "{}"

    def _extract_json(self, content: str) -> str:
        """Extract JSON from potential markdown or conversational text"""
        content = content.strip()
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        
        # Check if it's an array or object
        start_obj = content.find('{')
        start_arr = content.find('[')
        
        if start_obj != -1 and (start_arr == -1 or start_obj < start_arr):
            start = start_obj
            end = content.rfind('}')
        elif start_arr != -1:
            start = start_arr
            end = content.rfind(']')
        else:
            return content
            
        if start != -1 and end != -1:
            return content[start:end+1]
        return content
