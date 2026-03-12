from flask import Flask, request, redirect, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import string
import random

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///urls.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    short_code = db.Column(db.String(10), unique=True, nullable=False)
    original_url = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    clicks = db.Column(db.Integer, default=0)

with app.app_context():
    db.create_all()

def generate_short_code():
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=6))

@app.route('/shorten', methods=['POST'])
def shorten_url():
    long_url = request.json.get('url')
    custom_code = request.json.get('custom_code')
    
    if not long_url:
        return jsonify({'error': 'URL required'}), 400
    
    if custom_code:
        if URL.query.filter_by(short_code=custom_code).first():
            return jsonify({'error': 'Custom code already exists'}), 400
        short_code = custom_code
    else:
        short_code = generate_short_code()
        while URL.query.filter_by(short_code=short_code).first():
            short_code = generate_short_code()
    
    new_url = URL(short_code=short_code, original_url=long_url)
    db.session.add(new_url)
    db.session.commit()
    
    short_url = f"{request.host_url}{short_code}"
    return jsonify({'short_url': short_url, 'code': short_code})

@app.route('/<short_code>')
def redirect_url(short_code):
    url_entry = URL.query.filter_by(short_code=short_code).first()
    if url_entry:
        url_entry.clicks += 1
        db.session.commit()
        return redirect(url_entry.original_url)
    return jsonify({'error': 'URL not found'}), 404

@app.route('/analytics')
def analytics():
    urls = URL.query.all()
    data = [{
        'short_code': url.short_code,
        'original_url': url.original_url,
        'clicks': url.clicks,
        'created_at': url.created_at.isoformat()
    } for url in urls]
    return jsonify(data)

@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>URL Shortener</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 20px;
            }
            .container {
                background: white;
                padding: 40px;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                max-width: 500px;
                width: 100%;
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
                font-size: 32px;
                text-align: center;
            }
            .subtitle {
                color: #666;
                text-align: center;
                margin-bottom: 30px;
                font-size: 14px;
            }
            .input-group {
                display: flex;
                gap: 10px;
                margin-bottom: 20px;
            }
            input {
                flex: 1;
                padding: 15px;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                font-size: 16px;
                transition: border 0.3s;
            }
            input:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                padding: 15px 30px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: transform 0.2s, box-shadow 0.2s;
            }
            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
            }
            button:active {
                transform: translateY(0);
            }
            #result {
                margin-top: 20px;
                padding: 20px;
                background: #f8f9fa;
                border-radius: 10px;
                display: none;
            }
            #result.show {
                display: block;
                animation: slideIn 0.3s ease;
            }
            @keyframes slideIn {
                from { opacity: 0; transform: translateY(-10px); }
                to { opacity: 1; transform: translateY(0); }
            }
            .result-label {
                color: #666;
                font-size: 12px;
                margin-bottom: 8px;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            .short-url {
                display: flex;
                align-items: center;
                gap: 10px;
                background: white;
                padding: 12px;
                border-radius: 8px;
                border: 2px solid #667eea;
            }
            .short-url a {
                flex: 1;
                color: #667eea;
                text-decoration: none;
                font-weight: 600;
                word-break: break-all;
            }
            .copy-btn {
                padding: 8px 16px;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                cursor: pointer;
                white-space: nowrap;
            }
            .copy-btn:hover {
                background: #5568d3;
            }
            .error {
                color: #e74c3c;
                margin-top: 10px;
                font-size: 14px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔗 URL Shortener</h1>
            <p class="subtitle">Make your links shorter and easier to share</p>
            <form id="form">
                <div class="input-group">
                    <input type="url" id="url" placeholder="Enter your long URL here..." required>
                    <button type="submit">Shorten</button>
                </div>
            </form>
            <div id="result">
                <div class="result-label">Your shortened URL</div>
                <div class="short-url">
                    <a id="shortLink" href="" target="_blank"></a>
                    <button class="copy-btn" onclick="copyUrl()">Copy</button>
                </div>
            </div>
            <div id="error" class="error"></div>
        </div>
        <script>
            async function copyUrl() {
                const link = document.getElementById('shortLink').href;
                await navigator.clipboard.writeText(link);
                const btn = event.target;
                btn.textContent = 'Copied!';
                setTimeout(() => btn.textContent = 'Copy', 2000);
            }
            
            document.getElementById('form').onsubmit = async (e) => {
                e.preventDefault();
                const url = document.getElementById('url').value;
                const errorDiv = document.getElementById('error');
                const resultDiv = document.getElementById('result');
                
                errorDiv.textContent = '';
                resultDiv.classList.remove('show');
                
                try {
                    const res = await fetch('/shorten', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({url})
                    });
                    const data = await res.json();
                    
                    if (data.error) {
                        errorDiv.textContent = data.error;
                    } else {
                        const link = document.getElementById('shortLink');
                        link.href = data.short_url;
                        link.textContent = data.short_url;
                        resultDiv.classList.add('show');
                    }
                } catch (err) {
                    errorDiv.textContent = 'Failed to shorten URL';
                }
            };
        </script>
    </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(debug=True)
