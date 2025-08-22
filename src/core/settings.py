from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Vector backend: "chroma" | "pinecone"
    VECTOR_BACKEND: str = "chroma"

    # Chroma
    CHROMA_DIR: str = ".chroma"

    # Pinecone
    PINECONE_API_KEY: str | None = None
    PINECONE_INDEX_NAME: str = "ragworks"
    PINECONE_CLOUD: str = "aws"
    PINECONE_REGION: str = "us-east-1"

    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # LLM for answer generation
    OPENAI_API_KEY: str | None = None
    LLM_MODEL: str = "gpt-3.5-turbo"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
