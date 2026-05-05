from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from src.openai_client import generate_text
from src.config import settings

class FlatRAG:
    """RAG cơ bản dựa trên Vector Similarity sử dụng data thật từ FAISS"""
    def __init__(self, db_path: str = settings.faiss_db_path):
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=settings.openai_api_key)
        # Sử dụng DB thật đã ingest từ docs
        self.vector_db = FAISS.load_local(db_path, self.embeddings, allow_dangerous_deserialization=True)
        
    def query(self, question: str) -> str:
        # Retrieve top-k chunks
        docs = self.vector_db.similarity_search(question, k=settings.flat_top_k)
        
        if not docs:
            return "Không đủ dữ liệu để kết luận."
            
        context = "\n\n".join([d.page_content for d in docs])
        
        system_prompt = (
            "Bạn là một chuyên gia văn học. Hãy trả lời câu hỏi CHỈ DỰA VÀO Context dưới đây. "
            "Nếu Context không chứa đủ thông tin, hãy trả lời chính xác là 'Không đủ dữ liệu để kết luận'. "
            "Không bịa đặt thêm thông tin."
        )
        
        prompt = f"Context:\n{context}\n\nQuestion: {question}"
        
        answer = generate_text(prompt, system_prompt)
        return answer
