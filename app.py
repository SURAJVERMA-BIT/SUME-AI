import os
import sys

# Load .env from parent directory BEFORE importing modules that read API keys at module level
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))

from flask import Flask, render_template, request, jsonify
from resume_decision_maker import ResumeQueryRouter

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Load resumes once at startup
router = ResumeQueryRouter()

@app.route('/')
def index():
    return render_template('resume.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    query = (data.get('query') or '').strip()
    if not query:
        return jsonify({'error': 'Empty query'}), 400

    category = router.classify(query)

    if category == 'exit':
        return jsonify({'response': 'Session ended. Goodbye!', 'category': 'exit'})

    response = router.process_query_execution(query, category)
    if response is None:
        return jsonify({'error': 'Module failed to respond'}), 500

    return jsonify({'response': response, 'category': category})

@app.route('/status')
def status():
    return jsonify({
        'status': 'ready',
        'resumes_loaded': len(router.content_history) > 0
    })

if __name__ == '__main__':
    print("Starting Resume AI server at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
