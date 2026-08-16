import os
import time
from flask import Flask, request, jsonify, render_template_string
from google import genai

app = Flask(__name__)

# ==============================
# GEMINI API
# ==============================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY नहीं मिली।")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.6-flash"


# ==============================
# SCHOOL INFORMATION
# ==============================

try:
    with open("school_info.txt", "r", encoding="utf-8") as file:
        SCHOOL_INFO = file.read()
except FileNotFoundError:
    SCHOOL_INFO = "School information उपलब्ध नहीं है।"


# ==============================
# WEB PAGE
# ==============================

HTML = """
<!DOCTYPE html>
<html lang="hi">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>School AI Assistant</title>

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #eef2ff;
}

.header {
    background: #1e3a8a;
    color: white;
    text-align: center;
    padding: 18px;
}

.header h2 {
    margin: 0;
}

.header p {
    margin: 6px 0 0;
}

.container {
    max-width: 700px;
    margin: auto;
    padding: 12px;
}

.chatbox {
    background: white;
    height: 65vh;
    min-height: 400px;
    overflow-y: auto;
    padding: 15px;
    border-radius: 16px;
    box-shadow: 0 4px 15px rgba(0,0,0,.12);
}

.message {
    padding: 12px;
    margin: 10px 0;
    border-radius: 14px;
    line-height: 1.6;
}

.user {
    background: #dbeafe;
    text-align: right;
}

.ai {
    background: #f1f5f9;
}

.controls {
    display: flex;
    gap: 7px;
    margin-top: 12px;
}

input {
    flex: 1;
    padding: 14px;
    border: 1px solid #ccc;
    border-radius: 12px;
    font-size: 16px;
}

button {
    border: 0;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 18px;
}

.send {
    background: #1e3a8a;
    color: white;
}

.mic {
    background: #dc2626;
    color: white;
}

.clear {
    margin-top: 10px;
    width: 100%;
    background: #e5e7eb;
}

.status {
    text-align: center;
    margin-top: 10px;
    color: #555;
}

</style>

</head>

<body>

<div class="header">

<h2>🏫 School AI Assistant</h2>

<p>विद्यालय से संबंधित जानकारी पूछें</p>

</div>


<div class="container">

<div id="chatbox" class="chatbox">

<div class="message ai">

🤖 नमस्ते!

मैं आपके विद्यालय का AI Assistant हूँ।

आप लिखकर या 🎤 बोलकर सवाल पूछ सकते हैं।

</div>

</div>


<div class="controls">

<input
id="question"
type="text"
placeholder="सवाल लिखें..."
autocomplete="off"
>

<button
class="mic"
onclick="startVoice()">

🎤

</button>

<button
class="send"
onclick="askAI()">

➤

</button>

</div>


<div id="status" class="status"></div>


<button
class="clear"
onclick="clearChat()">

🗑️ Chat साफ करें

</button>

</div>


<script>

function addMessage(text, type) {

    const box = document.getElementById("chatbox");

    const div = document.createElement("div");

    div.className = "message " + type;

    div.innerText = text;

    box.appendChild(div);

    box.scrollTop = box.scrollHeight;
}


async function askAI() {

    const input = document.getElementById("question");

    const question = input.value.trim();

    if (!question) {
        return;
    }

    addMessage("👤 " + question, "user");

    input.value = "";

    document.getElementById("status").innerText =
        "🤖 जवाब तैयार हो रहा है...";

    try {

        const response = await fetch("/ask", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        const data = await response.json();

        addMessage("🤖 " + data.answer, "ai");

        speak(data.answer);

    }

    catch (error) {

        addMessage(
            "❌ Server से संपर्क नहीं हो पाया।",
            "ai"
        );

    }

    document.getElementById("status").innerText = "";
}


document
.getElementById("question")
.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        askAI();
    }

});


function startVoice() {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {

        alert(
            "Voice recognition के लिए Chrome browser इस्तेमाल करें।"
        );

        return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "hi-IN";

    recognition.continuous = false;

    recognition.interimResults = false;

    document.getElementById("status").innerText =
        "🎤 बोलिए...";

    recognition.start();

    recognition.onresult = function(event) {

        const text =
            event.results[0][0].transcript;

        document.getElementById("question").value = text;

        askAI();

    };

    recognition.onerror = function() {

        document.getElementById("status").innerText =
            "❌ आवाज समझ में नहीं आई।";

    };

    recognition.onend = function() {

        document.getElementById("status").innerText = "";

    };

}


function speak(text) {

    if (!window.speechSynthesis) {
        return;
    }

    window.speechSynthesis.cancel();

    const speech =
        new SpeechSynthesisUtterance(text);

    speech.lang = "hi-IN";

    speech.rate = 0.9;

    speech.pitch = 1;

    window.speechSynthesis.speak(speech);

}


function clearChat() {

    document.getElementById("chatbox").innerHTML =

    `<div class="message ai">
        🤖 Chat साफ कर दिया गया है।
    </div>`;

}

</script>

</body>

</html>
"""


# ==============================
# HOME
# ==============================

@app.route("/")
def home():
    return render_template_string(HTML)


# ==============================
# ASK GEMINI
# ==============================

@app.route("/ask", methods=["POST"])
def ask():

    data = request.get_json(silent=True) or {}

    question = data.get("question", "").strip()

    if not question:

        return jsonify({
            "answer": "कृपया कोई सवाल पूछें।"
        })


    prompt = f"""
आप एक School Information AI Assistant हैं।

नीचे मेरे विद्यालय की official information दी गई है।

केवल इसी जानकारी के आधार पर उत्तर दें।

अपनी तरफ से कोई नाम, शिक्षक, संख्या या तथ्य न बनाएं।

अगर जानकारी उपलब्ध नहीं है तो कहें:

"यह जानकारी अभी School Information में उपलब्ध नहीं है।"

उत्तर सरल हिंदी में दें।

================ SCHOOL INFORMATION ================

{SCHOOL_INFO}

================ USER QUESTION ================

{question}
"""


    # ==========================
    # GEMINI REQUEST
    # ==========================

    for attempt in range(3):

        try:

            response = client.interactions.create(
                model=MODEL,
                input=prompt
            )

            answer = response.output_text

            return jsonify({
                "answer": answer
            })


        except Exception as e:

            error = str(e)

            print("\nGemini Error:")
            print(error)


            if "429" in error:

                if attempt < 2:

                    time.sleep(5 * (attempt + 1))

                    continue

                return jsonify({
                    "answer":
                    "अभी Gemini की free quota सीमा पूरी हो गई है। "
                    "कुछ समय बाद फिर कोशिश करें।"
                })


            return jsonify({
                "answer":
                "Gemini से जवाब प्राप्त नहीं हो पाया। "
                "कृपया कुछ देर बाद फिर कोशिश करें।"
            })


# ==============================
# RUN
# ==============================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
