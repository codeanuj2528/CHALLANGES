"""Content analysis module for extracted screen and speech data"""
import json
from typing import List, Dict, Optional
from openai import OpenAI
from groq import Groq
import config

class ContentAnalyzer:
    """Analyzes presentation content to extract key information"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.groq_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None
        self.last_analysis = {}
        
    def analyze_screen_content(self, screen_data: List[Dict]) -> Dict:
        """Analyze extracted text from screen captures"""
        if not screen_data:
            return {"topics": [], "technologies": [], "key_points": []}
            
        combined_text = "\n".join([item["text"] for item in screen_data[-5:]])
        
        prompt = f"""
        Analyze the following text extracted from presentation screenshots and extract:
        1. Main topics being discussed
        2. Technologies mentioned (frameworks, languages, tools)
        3. Key points or feature descriptions
        
        Respond ONLY with a JSON object in this format:
        {{
            "topics": ["topic1", "topic2"],
            "technologies": ["tech1", "tech2"],
            "key_points": ["point1", "point2"]
        }}
        
        Text:
        {combined_text}
        """
        
        try:
            response_text = self._call_llm(prompt)
            analysis = json.loads(response_text)
            self.last_analysis = analysis
            return analysis
        except Exception as e:
            print(f"⚠ Content analysis error: {e}")
            return {"topics": [], "technologies": [], "key_points": []}
            
    def analyze_speech(self, speech_text: str) -> Dict:
        """Analyze transcribed speech for sentiment and depth"""
        if not speech_text:
            return {"technical_depth": 0, "clarity_score": 0}
            
        prompt = f"""
        Analyze the following student response for an interview:
        "{speech_text}"
        
        Rate the response on a scale of 1-10 for:
        1. Technical Depth (detail-oriented and accurate)
        2. Clarity of Explanation
        
        Respond ONLY with a JSON object:
        {{
            "technical_depth": 8,
            "clarity_score": 7,
            "brief_feedback": "Short feedback here"
        }}
        """
        
        try:
            response_text = self._call_llm(prompt)
            return json.loads(response_text)
        except Exception as e:
            print(f"⚠ Speech analysis error: {e}")
            return {"technical_depth": 5, "clarity_score": 5}
            
    def get_project_summary(self) -> str:
        """Generate a project summary based on all collected data"""
        if not self.last_analysis:
            return "Project summary not available."
            
        topics = ", ".join(self.last_analysis.get("topics", []))
        tech = ", ".join(self.last_analysis.get("technologies", []))
        
        return f"This project focuses on {topics} using {tech}."
        
    def _call_llm(self, prompt: str, temperature: float = 0.3) -> str:
        """Call LLM (Groq or OpenAI) for analysis with robust JSON handling"""
        try:
            if config.USE_GROQ_FOR_LLM and self.groq_client:
                response = self.groq_client.chat.completions.create(
                    model=config.GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert technical analyzer. Always respond with a valid JSON object. Do not include any explanation or markdown formatting."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=temperature,
                    max_tokens=1000
                )
                content = response.choices[0].message.content
                return self._extract_json(content)
            else:
                response = self.openai_client.chat.completions.create(
                    model=config.OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert technical analyzer. Always respond with valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=temperature,
                    max_tokens=1000
                )
                return response.choices[0].message.content
                
        except Exception as e:
            print(f"⚠ LLM call error: {e}")
            # Fallback to OpenAI if Groq fails
            if config.USE_GROQ_FOR_LLM:
                try:
                    response = self.openai_client.chat.completions.create(
                        model=config.OPENAI_MODEL,
                        messages=[
                            {"role": "system", "content": "You are an expert technical analyzer. Always respond with valid JSON."},
                            {"role": "user", "content": prompt}
                        ],
                        response_format={"type": "json_object"},
                        temperature=temperature,
                        max_tokens=1000
                    )
                    return response.choices[0].message.content
                except Exception as e2:
                    print(f"⚠ OpenAI fallback error: {e2}")
            return "{}"

    def _extract_json(self, content: str) -> str:
        """Extract JSON from potential markdown or conversational text"""
        content = content.strip()
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        
        # Find the first { and last }
        start = content.find('{')
        end = content.rfind('}')
        if start != -1 and end != -1:
            return content[start:end+1]
        return content
