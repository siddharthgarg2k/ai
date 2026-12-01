import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")
client = Groq(api_key=GROQ_API_KEY)
model = "openai/gpt-oss-20b"

prompt = "Explain how internet works."
messages = [{"role": "user", "content": prompt}]
# normal response - non streamed
# response = client.chat.completions.create(model=model, messages=messages)

# streamed response
stream = client.chat.completions.create(model=model, messages=messages, stream=True)

for chunk in stream:
    content = chunk.choices[0].delta.content
    if content:
        print(content, end="", flush=True)