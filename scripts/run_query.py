import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.graph.graph_builder import GraphBuilder
from src.graph.graph_retriever import GraphRetriever
from src.rag.flat_rag import FlatRAG
from src.rag.graph_rag import GraphRAG
from src.config import settings

def main():
    print("=== Interactive Demo RAG System ===")
    
    graph_path = os.path.join(settings.output_dir, "graph.json")
    
    if not os.path.exists(settings.faiss_db_path):
        print(f"Không tìm thấy db thật ở {settings.faiss_db_path}. Hãy chạy Ingest data trước.")
        return
        
    flat_rag = FlatRAG()
    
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
