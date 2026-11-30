import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import re
from time import sleep

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

client = Groq(api_key=GROQ_API_KEY)
model = "qwen/qwen3.8-27b" # needed a more capable mode

# tools
def get_product_price(product) -> int:
    match product:
        case 'iPhone 15 Pro':
            return 75000
        case 'iPhone 16 Pro':
            return 105000
        case 'iPhone 17 Pro':
            return 135000
        case 'iPhone 18 Pro':
            return 175000
        case _:
            return 0

def calculator(expression) -> int | float | str:
    try:
        return eval(expression)
    except:
        return 'Calculator Error'

tools = {
    "get_product_price": get_product_price,
    "calculator": calculator
}

# updatr tool instruction from 'CALL' to 'WRITE' as model doesn't have native tool it should call. we call our internal tools and return that tool call as assistant role message (memory) and result of that call as user response (observation)
system_prompt = f"""
#Role:
You are a shopping assistant.

#You have these tools:
1. get_product_price(product)
2. calculator(expression)

#Constraints:
You have following items in stock:
1. iPhone 15 Pro
2. iPhone 16 Pro
3. iPhone 17 Pro
4. iPhone 18 Pro

IMPORTANT:
You have NO function-calling tools. Never make a native tool call.
Write the Action as plain text in your reply.
Write tools exactly like these examples.
#Examples:
Action: get_product_price("iPhone 17")
Action: calculator("135000 - 50000")

Never write tools like these examples:
#Examples:
Action: get_product_price(product="iPhone 17")
Action: calculator(expression="135000 - 50000")

#Follow these rules:
1. Decide what you need to do next.
2. Call ONLY one tool at a time.
3. After writing an action, STOP immediately.
4. Never guess or invent a tool result.
5. Wait until you receive an observation.
6. Then decide your next action.
7. When the task is complete, give the final answer.

#Format:
Thought: What you need to do.
Action: tool_name(argument)

When finished:
Final Answer: Your answer.
"""

# user_prompt = f"""
# I have 100000 rupees and I can afford an additional EMI on 50000 rupees. Which iPhone should I buy?
# """

user_prompt = f"""
I have 150000 rupees. Which iPhone can I afford and how much money I'll be left with for each affordable option?
"""

def run_agent(prompt: str) -> None:
    system_message = {
        "role": "system",
        "content": system_prompt
    }
    user_message = {
        "role": "user",
        "content": prompt
    }
    messages = [system_message, user_message]

    for step in range(10):
        print("---------------------")
        print(f'STEP: {step}')
        print("---------------------")

        response = client.chat.completions.create(model=model, messages=messages)
        answer = response.choices[0].message.content
        print(answer)

        # Agent has finished
        if 'Final Answer' in answer:
            break

        # Find the Action
        match = re.search(
            r"Action:\s*(\w+)\((.*?)\)",
            answer
        )

        if match:
            tool_name = match.group(1)
            tool_input = match.group(2)
            tool_input = tool_input.strip()
            tool_input = tool_input.strip('"')

        # Run the tool
        if tool_name in tools:
            tool = tools[tool_name]
            observation = tool(tool_input)
        else:
            observation = "Tool not found"

        print('Observation: ', observation)

        # add LLM response to memory
        messages.append({
            "role": "assistant",
            "content": answer
        })
        # give tool result back to LLM
        messages.append({
            "role": "user",
            "content":
                "Observation: "
                + str(observation)
        })
        sleep(5)

run_agent(user_prompt)