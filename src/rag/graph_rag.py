from src.openai_client import generate_text
from src.graph.graph_retriever import GraphRetriever
from src.graph.textualizer import textualize_triples
from src.config import settings

class GraphRAG:
    """GraphRAG pipeline end-to-end."""
    def __init__(self, graph_retriever: GraphRetriever):
        self.retriever = graph_retriever
        
    def query(self, question: str) -> dict:
        # Retrieve subgraph triples
        triples = self.retriever.retrieve(question, depth=settings.graph_depth)
        
        if not triples:
            return {
                "answer": "Không đủ dữ liệu để kết luận.",
                "triples": []
            }
            
        # Textualize
        context = textualize_triples(triples)
        
        system_prompt = (
            "Bạn là một chuyên gia văn học. Hãy trả lời câu hỏi CHỈ DỰA VÀO Context (đã được trích xuất từ Knowledge Graph) dưới đây. "
            "Nếu Context không chứa đủ thông tin, hãy trả lời chính xác là 'Không đủ dữ liệu để kết luận'. "
            "Không bịa đặt thêm thông tin."
        )
        
        prompt = f"Context:\n{context}\n\nQuestion: {question}"
        
        answer = generate_text(prompt, system_prompt)
        
        return {
            "answer": answer,
            "triples": triples
        }
