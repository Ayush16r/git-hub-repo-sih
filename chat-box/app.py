from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import aiml
import os

# -------------------------------
# Flask App Setup
# -------------------------------
app = Flask(__name__, template_folder="templates")
CORS(app)

# -------------------------------
# MongoDB Setup
# -------------------------------
MONGO_URI = os.environ.get("MONGO_URI")
if not MONGO_URI:
    raise Exception("❌ MONGO_URI environment variable not set!")

client = MongoClient(MONGO_URI)
db = client.get_database(os.environ.get("DB_NAME", "mydb"))
symptom_collection = db.get_collection(os.environ.get("COLL", "symptoms"))

# -------------------------------
# AIML Kernel Setup
# -------------------------------
AIML_FILE = "symptoms.aiml"
kernel = aiml.Kernel()
if os.path.exists(AIML_FILE):
    kernel.learn(AIML_FILE)

# -------------------------------
# Routes
# -------------------------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ping")
def ping():
    return jsonify({"status": "✅ API is running"})

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message", "").lower().strip()
    replies = []

    # Search symptoms from MongoDB
    for doc in symptom_collection.find():
        symptom = doc["symptom"].lower()
        if symptom in user_input:
            replies.append(
                f"🩺 **Symptom:** {symptom.title()}\n"
                f"🔍 **Possible Conditions:** {doc.get('conditions', 'N/A')}\n"
                f"⚠️ **Severity:** {doc.get('severity', 'Unknown')}\n"
                f"ℹ️ **Explanation:** {doc.get('explanation', 'No explanation available.')}\n"
                f"💊 **Common Treatment:** {doc.get('common_treatment', 'No treatment info available.')}"
            )

    # Reply with matched symptoms or AIML fallback
    if replies:
        reply = "\n\n".join(replies)
    else:
        aiml_response = kernel.respond(user_input.upper())
        reply = aiml_response if aiml_response else "🤖 I’m not sure. Please consult a doctor."

    return jsonify({"reply": reply})

# -------------------------------
# Run the App (Render-compatible)
# -------------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
