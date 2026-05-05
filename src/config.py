import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    model_name: str = os.getenv("MODEL_NAME", "gpt-4o-mini")
    flat_top_k: int = int(os.getenv("FLAT_TOP_K", "3"))
    graph_depth: int = int(os.getenv("GRAPH_DEPTH", "2"))
    data_dir: str = "data"
    output_dir: str = "outputs"
    faiss_db_path: str = "db/faiss_index"

settings = Settings()
