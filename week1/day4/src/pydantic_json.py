import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from model.Ticket import Ticket
import json

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

client = Groq(api_key=GROQ_API_KEY)
model = "openai/gpt-oss-20b"

role="user"
complaint_text="Hi, my name is Siddharth. I recently bought Leaf's earphones from your store and left side of the earphone has stopped working. I would like to know if I can get a replacement for it. Please contact me at either my email or phone. My email is siddharth@example.com and my phone number is 123-456-7890. Thank you for your assistance."
message_complaint = {"role": role, "content": complaint_text}

schema = Ticket.model_json_schema()
response_format = {
    "type": "json_object",
}
system_prompt = f"""
Extract the information from the user complaint and give me a JSON output that matches the schema. The schema is as follows:
{schema}
"""
message_system = {"role": "system", "content": system_prompt}
# message_system = {"role": "system", "content": "fetch user and complaint information."}
messages = [message_system, message_complaint]
response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format
)
print(response)
print("**********************************************")
answer = response.choices[0].message.content
print(answer)
data_json = json.loads(answer)
ticket = Ticket(**data_json)
print(ticket.customerName)
print(ticket.productName)
print(ticket.issue)
print(ticket.customerEmail)
print(ticket.customerPhone)

