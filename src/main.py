import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_loader import DataLoader
from src.graph_builder import GraphBuilder
from src.graph_retriever import GraphRetriever
from src.flat_rag import FlatRAG
from src.graph_rag import GraphRAG
from src.config import settings

def main():
    print("=== Demo RAG System ===")
    
    chunks_path = os.path.join(settings.data_dir, "chunks.json")
    vectors_path = os.path.join(settings.data_dir, "vectors", "vectors.json")
    graph_path = os.path.join(settings.output_dir, "graph.json")
    
    if not os.path.exists(chunks_path):
        print(f"Vui lòng tạo dữ liệu mẫu tại {chunks_path} trước!")
        return
        
    data_loader = DataLoader(chunks_path, vectors_path)
    flat_rag = FlatRAG(data_loader)
    
    graph_builder = GraphBuilder()
    if os.path.exists(graph_path):
        graph_builder.load_graph(graph_path)
    else:
        print(f"Graph chưa được build. File {graph_path} không tồn tại. Vui lòng chạy scripts/build_graph.py trước.")
        return
        
    graph_retriever = GraphRetriever(graph_builder.graph)
    graph_rag = GraphRAG(graph_retriever)
    
    while True:
        question = input("\nNhập câu hỏi (hoặc 'quit' để thoát): ")
        if question.lower() == 'quit':
            break
            
        print("\n--- Flat RAG Answer ---")
        flat_ans = flat_rag.query(question)
        print(flat_ans)
        
        print("\n--- Graph RAG Answer ---")
        graph_ans = graph_rag.query(question)
        print(graph_ans['answer'])
        print(f"[Related Triples Extracted: {len(graph_ans['triples'])}]")

if __name__ == "__main__":
    main()
