import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.graph.graph_builder import GraphBuilder
from src.graph.graph_retriever import GraphRetriever
from src.rag.flat_rag import FlatRAG
from src.rag.graph_rag import GraphRAG
from src.evaluation.evaluator import Evaluator
from src.evaluation.benchmark_questions import BENCHMARK_QUESTIONS
from src.config import settings

def run_eval():
    print("=== Khởi động Evaluation ===")
    
    graph_path = os.path.join(settings.output_dir, "graph.json")
    
    if not os.path.exists(graph_path):
        print("Thiếu dữ liệu graph. Hãy chạy build_graph.py trước.")
        return
        
    flat_rag = FlatRAG()
    
    graph_builder = GraphBuilder()
    graph_builder.load_graph(graph_path)
    
    graph_retriever = GraphRetriever(graph_builder.graph)
    graph_rag = GraphRAG(graph_retriever)
    
    evaluator = Evaluator(flat_rag, graph_rag)
    
    output_file = os.path.join(settings.output_dir, "evaluation.csv")
    evaluator.evaluate(BENCHMARK_QUESTIONS, output_file)
    print("Evaluation hoàn tất!")

if __name__ == "__main__":
    run_eval()
