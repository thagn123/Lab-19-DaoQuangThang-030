import sys
import os
import json
import asyncio
from tqdm.asyncio import tqdm
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.graph.triple_extractor import async_extract_triples
from src.graph.entity_normalizer import deduplicate_entities
from src.graph.graph_builder import GraphBuilder
from src.config import settings

def load_chunks_from_faiss(db_path: str):
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=settings.openai_api_key)
    vector_db = FAISS.load_local(db_path, embeddings, allow_dangerous_deserialization=True)
    
    chunks = []
    for doc_id, doc in vector_db.docstore._dict.items():
        chunks.append({
            "id": doc_id,
            "text": doc.page_content,
            "metadata": doc.metadata
        })
    return chunks

async def process_chunk(chunk, semaphore):
    async with semaphore:
        chunk_text = chunk.get('text', '')
        chunk_id = chunk.get('id', '')
        if not chunk_text:
            return []
        try:
            triples = await async_extract_triples(chunk_text, chunk_id)
            return deduplicate_entities(triples)
        except Exception as e:
            print(f"Lỗi extract_triples ở chunk {chunk_id}: {e}")
            return []

async def build_graph_async():
    if not os.path.exists(settings.faiss_db_path):
        print(f"Không tìm thấy FAISS db tại {settings.faiss_db_path}. Vui lòng ingest dữ liệu trước.")
        return
        
    chunks = load_chunks_from_faiss(settings.faiss_db_path)
    print(f"Đã load {len(chunks)} chunks TỪ DATA THẬT FAISS DB.")
    
    all_triples = []
    print(f"Bắt đầu trích xuất triples song song (Async)...")
    
    # Dùng Semaphore để giới hạn luồng đồng thời gọi OpenAI tránh Rate Limit. (20 concurrent)
    semaphore = asyncio.Semaphore(20)
    tasks = [process_chunk(chunk, semaphore) for chunk in chunks]
    
    results = await tqdm.gather(*tasks, desc="Extracting Real Data Triples")
    for res in results:
        all_triples.extend(res)
            
    # Lưu triples ra file
    triples_path = os.path.join(settings.output_dir, "triples.json")
    os.makedirs(settings.output_dir, exist_ok=True)
    with open(triples_path, 'w', encoding='utf-8') as f:
        json.dump(all_triples, f, ensure_ascii=False, indent=2)
    print(f"Đã trích xuất {len(all_triples)} triples. Lưu tại {triples_path}")
    
    # Build graph
    builder = GraphBuilder()
    builder.add_triples(all_triples)
    
    graphml_path = os.path.join(settings.output_dir, "graph.graphml")
    builder.save_graph(graphml_path)
    
    graphjson_path = os.path.join(settings.output_dir, "graph.json")
    builder.save_graph(graphjson_path)
    
    print("XÂY DỰNG ĐỒ THỊ THẬT HOÀN TẤT!")

if __name__ == "__main__":
    asyncio.run(build_graph_async())
