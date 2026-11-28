import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from utils.resume_parser import read_pdf
from model.Model import MatchResult, Experience, JobDescription, Resume
import json
import time

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")
client = Groq(api_key=GROQ_API_KEY)
model = "openai/gpt-oss-20b"

# schemas
job_description_schema = JobDescription.model_json_schema()
experience_schema = Experience.model_json_schema()
resume_schema = Resume.model_json_schema()
match_result_schema = MatchResult.model_json_schema()

response_format = {
    "type" : "json_object"
}

def parse_job_description() -> JobDescription:
    # job description to run resumes against (replace this different JDs as needed)
    job_description = f"""
    Description
    Do you want to solve real customer problems through innovative technology? Do you enjoy working on scalable services in a collaborative team environment? Do you want to see your code directly impact millions of customers worldwide?
    At Amazon, we hire the best minds in technology to innovate and build on behalf of our customers. Customer obsession is part of our company DNA, which has made us one of the world's most beloved brands.
    Our Software Development Engineers (SDEs) use modern technology to solve complex problems while seeing their work's impact first-hand. The challenges SDEs solve at Amazon are meaningful and influence millions of customers, sellers, and products globally. We seek individuals passionate about creating new products, features, and services while managing ambiguity in an environment where development cycles are measured in weeks, not years.
    At Amazon, we believe in ownership at every level. As an SDE-I, you'll own the entire lifecycle of your code - from design through deployment and ongoing operations. This ownership mindset, combined with our commitment to operational excellence, ensures we deliver the highest quality solutions for our customers.
    We're looking for curious minds who think big and want to define tomorrow's technology. At Amazon, you'll grow into the high-impact engineer you know you can be, supported by a culture of learning and mentorship. Every day brings exciting new challenges and opportunities for personal growth.
    Key job responsibilities
    • Collaborate and communicate effectively with experienced cross-disciplinary Amazonians to design, build, and operate innovative products and services that delight our customers, while participating in technical discussions to drive solutions forward.
    • Design and develop scalable solutions using cloud-native architectures and microservices in a large distributed computing environment.
    • Participate in code reviews and contribute to technical documentation.
    • Build and maintain resilient distributed systems that are scalable, fault-tolerant, and cost-effective.
    • Leverage and contribute to the development of GenAI and AI-powered tools to enhance development productivity while staying current with emerging technologies.
    • Write clean, maintainable code following best practices and design patterns.
    • Work in an agile environment practicing CI/CD principles while participating in operational responsibilities including on-call duties.
    • Demonstrate operational excellence through monitoring, troubleshooting, and resolving production issues.
    Basic Qualifications
    - Experience with at least one general-purpose programming language such as Java, Python, C++, C#, Go, Rust, or TypeScript
    - Experience with data structure implementation, basic algorithm development, and/or object-oriented design principles
    - Currently has, or is in the process of obtaining a bachelor’s degree in Computer Science, Computer Engineering, Data Science, Information Systems, or related STEM fields
    - Must be 18 years of age of older
    Preferred Qualifications
    - Experience from previous technical internship(s) or demonstrated project experience
    - Experience with one or more of the following: AI tools for development productivity, Cloud platforms (preferably AWS), Database systems (SQL and NoSQL), Contributing to open-source projects, Version control systems, Debugging and troubleshooting complex systems
    - Demonstrated ability to learn and adapt to new technologies quickly
    - Basic understanding of software development lifecycle (SDLC)
    - Strong problem-solving and analytical skills
    - Excellent written and verbal communication skills
    """

    system_prompt = f"""
    You are an expert HR assistant.
    Your job is to analyze job descriptions and extract
    structured information from them.
    Return ONLY valid JSON matching this schema:
    {job_description_schema}
    IMPORTANT:
    Do NOT return the schema itself.
    Do NOT return fields like "properties", "title" or "type".
    Fill the schema with actual information extracted from the job description.

    If minimum experience is not mentioned, return null.
    If information for a list is missing, return an empty list.
    Do not invent information.
    """

    user_prompt = f"""
    Analyze the following job description:
    {job_description}
    """

    message_system = {
        "role" : "system",
        "content" : system_prompt
    }

    message_user = {
        "role" : "user",
        "content" : user_prompt
    }

    messages = [message_system, message_user]
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    answer = response.choices[0].message.content
    raw_json = answer
    # print(f"\nRaw JD JSON from Groq API: {raw_json}")
    job_data=json.loads(raw_json)
    job_description = JobDescription(**job_data)
    return job_description

def parse_resume(resume_text: str) -> Resume:
    system_prompt = f"""
    You are an expert resume parser.
    Extract information from the resume based on its meaning,
    not only based on exact section headings.
    Different resumes may use different headings.
    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships
    These may all contain relevant experience.
    Skills may also appear in the skills section, work experience,
    internships or projects.
    Return ONLY valid JSON matching this schema:
    {resume_schema}
    Important rules:
    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """

    user_prompt = f"""
    Parse the following resume:
    {resume_text}
    """

    message_system={
        "role" : "system",
        "content" : system_prompt
    }
    message_user={
        "role" : "user",
        "content" : user_prompt
    }
    messages=[message_system, message_user]
    response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    raw_output = response.choices[0].message.content
    # print(f"\nRaw Resume JSON from Groq API: {raw_output}")
    resume_data = json.loads(raw_output)
    resume = Resume(**resume_data)
    return resume

def final_score(job: JobDescription, resume: Resume) -> MatchResult:
    prompt = f"""
    You are an HR recruiter.
    Compare the candidate's resume with the job description.
    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}
    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}
    Return JSON matching this schema:
    {match_result_schema}
    Give me:
    1. Candidate name
    2. Matching skills
    3. Missing important skills
    4. Whether experience requirement is met
    5. Overall match percentage from 0 to 100
    6. A short final verdict
    Keep the response concise and easy to read.
    """
    message={
        "role": "user",
        "content" : prompt
    }
    messages=[message]
    response = client.chat.completions.create(model=model, messages=messages, response_format=response_format)
    data = json.loads(response.choices[0].message.content)
    return MatchResult(**data)


resume_folder = Path(__file__).parent / "resumes"
all_results = []
job = parse_job_description()
time.sleep(5)
for resume_file in resume_folder.glob("*.pdf"):
    print("\nProcessing:", resume_file.name)
    resume_text = read_pdf(resume_file)
    # print("Resume text:", resume_text)
    # print("*******************")
    parsed_resume = parse_resume(resume_text)
    time.sleep(10)
    result = final_score(job, parsed_resume)
    time.sleep(10)
    all_results.append(result)

for scores in all_results:
    print("*******************")
    print('Score:', scores.score)
    print('Details:', scores.details)