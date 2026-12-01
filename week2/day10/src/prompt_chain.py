import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from time import sleep

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")
client = Groq(api_key=GROQ_API_KEY)
model = "openai/gpt-oss-20b"

JD="""
We are hiring a Backend Python Developer.

Requirements:
- Strong Python
- FastAPI or Django
- PostgreSQL
- Docker
- AWS
- REST APIs
- 2+ years of experience
"""

RESUME="""
Name: Rahul Sharma

Experience:
3 years as a Software Developer.

Skills:
Python, FastAPI, MySQL, Docker,
REST APIs, Git

Projects:
Built a food delivery backend using
FastAPI and MySQL.

Deployed applications using Docker.
"""

def ask_llm(system_prompt: str, user_prompt: str) -> str:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    response = client.chat.completions.create(model=model, messages=messages)
    answer = response.choices[0].message.content
    return answer

def resume_extract(resume_text: str) -> str:
    print("STEP 1: Extracting relevant information from the resume...")
    system_prompt = f"""
    You are a professional HR assistant. Extract the skills from the candidates resume provided.
    Only return the skills no other information. Do not invent any skillsby yourself.
    Output Format:
    Skills should be separated by commas. Just return comma separated skills do not return any other filler information
    """
    user_prompt = f"""
    Extract the skills from the following resume:
    {resume_text}
    """
    return ask_llm(system_prompt, user_prompt)

def job_description_extract(job_description: str) -> str:
    print("STEP 2: Extracting relevant information from the job description...")
    system_prompt = f"""
    You are a professional HR assistant. Extract the skills from the job description provided.
    Only return the skills no other information. Do not invent any skillsby yourself.
    Output Format:
    Skills should be separated by commas. Just return comma separated skills do not return any other filler information
    """
    user_prompt = f"""
    Extract the skills from the following job description:
    {job_description}
    """
    return ask_llm(system_prompt, user_prompt)

def match_skills(resume_skills: str, job_description_skills: str) -> str:
    print("STEP 3: Matching the skills from the resume and job description...")
    system_prompt = f"""
    You are a professional HR assistant. compare the skills of candidate and the skills required in the JD and produce a final score between
    1 and 100. also produce a short verdict whther the candidate is a good fit for the role.
    Output Format:
    Score: <score>
    Verdict: <verdict>
    """
    user_prompt = f"""
    Compare and match the skills
    JD:
    {job_description_skills}
    Candidate:
    {resume_skills}
    """
    return ask_llm(system_prompt, user_prompt)

candidate=resume_extract(RESUME)
print(candidate)
sleep(5)
jd=job_description_extract(JD)
print(jd)
sleep(5)
score=match_skills(candidate, jd)
print(score)