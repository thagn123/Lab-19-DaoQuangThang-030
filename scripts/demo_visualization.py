import sys
import os
import networkx as nx
from pyvis.network import Network
from tqdm import tqdm
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.graph.triple_extractor import extract_triples
from src.graph.entity_normalizer import deduplicate_entities
from src.graph.graph_builder import GraphBuilder
from src.graph.graph_retriever import GraphRetriever, extract_query_entities
from src.graph.entity_normalizer import normalize_entity
from src.rag.graph_rag import GraphRAG
from src.config import settings

def visualize_subgraph(triples: list[dict], output_html: str, title: str):
    """Vẽ subgraph tri thức bằng PyVis và lưu thành HTML"""
    net = Network(height="600px", width="100%", directed=True, heading=title, notebook=False)
    
    net.set_options("""
    var options = {
      "physics": {
        "forceAtlas2Based": {
          "gravitationalConstant": -50,
          "centralGravity": 0.01,
          "springLength": 100,
          "springConstant": 0.08
        },
        "minVelocity": 0.75,
        "solver": "forceAtlas2Based"
      }
    }
    """)
    
    nodes = set()
    for t in triples:
        subj = t['subject']
        obj = t['object']
        pred = t['predicate']
        
        if subj not in nodes:
            net.add_node(subj, label=subj, title=subj, color="#97C2FC")
            nodes.add(subj)
        if obj not in nodes:
            net.add_node(obj, label=obj, title=obj, color="#97C2FC")
            nodes.add(obj)
            
        net.add_edge(subj, obj, title=pred, label=pred, arrows="to")
    html = net.generate_html()
    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Đã xuất visualization đồ thị tại: {output_html}")

def main():
    print("=== Chạy Tự Động GraphRAG & Visualization ===")
    
    questions = [
        "Ai là người đã mua chó và con của chị Dậu?",
        "Tại sao chị Dậu phải bán con?",
        "Tràng đã làm gì để quen được người vợ nhặt?",
        "Người vợ nhặt ăn mấy bát bánh đúc?",
        "Lí trưởng trong làng Đông Xá đóng vai trò gì?"
    ]
    
    # 1. Trích xuất các chunks liên quan nhất từ FAISS để build graph nhỏ (tiết kiệm API cho demo)
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=settings.openai_api_key)
    vector_db = FAISS.load_local(settings.faiss_db_path, embeddings, allow_dangerous_deserialization=True)
    
    relevant_chunks = {}
    print("\n[BƯỚC 1] Tìm kiếm vector 10 chunks liên quan nhất cho mỗi câu hỏi...")
    for q in questions:
        docs = vector_db.similarity_search(q, k=10)
        for d in docs:
            chunk_id = d.metadata.get("chunk_index", str(hash(d.page_content)))
            relevant_chunks[chunk_id] = {"id": chunk_id, "text": d.page_content}
            
    chunks = list(relevant_chunks.values())
    print(f"=> Tổng số chunks unique liên quan: {len(chunks)} chunks.")
    
    # 2. Xây dựng mini-graph từ các chunks này
    all_triples = []
    print("\n[BƯỚC 2] Sử dụng LLM trích xuất Triples và Entity Normalization...")
    for chunk in tqdm(chunks, desc="Extracting Triples"):
        triples = extract_triples(chunk['text'], str(chunk['id']))
        triples = deduplicate_entities(triples)
        all_triples.extend(triples)
        
    graph_builder = GraphBuilder()
    graph_builder.add_triples(all_triples)
    graph_retriever = GraphRetriever(graph_builder.graph)
    graph_rag = GraphRAG(graph_retriever)
    
    os.makedirs(settings.output_dir, exist_ok=True)
    
    print("\n" + "="*60)
    print("BẮT ĐẦU TRUY VẤN GRAPHRAG VÀ VISUALIZATION")
    print("="*60)
    
    for i, question in enumerate(questions, 1):
        print(f"\n[CÂU HỎI {i}]: {question}")
        
        # Trích xuất Entity từ Query
        query_entities = extract_query_entities(question)
        print(f"  - LLM trích xuất Query Entities: {query_entities}")
        
        # Retrieve Graph & Trả lời
        res = graph_rag.query(question)
        triples = res['triples']
        answer = res['answer']
        
        print(f"  - Duyệt BFS 2-hop tìm được {len(triples)} triples trong Subgraph.")
        print(f"  => TRẢ LỜI: {answer}")
        
        # Visualize
        if triples:
            html_file = os.path.join(settings.output_dir, f"visualize_q{i}.html")
            visualize_subgraph(triples, html_file, f"Graph for Q{i}: {question}")
        else:
            print(f"  - Không có đồ thị để visualize do không tìm thấy triples.")

if __name__ == "__main__":
    main()
