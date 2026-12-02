
import requests

url = "http://localhost:11434/api/chat"

payload = {
    "model": "mistral:latest",
    "messages": [
        {
            "role": "user",
            "content": "Explain RAG in exactly two simple sentences."
        }
    ],
    "stream": False
}

response = requests.post(url, json=payload, timeout=120)

print("Status:", response.status_code)

result = response.json()
print("\nMistral Response:")
print(result["message"]["content"])
