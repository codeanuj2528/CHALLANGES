import shutil
import os

# Full absolute paths to avoid any ambiguity
src_dir = r"C:\Users\shiva\OneDrive\Desktop\Hackathon_project\challenge1_ai_interviewer"
dst_dir = r"C:\Users\shiva\OneDrive\Desktop\Hackathon_project\challenge1_streamlit"

files_to_copy = [
    "config.py",
    "screen_capture.py",
    "speech_processor.py",
    "content_analyzer.py",
    "question_generator.py",
    "evaluator.py",
    "report_generator.py",
    ".env",
    "requirements.txt"
]

print(f"Starting copy from {src_dir} to {dst_dir}...")

for filename in files_to_copy:
    src_path = os.path.join(src_dir, filename)
    dst_path = os.path.join(dst_dir, filename)
    
    if os.path.exists(src_path):
        try:
            shutil.copy2(src_path, dst_path)
            print(f"✅ Successfully copied: {filename}")
        except Exception as e:
            print(f"❌ Error copying {filename}: {e}")
    else:
        print(f"❓ Source file not found: {src_path}")

print("Copy process finished.")
