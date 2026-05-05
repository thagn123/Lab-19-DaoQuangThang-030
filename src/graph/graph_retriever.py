import networkx as nx
from src.openai_client import generate_json
from src.graph.entity_normalizer import normalize_entity
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

def extract_query_entities(query: str) -> list[str]:
    """Dùng LLM tìm các keyword/thực thể trong câu hỏi để làm Seed Node."""
    system = "Extract key entities (characters, places, concepts) from the query. Output strictly JSON: {\"entities\": [\"entity1\", \"entity2\"]}"
    res = generate_json(query, system)
    return res.get("entities", [])

class GraphRetriever:
    """Truy xuất thông tin trên Graph sử dụng BFS (Ego Graph)."""
    def __init__(self, graph: nx.DiGraph):
        self.graph = graph

    def retrieve(self, query: str, depth: int = 2) -> list[dict]:
        query_entities = extract_query_entities(query)
        normalized_query_entities = [normalize_entity(e) for e in query_entities]
        
        # Match seed nodes (chỉ dùng rule-based cơ bản để khớp)
        seed_nodes = []
        for qe in normalized_query_entities:
            for node in self.graph.nodes():
                if qe in str(node) or str(node) in qe:
                    seed_nodes.append(node)
                    
        seed_nodes = list(set(seed_nodes))
        logger.info(f"Seed nodes found for query: {seed_nodes}")
        
        if not seed_nodes:
            return []
            
        # Lấy ego graph (BFS)
        subgraph_nodes = set()
        for seed in seed_nodes:
            undir_g = self.graph.to_undirected()
            ego = nx.ego_graph(undir_g, seed, radius=depth)
            subgraph_nodes.update(ego.nodes())
            
        # Trích xuất triples từ subgraph
        subgraph = self.graph.subgraph(subgraph_nodes)
        
        retrieved_triples = []
        for u, v, data in subgraph.edges(data=True):
            retrieved_triples.append({
                "subject": u,
                "predicate": data.get("relation", ""),
                "object": v,
                "source_chunk_id": data.get("source_chunk_id", "")
            })
            
        return retrieved_triples
