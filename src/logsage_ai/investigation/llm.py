import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from logsage_ai.investigation.schemas import InvestigationReport

load_dotenv(".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

MODEL_NAME = "gemini-3.5-flash-lite"

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    api_key=API_KEY
)

structured_llm = llm.with_structured_output(
    InvestigationReport
)


def generate_response(prompt):

    response = structured_llm.invoke(prompt)

    return response