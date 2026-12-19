



from pydantic_settings import BaseSettings,SettingsConfigDict


class Settings(BaseSettings):
    groq_api_key:str
    modelname:str="openai/gpt-oss-120b"
    max_retries:int=2
    model_config=SettingsConfigDict(env_file=".env",extra="ignore")
