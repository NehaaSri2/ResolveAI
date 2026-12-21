
import os
from dotenv import load_dotenv
from google import genai

from knowledge_base.retrieve import retrieve_solutions

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file.")

client = genai.Client(api_key=api_key)


def generate_answer(question):
    retrieved_results = retrieve_solutions(question)

    context = "\n\n".join(
        result["content"] for result in retrieved_results
    )

    prompt = f"""
You are ResolveAI, an IT troubleshooting assistant.

Answer the employee's technical question using the
provided troubleshooting knowledge base.

Rules:
1. Use the provided context as your primary source.
2. Give clear, numbered troubleshooting steps.
3. Do not invent technical instructions that are not supported
   by the context.
4. If the context does not contain a relevant solution,
   say that the employee should contact IT support.

Knowledge Base:
{context}

Employee Question:
{question}

Helpful Answer:
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    # Display each source filename only once
    unique_sources = list(dict.fromkeys(
        result["source"].split("\\")[-1]
        for result in retrieved_results
    ))

    return {
        "answer": response.text,
        "sources": unique_sources
    }
