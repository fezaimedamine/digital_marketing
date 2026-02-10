# services/llm_langgraph.py
from langchain_openai import ChatOpenAI
import dotenv
from langchain_core.messages import HumanMessage

dotenv.load_dotenv()
import os

def get_llm_chat():
    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        model="arcee-ai/trinity-large-preview:free",
        api_key=os.getenv("OPENROUTER_API_KEY"),
        temperature=0.3,
        max_tokens=150  # Limite les coûts de génération pour WhatsApp
    )

#exemple d'utilisation du llm 
"""llm = get_llm_chat()
response = llm.invoke([
    HumanMessage(content="What is the capital of Tunisia?")
])

print(response.content)"""

