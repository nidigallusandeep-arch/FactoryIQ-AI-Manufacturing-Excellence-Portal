"""Optional Groq backend via LangChain. Never store secrets in this project."""
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parent/'.env')

def get_llm(model=None):
    key=os.getenv('GROQ_API_KEY','').strip()
    if not key or key=='your_groq_api_key_here':
        raise RuntimeError('Configure GROQ_API_KEY in .env to enable LLM mode.')
    from langchain_groq import ChatGroq
    return ChatGroq(api_key=key,model=model or os.getenv('GROQ_MODEL','llama-3.1-8b-instant'),
                    temperature=0,max_tokens=1400,timeout=30,max_retries=1)

def complete(llm, system, user):
    result=llm.invoke([('system',system),('human',user)])
    if not isinstance(result.content,str):
        raise ValueError('Unexpected model response format.')
    return result.content.strip()
