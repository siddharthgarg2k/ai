import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

client = Groq(api_key=GROQ_API_KEY)
model = "openai/gpt-oss-20b"

role="user"
prompt="Do you know about Steph Curry and Leonel Messi?"
message1 = {"role": role, "content": prompt}
messages = [message1]
response = client.chat.completions.create(
    model=model,
    messages=messages,
)
print(response)
print("**********************************************")
answer1 = response.choices[0].message.content
print(answer1)