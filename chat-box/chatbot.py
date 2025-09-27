import aiml, os

AIML_FILE = "symptoms.aiml"
kernel = aiml.Kernel()

if os.path.exists(AIML_FILE):
    kernel.learn(AIML_FILE)

print("🤖 Symptom Bot (type 'quit' to exit)")

while True:
    msg = input("You: ").strip()
    if msg.lower() == "quit":
        break
    reply = kernel.respond(msg.upper())
    if not reply:
        reply = "🤖 I’m not sure. Please consult a doctor."
    print("Bot:", reply)