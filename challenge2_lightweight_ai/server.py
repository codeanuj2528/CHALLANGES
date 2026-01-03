"""Flask server for serving the web demo"""
from flask import Flask, render_template, send_from_directory
from flask_cors import CORS
import os

app = Flask(__name__, 
            static_folder='static',
            template_folder='static')
CORS(app)

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/models/<path:filename>')
def serve_model(filename):
    """Serve model files"""
    models_dir = os.path.join(os.path.dirname(__file__), 'models')
    return send_from_directory(models_dir, filename)

@app.route('/filler_phrases.json')
def serve_filler_phrases():
    """Serve filler phrases"""
    return send_from_directory(os.path.dirname(__file__), 'filler_phrases.json')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files from root"""
    return send_from_directory(app.static_folder, filename)

if __name__ == '__main__':
    print("\n" + "="*70)
    print("  🌐 ULTRA-LIGHTWEIGHT AI WEB DEMO")
    print("  Starting server...")
    print("="*70 + "\n")
    print("  📍 Server running at: http://localhost:5000")
    print("  Press Ctrl+C to stop")
    print("\n" + "="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
