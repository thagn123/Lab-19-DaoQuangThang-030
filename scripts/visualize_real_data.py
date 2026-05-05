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
    
    # Cấu hình vật lý để bung đồ thị ra dễ nhìn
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
        
    # Sửa lỗi encoding khi write_html trên Windows
    html = net.generate_html()
    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Đã xuất visualization đồ thị tại: {output_html}")

def main():
    print("=== VISUALIZE TRÊN DỮ LIỆU THẬT ===")
    
    graph_path = os.path.join(settings.output_dir, "graph.json")
    if not os.path.exists(graph_path):
        print(f"Không tìm thấy đồ thị {graph_path}. Vui lòng chạy build_graph.py (tạo data thật) trước.")
        return
        
    # 1. Load Graph thật
    graph_builder = GraphBuilder()
    graph_builder.load_graph(graph_path)
    print(f"\n=> Graph lớn (dữ liệu thật) hiện có: {len(graph_builder.graph.nodes)} nodes và {len(graph_builder.graph.edges)} edges.")
    
    graph_retriever = GraphRetriever(graph_builder.graph)
    graph_rag = GraphRAG(graph_retriever)
    
    questions = [
        "Ai là người đã mua chó và con của chị Dậu?",
        "Tại sao chị Dậu phải bán con?",
        "Tràng đã làm gì để quen được người vợ nhặt?",
        "Người vợ nhặt ăn mấy bát bánh đúc?",
        "Lí trưởng trong làng Đông Xá đóng vai trò gì?"
    ]
    
    os.makedirs(settings.output_dir, exist_ok=True)
    
    for i, question in enumerate(questions, 1):
        print(f"\n[CÂU HỎI {i}]: {question}")
        
        # Retrieve Graph & Trả lời
        res = graph_rag.query(question)
        triples = res['triples']
        answer = res['answer']
        
        print(f"  - Từ đồ thị gốc khổng lồ, BFS 2-hop rút ra được {len(triples)} triples cốt lõi.")
        print(f"  => TRẢ LỜI: {answer}")
        
        # Visualize
        if triples:
            html_file = os.path.join(settings.output_dir, f"visualize_real_q{i}.html")
            visualize_subgraph(triples, html_file, f"Graph for Q{i}: {question}")
        else:
            print(f"  - Không có đồ thị để visualize do không tìm thấy triples.")

if __name__ == "__main__":
    main()
