import shutil
import os

src = "../challenge1_ai_interviewer"
dst = "."

files = [
    "config.py", "screen_capture.py", "speech_processor.py", 
    "content_analyzer.py", "question_generator.py", "evaluator.py", 
    "report_generator.py", ".env", "requirements.txt"
]

for f in files:
    src_path = os.path.join(src, f)
    dst_path = os.path.join(dst, f)
    if os.path.exists(src_path):
        shutil.copy2(src_path, dst_path)
        print(f"Copied: {f}")
    else:
        print(f"Not found: {f}")
