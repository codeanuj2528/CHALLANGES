"""Module for evaluating student responses based on multi-criteria scoring"""
import json
from typing import List, Dict, Optional
from openai import OpenAI
from groq import Groq
import config

class Evaluator:
    """Evaluates student responses based on multiple predefined criteria"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.groq_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None
        self.evaluations = []
        
    def evaluate_response(self, question: str, answer: str, context: Dict) -> Dict:
        """Evaluate a single response against criteria"""
        prompt = f"""
        Question: {question}
        Student Answer: {answer}
        Project Context: {json.dumps(context)}
        
        Evaluate this response based on the following criteria (score 1-10):
        1. Technical Depth (detail and accuracy)
        2. Clarity of Explanation
        3. Originality/Innovation
        4. Understanding of Implementation
        
        Respond ONLY with a JSON object:
        {{
            "scores": {{
                "technical_depth": 8,
                "clarity": 7,
                "originality": 8,
                "understanding": 9
            }},
            "feedback": "Detailed feedback string here",
            "strengths": ["strength1", "strength2"],
            "weaknesses": ["weakness1"]
        }}
        """
        
        try:
            response_text = self._call_llm(prompt)
            evaluation = json.loads(response_text)
            self.evaluations.append(evaluation)
            return evaluation
        except Exception as e:
            print(f"⚠ Evaluation error: {e}")
            return {
                "scores": {"technical_depth": 5, "clarity": 5, "originality": 5, "understanding": 5},
                "feedback": "Could not generate automated evaluation.",
                "strengths": [],
                "weaknesses": []
            }
            
    def calculate_final_score(self) -> Dict:
        """Calculate the average score across all questions and criteria"""
        if not self.evaluations:
            return {"overall_score": 0, "grade": "N/A", "category_scores": {}}
            
        avg_scores = {
            "technical_depth": 0,
            "clarity": 0,
            "originality": 0,
            "understanding": 0
        }
        
        num_evals = len(self.evaluations)
        
        for eval_item in self.evaluations:
            scores = eval_item.get("scores", {})
            for key in avg_scores:
                avg_scores[key] += scores.get(key, 5)
                
        for key in avg_scores:
            avg_scores[key] /= num_evals
            
        # Weighted overall score
        weights = config.EVALUATION_WEIGHTS
        overall_score = sum(avg_scores[k] * weights[k] for k in avg_scores) * 10
        
        return {
            "overall_score": round(overall_score, 2),
            "grade": self._score_to_grade(overall_score),
            "category_scores": {k: round(v, 2) for k, v in avg_scores.items()}
        }
        
    def get_detailed_feedback(self) -> List[Dict]:
        """Consolidate feedback from all evaluations"""
        feedback_list = []
        for i, eval_item in enumerate(self.evaluations):
            feedback_list.append({
                "question_num": i + 1,
                "feedback": eval_item.get("feedback", ""),
                "strengths": eval_item.get("strengths", []),
                "weaknesses": eval_item.get("weaknesses", [])
            })
        return feedback_list
        
    def _call_llm(self, prompt: str, temperature: float = 0.3) -> str:
        """Call LLM for evaluation with robust JSON handling"""
        try:
            if config.USE_GROQ_FOR_LLM and self.groq_client:
                response = self.groq_client.chat.completions.create(
                    model=config.GROQ_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an expert technical evaluator. Always respond with a valid JSON object. Do not include any explanation or markdown formatting."},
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
                        {"role": "system", "content": "You are an expert technical evaluator. Always respond with valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=temperature,
                    max_tokens=1000
                )
                return response.choices[0].message.content
        except Exception as e:
            print(f"⚠ LLM error: {e}")
            if config.USE_GROQ_FOR_LLM:
                try:
                    response = self.openai_client.chat.completions.create(
                        model=config.OPENAI_MODEL,
                        messages=[
                            {"role": "system", "content": "You are an expert technical evaluator. Always respond with valid JSON."},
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

    def _score_to_grade(self, score: float) -> str:
        """Convert numerical score to letter grade"""
        if score >= 95: return "A+"
        if score >= 90: return "A"
        if score >= 85: return "B+"
        if score >= 80: return "B"
        if score >= 70: return "C"
        return "D"
