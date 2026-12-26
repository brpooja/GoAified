
import ollama

print("Connecting to GoAified's local AI model...")

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "user",
            "content": "You are an HR and IT Helpdesk Assistant. Introduce yourself and explain how you can help employees."
        }
    ]
)

print("\nQwen Response:")
print(response["message"]["content"])
