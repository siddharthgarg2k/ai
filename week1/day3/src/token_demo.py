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

prompt1="Hello." # finish reason stop
prompt2="Explain black holes in detail in under 500 words." # finish reason length - token cutoff in case of max token, less completion tokenas 500 word limit
prompt3="Explan time travel in detail in 1000 words." # finish reason length - token cutoff in case of max token, more completion token as 1000 words
prompts = [prompt1, prompt2, prompt3]

for prompt in prompts:
    message = {"role": "user", "content": prompt}
    messages = [message]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        # max_tokens=1000,
    )
    print("**********************************************")
    print(f"Prompt: {prompt}")
    print(f"Input Tokens: {response.usage.prompt_tokens}")
    print(f"Output Tokens: {response.usage.completion_tokens}")
    print(f"Total Tokens: {response.usage.total_tokens}")
    print(f"Finish Reason: {response.choices[0].finish_reason}")