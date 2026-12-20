import os
from functools import lru_cache
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from logsage_ai.investigation.schemas import InvestigationReport

load_dotenv(".env", override=False)

MODEL_NAME = "gemini-3.5-flash-lite"


# Initialize the LLM only when required
@lru_cache(maxsize=1)
def get_structured_llm():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not configured")

    llm = ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        api_key=api_key
    )

    return llm.with_structured_output(
        InvestigationReport
    )


# Generate structured investigation report
def generate_response(prompt):

    structured_llm = get_structured_llm()

    response = structured_llm.invoke(prompt)

    return response