"""Evaluation module for scoring student responses"""
from typing import List, Dict, Tuple
from openai import OpenAI
from groq import Groq
import config
import json

class Evaluator:
    """Evaluates student responses on multiple criteria"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.groq_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None
        self.evaluations = []
        
    def evaluate_response(self, 
                         question: str, 
                         answer: str, 
                         context: Dict) -> Dict:
        """Evaluate a single response on all criteria"""
        
        evaluation_prompt = f"""Evaluate this student's answer to a technical interview question.

Question: {question}
Answer: {answer}

Project Context:
Topics: {', '.join(context.get('topics', []))}
Technologies: {', '.join(context.get('technologies', []))}

Rate the answer on these criteria (0-10 scale):
1. Technical Depth: How deep is their technical understanding?
2. Clarity: How clearly did they explain their answer?
3. Originality: How original or creative is their approach?
4. Understanding: How well do they understand the implementation?

Also provide:
- Strengths: What they did well
- Weaknesses: What could be improved
- Specific feedback: Concrete suggestions

Respond in JSON format:
{{
    "technical_depth": 0-10,
    "clarity": 0-10,
    "originality": 0-10,
    "understanding": 0-10,
    "strengths": ["strength1", "strength2", ...],
    "weaknesses": ["weakness1", "weakness2", ...],
    "feedback": "detailed feedback"
}}"""

        try:
            response = self._call_llm(evaluation_prompt)
            evaluation = json.loads(response)
            
            # Store evaluation
            self.evaluations.append({
                "question": question,
                "answer": answer,
                "scores": evaluation
            })
            
            return evaluation
            
        except Exception as e:
            print(f"⚠ Evaluation error: {e}")
            # Return default scores
            return {
                "technical_depth": 5,
                "clarity": 5,
                "originality": 5,
                "understanding": 5,
                "strengths": [],
                "weaknesses": [],
                "feedback": "Unable to evaluate at this time."
            }
            
    def calculate_final_score(self) -> Dict:
        """Calculate final weighted score and overall evaluation"""
        if not self.evaluations:
            return {
                "overall_score": 0,
                "category_scores": {},
                "grade": "N/A",
                "summary": "No responses evaluated."
            }
        
        # Calculate average scores for each criterion
        criteria = ["technical_depth", "clarity", "originality", "understanding"]
        avg_scores = {}
        
        for criterion in criteria:
            scores = [
                eval_data["scores"].get(criterion, 0)
                for eval_data in self.evaluations
            ]
            avg_scores[criterion] = sum(scores) / len(scores) if scores else 0
        
        # Calculate weighted overall score
        overall_score = sum(
            avg_scores[criterion] * config.EVALUATION_WEIGHTS[criterion]
            for criterion in criteria
        ) * 10  # Scale to 100
        
        # Determine grade
        grade = self._score_to_grade(overall_score)
        
        # Generate summary
        summary = self._generate_summary(avg_scores, overall_score)
        
        return {
            "overall_score": round(overall_score, 2),
            "category_scores": {k: round(v, 2) for k, v in avg_scores.items()},
            "grade": grade,
            "summary": summary,
            "total_questions": len(self.evaluations)
        }
        
    def get_detailed_feedback(self) -> List[Dict]:
        """Get detailed feedback for all responses"""
        feedback_list = []
        
        for i, eval_data in enumerate(self.evaluations, 1):
            feedback_list.append({
                "question_number": i,
                "question": eval_data["question"],
                "answer": eval_data["answer"],
                "scores": eval_data["scores"],
                "strengths": eval_data["scores"].get("strengths", []),
                "weaknesses": eval_data["scores"].get("weaknesses", []),
                "feedback": eval_data["scores"].get("feedback", "")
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
        if score >= 90:
            return "A+"
        elif score >= 85:
            return "A"
        elif score >= 80:
            return "A-"
        elif score >= 75:
            return "B+"
        elif score >= 70:
            return "B"
        elif score >= 65:
            return "B-"
        elif score >= 60:
            return "C+"
        elif score >= 55:
            return "C"
        elif score >= 50:
            return "C-"
        else:
            return "D"
            
    def _generate_summary(self, avg_scores: Dict, overall_score: float) -> str:
        """Generate a summary of the evaluation"""
        strengths = []
        weaknesses = []
        
        for criterion, score in avg_scores.items():
            if score >= 7.5:
                strengths.append(criterion.replace('_', ' ').title())
            elif score < 5.5:
                weaknesses.append(criterion.replace('_', ' ').title())
        
        summary = f"Overall Performance: {overall_score:.1f}/100\n\n"
        
        if strengths:
            summary += f"Strengths: {', '.join(strengths)}\n"
        if weaknesses:
            summary += f"Areas for Improvement: {', '.join(weaknesses)}\n"
        
        return summary
