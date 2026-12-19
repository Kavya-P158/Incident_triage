from app.config import Settings
from app.model.schema import IncidentTriage
from langchain_groq import ChatGroq
from functools import lru_cache

@lru_cache
def get_settings()->Settings:
    """
    Returns the application settings.
    """
    print("Loading application settings...")
    return Settings()

@lru_cache
def get_llm_client():
    """
    Returns a ChatGroq client instance.
    """
    print("Initializing ChatGroq client...")
    settings=get_settings() 
    client= ChatGroq(
            model=settings.modelname,
            api_key=settings.groq_api_key,
            temperature=0.2,
            max_tokens=None,
           
            )
    structured_client= client.with_structured_output(IncidentTriage,include_raw=True)
    return structured_client