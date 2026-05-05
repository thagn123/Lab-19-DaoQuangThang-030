import networkx as nx
import json
import os
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class GraphBuilder:
    """Quản lý Knowledge Graph bằng NetworkX."""
    def __init__(self):
        self.graph = nx.DiGraph()

    def add_triples(self, triples: list[dict]):
        for t in triples:
            subj = t.get('normalized_subject', t.get('subject'))
            obj = t.get('normalized_object', t.get('object'))
            pred = t.get('predicate', '')
            chunk_id = t.get('source_chunk_id', '')
            
            if not subj or not obj:
                continue
            
            if not self.graph.has_node(subj):
                self.graph.add_node(subj, canonical_name=t.get('subject'), type="entity")
            if not self.graph.has_node(obj):
                self.graph.add_node(obj, canonical_name=t.get('object'), type="entity")
                
            self.graph.add_edge(subj, obj, relation=pred, source_chunk_id=chunk_id)
        logger.info(f"Graph hiện có {self.graph.number_of_nodes()} nodes và {self.graph.number_of_edges()} edges.")

    def save_graph(self, filepath: str):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        if filepath.endswith(".graphml"):
            nx.write_graphml(self.graph, filepath)
        else:
            data = nx.node_link_data(self.graph)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Đã lưu graph tại {filepath}")

    def load_graph(self, filepath: str):
        if not os.path.exists(filepath):
            logger.warning(f"Không tìm thấy đồ thị tại {filepath}")
            return
            
        if filepath.endswith(".graphml"):
            self.graph = nx.read_graphml(filepath)
        else:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.graph = nx.node_link_graph(data)
        logger.info(f"Đã load graph với {self.graph.number_of_nodes()} nodes.")
