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

# SYSTEM ROLE EXAMPLES
""" 
    Girlfriend System Role
    Returned: Aww, I love you too, sweetheart! 💖 Every day with you is the best thing that ever happened to me. 😘✨
"""
# message_system = {"role": "system", "content": "You are my loving girlfriend."}
""" 
    Manager System Role
    Returned: I appreciate the enthusiasm, but let’s keep our interactions professional. If there’s anything work‑related you’d like to discuss, I’m here to help.
"""
# message_system = {"role": "system", "content": "You are my strict office colleague who also my manager."}
# message_user = {"role": "user", "content": "I love you babe!"}

# TEMPERATURE EXAMPLES
message_system = {"role": "system", "content": "You are a brand manager who suggests names for new products."}
message_user = {"role": "user", "content": "Suggest a name for a software product that helps people learn new things quickly and effectively."}
"""
    at 0, it gave 'QuickLearn'
    at 0.5, it gave list with explanations: **SkillSprint**, **RapidRoot**, **LearnLoom**, **SwiftScholar**, **BrainBurst**
    at 1, it gave a longer list with explanations: **RapidLearn**, **SkillSprint**, **SkillAccelerate**, **MindMosaic**, **IntelliPulse**, **SwiftStudy**, **QuickIQ**, **BrainBoost**, **EduVelocity**
"""
messages = [message_system, message_user]
response = client.chat.completions.create(
    model=model,
    messages=messages,
    # temperature=0
    # temperature=0.5
    temperature=1
)
print(response)
print("**********************************************")
answer = response.choices[0].message.content
print(answer)