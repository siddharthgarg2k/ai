import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

client = Groq(api_key=GROQ_API_KEY)
model = "openai/gpt-oss-20b"

def llm_answer(prompt: str) -> str:
    message = {
        "role": "user",
        "content": prompt
    }
    messages = [message]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
    )
    answer = response.choices[0].message.content
    return answer

bad_prompt = f"""
This is a user complaint:
My marriage broke.
Classify this.
"""

good_prompt = f"""
#Role:
You are a support assistant of an electronics product company.

#Task:
You have to classify the user complaint into a category.

#Constraints:
You have to classify the user complaint into one of the following categories:
1. Hardware Issue
2. Software Issue
3. Customer Service Issue
4. Delivery Issue
5. Return Issue

#Output Format:
You have to output in the following format:
Complaint Category Name: <category_name>

#Examples:
For instance if user complains that he wants return a device, its category is Return Issue.

#Fallback:
If a user complains about the unrelated topic which doesn't suit the given categories, then the answer should be Other.

This is a user complaint:
'My marriage broke.'
Classify this.
"""

print(f"Bad prompt answer: {llm_answer(bad_prompt)}")
print(f"Good prompt answer: {llm_answer(good_prompt)}")