from ollama import chat

response = chat(
    model="llama3.2",
    messages=[
        {
            "role": "user",
            "content": "Explain Information Systems in simple English."
        }
    ]
)

print(response.message.content)