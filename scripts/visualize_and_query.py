import sys
import os
import networkx as nx
from pyvis.network import Network

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.graph.graph_builder import GraphBuilder
from src.graph.graph_retriever import GraphRetriever, extract_query_entities
from src.graph.entity_normalizer import normalize_entity
from src.rag.graph_rag import GraphRAG
from src.config import settings

def visualize_subgraph(triples: list[dict], output_html: str, title: str):
    """Vẽ subgraph tri thức bằng PyVis và lưu thành HTML"""
    net = Network(height="600px", width="100%", directed=True, heading=title, notebook=False)
    
    # Configure physics for better layout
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
        
    net.write_html(output_html)
    print(f"Đã xuất visualization đồ thị tại: {output_html}")

def main():
    print("=== Chạy Tự Động GraphRAG & Visualization ===\n")
    
    graph_path = os.path.join(settings.output_dir, "graph.json")
    if not os.path.exists(graph_path):
        print(f"Không tìm thấy đồ thị {graph_path}. Vui lòng chạy build_graph.py trước.")
        return
        
    graph_builder = GraphBuilder()
    graph_builder.load_graph(graph_path)
    graph_retriever = GraphRetriever(graph_builder.graph)
    graph_rag = GraphRAG(graph_retriever)
    
    # 5 câu hỏi demo
    questions = [
        "Ai là người đã mua chó và con của chị Dậu?",
        "Tại sao chị Dậu phải bán con?",
        "Tràng đã làm gì để quen được người vợ nhặt?",
        "Người vợ nhặt ăn mấy bát bánh đúc?",
        "Lí trưởng trong làng Đông Xá đóng vai trò gì?"
    ]
    
    os.makedirs(settings.output_dir, exist_ok=True)
    
    for i, question in enumerate(questions, 1):
        print(f"\n" + "="*50)
        print(f"Câu hỏi {i}: {question}")
        print("="*50)
        
        # 1. Trích xuất Entity từ Query
        query_entities = extract_query_entities(question)
        print(f"\n[BƯỚC 1] LLM trích xuất Entities từ câu hỏi: {query_entities}")
        
        # 2. Match Seed Nodes
        normalized = [normalize_entity(e) for e in query_entities]
        seed_nodes = []
        for qe in normalized:
            for node in graph_builder.graph.nodes():
                if qe in str(node) or str(node) in qe:
                    seed_nodes.append(node)
        seed_nodes = list(set(seed_nodes))
        print(f"[BƯỚC 2] Mapping với Knowledge Graph tìm được Seed Nodes: {seed_nodes}")
        
        # 3. Retrieve Graph
        res = graph_rag.query(question)
        triples = res['triples']
        answer = res['answer']
        
        print(f"[BƯỚC 3] Duyệt BFS (depth={settings.graph_depth}) lấy được Subgraph có {len(triples)} triples.")
        
        # 4. Trả lời
        print(f"[BƯỚC 4] Sinh câu trả lời dựa trên Subgraph:")
        print(f"==> {answer}\n")
        
        # 5. Visualize
        if triples:
            html_file = os.path.join(settings.output_dir, f"visualize_q{i}.html")
            visualize_subgraph(triples, html_file, f"Graph for Q{i}: {question}")
        else:
            print(f"Không có đồ thị để visualize do không tìm thấy triples.")

if __name__ == "__main__":
    main()
