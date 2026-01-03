"""Report generation module"""
import json
from datetime import datetime
from typing import Dict

class ReportGenerator:
    """Generates formatted interview reports"""
    
    def generate_html_report(self, report_data: Dict, output_file: str = "interview_report.html"):
        """Generate an HTML report with modern styling"""
        
        # Build HTML header
        html = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Interview Report</title>
<style>
body{font-family:Arial,sans-serif;background:linear-gradient(135deg,#667eea,#764ba2);padding:20px}
.container{max-width:1200px;margin:0 auto;background:white;border-radius:20px;padding:40px}
.header{text-align:center;color:#667eea;margin-bottom:30px}
.score-card{background:linear-gradient(135deg,#f093fb,#f5576c);color:white;padding:30px;border-radius:15px;text-align:center;margin-bottom:30px}
.score{font-size:3em;font-weight:bold}
.section{margin:30px 0}
.section h2{color:#667eea;border-bottom:2px solid #667eea;padding-bottom:10px}
.question-block{background:#f8f9fa;padding:20px;margin:15px 0;border-radius:10px;border-left:4px solid #764ba2}
</style></head><body><div class="container">"""
        
        # Add header
        html += f"""<div class="header"><h1>🎯 AI Interview Report</h1></div>
<div class="score-card"><h2>Overall Score</h2>
<div class="score">{report_data['final_score']['overall_score']}/100</div>
<p>Grade: {report_data['final_score']['grade']}</p></div>"""
        
        # Add category scores
        html += '<div class="section"><h2>Category Scores</h2><ul>'
        for criterion, score in report_data['final_score']['category_scores'].items():
            html += f'<li>{criterion.replace("_", " ").title()}: {score}/10</li>'
        html += '</ul></div>'
        
        # Add project summary
        html += f'<div class="section"><h2>Project Summary</h2><pre>{report_data["project_summary"]}</pre></div>'
        
        # Add feedback
        html += '<div class="section"><h2>Interview Feedback</h2>'
        for i, feedback in enumerate(report_data['detailed_feedback'], 1):
            html += f'''<div class="question-block">
<strong>Q{i}:</strong> {feedback["question"]}<br>
<strong>Answer:</strong> {feedback["answer"]}<br>
<strong>Scores:</strong> TD:{feedback["scores"].get("technical_depth","N/A")} 
C:{feedback["scores"].get("clarity","N/A")} 
O:{feedback["scores"].get("originality","N/A")} 
U:{feedback["scores"].get("understanding","N/A")}</div>'''
        
        html += f'</div><p style="text-align:center;color:#999">Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p></div></body></html>'
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)
        
        print(f"✓ HTML report: {output_file}")
        return output_file
        
    def generate_json_report(self, report_data: Dict, output_file: str = "interview_report.json"):
        """Generate JSON report"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2)
        print(f"✓ JSON report: {output_file}")
        return output_file
