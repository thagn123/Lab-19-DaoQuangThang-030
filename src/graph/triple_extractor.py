from src.openai_client import generate_json, agenerate_json
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

def extract_triples(chunk_text: str, chunk_id: str) -> list[dict]:
    """Sử dụng LLM trích xuất các Knowledge Triples từ đoạn văn bản."""
    system_prompt = (
        "You are an expert in information extraction from literature. "
        "Extract knowledge graph triples from the provided text. Focus on character relations, events, and causes. "
        "Output STRICTLY in JSON format: {\"triples\": [{\"subject\": \"...\", \"predicate\": \"...\", \"object\": \"...\"}]}. "
        "Entities should be character names, places, or significant concepts."
    )
    prompt = f"Text:\n{chunk_text}\n\nExtract triples from the text."
    
    result = generate_json(prompt, system_prompt)
    triples = result.get("triples", [])
    
    for t in triples:
        t["source_chunk_id"] = chunk_id
        
    return triples

async def async_extract_triples(chunk_text: str, chunk_id: str) -> list[dict]:
    """Sử dụng Async LLM trích xuất các Knowledge Triples để xử lý song song."""
    system_prompt = (
        "You are an expert in information extraction from literature. "
        "Extract knowledge graph triples from the provided text. Focus on character relations, events, and causes. "
        "Output STRICTLY in JSON format: {\"triples\": [{\"subject\": \"...\", \"predicate\": \"...\", \"object\": \"...\"}]}. "
        "Entities should be character names, places, or significant concepts."
    )
    prompt = f"Text:\n{chunk_text}\n\nExtract triples from the text."
    
    result = await agenerate_json(prompt, system_prompt)
    triples = result.get("triples", [])
    
    for t in triples:
        t["source_chunk_id"] = chunk_id
        
    return triples
