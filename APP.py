"""
Ultra‑simple Flask chatbot with inline JavaScript.
If something doesn't work, the debug panel will show the error.
"""

import logging
import random
from datetime import datetime
from flask import Flask, session, request, jsonify

# Import llama‑cpp if available
try:
    from llama_cpp import Llama
    LLAMA_AVAILABLE = True
except ImportError:
    LLAMA_AVAILABLE = False
    print("llama-cpp-python not installed – using mock responses.")

app = Flask(__name__)
app.secret_key = "simple-key"

MODEL_PATH = r"C:\Users\lokes\.gemini\antigravity\scratch\lesson_generator\models\Meta-Llama-3-8B-Instruct-Q4_K_M.gguf"

# Load university data
try:
    with open("data.txt", "r", encoding="utf-8") as f:
        UNIVERSITY_DATA = f.read()
    print("University data loaded.")
except:
    UNIVERSITY_DATA = "No data."

# Load LLM
llm = None
if LLAMA_AVAILABLE:
    try:
        llm = Llama(model_path=MODEL_PATH, n_ctx=2048, verbose=False)
        print("LLM loaded.")
    except Exception as e:
        print(f"LLM load failed: {e}")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
interaction_log = []

def format_response(text, channel="web"):
    return f"📱 {text}" if channel=="mobile" else f"💬 {text}" if channel=="whatsapp" else text

def log_interaction(user_msg, bot_resp, channel):
    interaction_log.append({
        "timestamp": datetime.now().isoformat(),
        "user": user_msg,
        "bot": bot_resp,
        "channel": channel
    })

def build_prompt(user_msg, history):
    system = f"You are a UoK chatbot. Use this data:\n{UNIVERSITY_DATA}\nBe concise."
    messages = [{"role": "system", "content": system}] + history + [{"role": "user", "content": user_msg}]
    prompt = ""
    for m in messages:
        if m["role"]=="system":
            prompt += f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n{m['content']}<|eot_id|>"
        elif m["role"]=="user":
            prompt += f"<|start_header_id|>user<|end_header_id|>\n\n{m['content']}<|eot_id|>"
        elif m["role"]=="assistant":
            prompt += f"<|start_header_id|>assistant<|end_header_id|>\n\n{m['content']}<|eot_id|>"
    prompt += "<|start_header_id|>assistant<|end_header_id|>\n\n"
    return prompt

def mock_response(user_msg):
    u = user_msg.lower()
    if "cs sem 5" in u: return "CS SEM 5 exam: 2026-05-15"
    if "it courses" in u: return "IT: Networking, Cybersecurity, Cloud, DB"
    if "spring break" in u: return "Spring break: 2026-03-10 to 03-17"
    if "library" in u: return "Library: Mon-Fri 8am-10pm, Sat-Sun 10am-6pm"
    if "cs advisor" in u: return "CS advisor: cs.advisor@uok.edu"
    if "me sem 6" in u: return "ME SEM 6 exam: 2026-05-21"
    if "holidays 2026" in u: return "Holidays: Jan 1, Jan 19, Feb 16, May 25, Jul 3, Sep 7, Nov 26-27"
    return "I'm not sure – please email advisor@uok.edu."

@app.route("/")
def index():
    return """<!DOCTYPE html>
<html>
<head>
    <title>UoK Chatbot</title>
    <meta charset="UTF-8">
    <style>
        body { background: #f0f2f5; font-family: sans-serif; padding: 20px; }
        .chatbox { max-width: 700px; margin: 0 auto; background: white; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); overflow: hidden; }
        .header { background: #075e54; color: white; padding: 20px; text-align: center; }
        .faq-bar { background: #e9f0e9; padding: 10px 20px; border-bottom: 1px solid #c0d0c0; }
        .faq-bar h4 { margin: 0 0 10px 0; font-size: 16px; color: #075e54; }
        .faq-buttons { display: flex; flex-wrap: wrap; gap: 8px; }
        .faq-button { background: white; border: 1px solid #075e54; border-radius: 30px; padding: 8px 15px; font-size: 13px; cursor: pointer; color: #075e54; }
        .faq-button:hover { background: #075e54; color: white; }
        .channel { padding: 10px 20px; background: white; border-bottom: 1px solid #ddd; }
        .messages { height: 300px; overflow-y: auto; padding: 20px; background: #e5ddd5; }
        .message { margin: 10px 0; display: flex; }
        .user { justify-content: flex-end; }
        .bot { justify-content: flex-start; }
        .bubble { max-width: 70%; padding: 10px 15px; border-radius: 20px; }
        .user .bubble { background: #dcf8c6; border-bottom-right-radius: 5px; }
        .bot .bubble { background: white; border-bottom-left-radius: 5px; }
        .footer { padding: 15px; background: #f0f0f0; display: flex; gap: 10px; }
        .footer input { flex: 1; padding: 10px; border: 1px solid #ccc; border-radius: 30px; }
        .footer button { padding: 10px 20px; background: #075e54; color: white; border: none; border-radius: 30px; cursor: pointer; }
        .debug { margin-top: 20px; background: #1e1e2f; color: #ffaa00; padding: 10px; border-radius: 5px; height: 100px; overflow-y: auto; font-family: monospace; font-size: 12px; }
    </style>
</head>
<body>
    <div class="chatbox">
        <div class="header"><h2>🏫 UoK Exam Chatbot</h2></div>

        <div class="faq-bar">
            <h4>❓ FAQ</h4>
            <div class="faq-buttons">
                <button class="faq-button" onclick="sendMessage('When is the CS SEM 5 exam?')">CS SEM 5</button>
                <button class="faq-button" onclick="sendMessage('What courses in IT?')">IT courses</button>
                <button class="faq-button" onclick="sendMessage('When is spring break?')">Spring break</button>
                <button class="faq-button" onclick="sendMessage('Library hours')">Library</button>
                <button class="faq-button" onclick="sendMessage('CS advisor contact')">CS advisor</button>
                <button class="faq-button" onclick="sendMessage('ME SEM 6 exam')">ME SEM 6</button>
                <button class="faq-button" onclick="sendMessage('Holidays 2026')">Holidays</button>
            </div>
        </div>

        <div class="channel">
            <label>Channel:</label>
            <select id="channel">
                <option value="web">Web</option>
                <option value="mobile">Mobile</option>
                <option value="whatsapp">WhatsApp</option>
            </select>
        </div>

        <div class="messages" id="messages">
            <div class="message bot"><div class="bubble">Hello! Ask me about exams, courses, etc.</div></div>
        </div>

        <div class="footer">
            <input type="text" id="messageInput" placeholder="Type your question..." onkeypress="if(event.key==='Enter') sendFromInput()">
            <button onclick="sendFromInput()">Send</button>
            <button onclick="clearChat()">Clear</button>
        </div>
    </div>

    <div style="max-width:700px; margin:20px auto;">
        <button onclick="viewLogs()">View Logs (Console)</button>
        <button onclick="getAnalytics()">Analytics (Console)</button>
        <div class="debug" id="debug">[Debug] Ready.</div>
    </div>

    <script>
        // ---- Debug logging ----
        function debugLog(msg) {
            const d = document.getElementById('debug');
            if (d) d.innerHTML += '<br>' + '[' + new Date().toLocaleTimeString() + '] ' + msg;
        }

        // ---- Append message to chat ----
        function appendMessage(text, sender) {
            const msgs = document.getElementById('messages');
            if (!msgs) return debugLog('Messages div not found');
            const div = document.createElement('div');
            div.className = 'message ' + sender;
            div.innerHTML = '<div class="bubble">' + text.replace(/</g, '&lt;') + '</div>';
            msgs.appendChild(div);
            msgs.scrollTop = msgs.scrollHeight;
        }

        // ---- Core send function ----
        async function sendMessage(message) {
            if (!message || message.trim() === '') {
                debugLog('Empty message ignored');
                return;
            }
            const channel = document.getElementById('channel').value;
            appendMessage(message, 'user');
            debugLog('User (' + channel + '): ' + message);

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message: message, channel: channel})
                });
                if (!res.ok) throw new Error('HTTP ' + res.status);
                const data = await res.json();
                appendMessage(data.response, 'bot');
                debugLog('Bot: ' + data.response);
            } catch (err) {
                debugLog('ERROR: ' + err.message);
                appendMessage('⚠️ Server error – see debug panel.', 'bot');
            }
        }

        // ---- Send from input field ----
        function sendFromInput() {
            const input = document.getElementById('messageInput');
            if (!input) return debugLog('Input not found');
            const msg = input.value.trim();
            if (msg) {
                sendMessage(msg);
                input.value = '';
            } else {
                debugLog('Input empty');
            }
        }

        // ---- Clear chat ----
        function clearChat() {
            const msgs = document.getElementById('messages');
            if (msgs) {
                msgs.innerHTML = '<div class="message bot"><div class="bubble">Hello! Ask me about exams, courses, etc.</div></div>';
            }
            debugLog('Chat cleared');
        }

        // ---- View logs ----
        async function viewLogs() {
            try {
                const res = await fetch('/logs');
                const logs = await res.json();
                console.log('Chat Logs:', logs);
                alert('Logs printed to console (F12).');
            } catch (err) {
                debugLog('Failed to fetch logs: ' + err.message);
            }
        }

        // ---- Analytics ----
        async function getAnalytics() {
            try {
                const res = await fetch('/analytics');
                const data = await res.json();
                console.log('Analytics:', data);
                alert('Analytics printed to console.');
            } catch (err) {
                debugLog('Failed analytics: ' + err.message);
            }
        }

        debugLog('JavaScript loaded. Click buttons to test.');
    </script>
</body>
</html>"""

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_msg = data.get("message", "").strip()
    channel = data.get("channel", "web")
    if not user_msg:
        return jsonify({"response": "Empty message."})

    # Use LLM if available
    if llm is not None:
        try:
            if "history" not in session:
                session["history"] = []
            prompt = build_prompt(user_msg, session["history"])
            output = llm(prompt, max_tokens=256, temperature=0.7, stop=["<|eot_id|>", "<|end_of_text|>"])
            bot_response = output["choices"][0]["text"].strip()
            session["history"].append({"role": "user", "content": user_msg})
            session["history"].append({"role": "assistant", "content": bot_response})
            if len(session["history"]) > 12:
                session["history"] = session["history"][-12:]
        except Exception as e:
            logger.error(f"LLM error: {e}")
            bot_response = "LLM error, try again."
    else:
        bot_response = mock_response(user_msg)

    formatted = format_response(bot_response, channel)
    log_interaction(user_msg, formatted, channel)
    return jsonify({"response": formatted})

@app.route("/logs", methods=["GET"])
def get_logs():
    return jsonify(interaction_log)

@app.route("/analytics", methods=["GET"])
def analytics():
    sample = random.sample(interaction_log, min(5, len(interaction_log))) if interaction_log else []
    suggestions = ["Add more data", "Improve prompts"]
    return jsonify({"sample": sample, "suggestions": suggestions})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)