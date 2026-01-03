"""Content analysis module for understanding presentation material"""
from typing import List, Dict, Optional
from openai import OpenAI
from groq import Groq
import config

class ContentAnalyzer:
    """Analyzes presentation content to extract key topics and technical details"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.groq_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None
        self.analyzed_content = []
        
    def analyze_screen_content(self, content_items: List[Dict]) -> Dict:
        """Analyze screen content to extract key information"""
        if not content_items:
            return {"topics": [], "technologies": [], "key_points": []}
        
        # Combine all text content
        combined_text = "\n\n".join([
            f"[{item['type'].upper()}]\n{item['text']}"
            for item in content_items
        ])
        
        # Analyze using LLM
        analysis_prompt = f"""Analyze this presentation content and extract:
1. Main topics being discussed
2. Technologies/frameworks mentioned
3. Key technical concepts
4. Code patterns or algorithms shown
5. Architecture or design patterns

Content:
{combined_text[:4000]}  # Limit to avoid token limits

Respond in JSON format:
{{
    "topics": ["topic1", "topic2", ...],
    "technologies": ["tech1", "tech2", ...],
    "key_points": ["point1", "point2", ...],
    "code_patterns": ["pattern1", "pattern2", ...],
    "architecture": "brief description"
}}"""

        try:
            analysis = self._call_llm(analysis_prompt)
            
            # Parse JSON response
            import json
            result = json.loads(analysis)
            
            self.analyzed_content.append(result)
            return result
            
        except Exception as e:
            print(f"⚠ Content analysis error: {e}")
            return {"topics": [], "technologies": [], "key_points": []}
            
    def analyze_speech(self, transcription: str) -> Dict:
        """Analyze speech transcription for understanding and clarity"""
        analysis_prompt = f"""Analyze this presentation speech for:
1. Main points being explained
2. Technical depth demonstrated
3. Clarity of explanation
4. Confidence level

Speech:
{transcription}

Respond in JSON format:
{{
    "main_points": ["point1", "point2", ...],
    "technical_terms": ["term1", "term2", ...],
    "clarity_score": 0-10,
    "confidence_indicators": ["indicator1", ...]
}}"""

        try:
            analysis = self._call_llm(analysis_prompt)
            import json
            return json.loads(analysis)
        except Exception as e:
            print(f"⚠ Speech analysis error: {e}")
            return {"main_points": [], "technical_terms": [], "clarity_score": 5}
            
    def get_project_summary(self) -> str:
        """Generate a summary of the entire project based on all analyzed content"""
        if not self.analyzed_content:
            return "No content analyzed yet."
        
        # Combine all analyzed content
        all_topics = []
        all_technologies = []
        all_key_points = []
        
        for analysis in self.analyzed_content:
            all_topics.extend(analysis.get("topics", []))
            all_technologies.extend(analysis.get("technologies", []))
            all_key_points.extend(analysis.get("key_points", []))
        
        # Remove duplicates
        all_topics = list(set(all_topics))
        all_technologies = list(set(all_technologies))
        all_key_points = list(set(all_key_points))
        
        summary = f"""Project Summary:
Topics: {', '.join(all_topics[:10])}
Technologies: {', '.join(all_technologies[:10])}
Key Points: {', '.join(all_key_points[:10])}"""
        
        return summary
        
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

