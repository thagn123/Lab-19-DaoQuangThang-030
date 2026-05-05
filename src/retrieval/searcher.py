from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI

class LiteratureSearcher:
    def __init__(self, api_key, db_path="db/faiss_index"):
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=api_key)
        self.vector_db = FAISS.load_local(db_path, self.embeddings, allow_dangerous_deserialization=True)
        self.llm = ChatOpenAI(model="gpt-4o-mini", api_key=api_key, temperature=0)

    def search(self, query, k=3):
        """Tìm kiếm và mở rộng ngữ cảnh bằng cách lấy các đoạn lân cận"""
        # 1. Tìm các đoạn khớp nhất
        initial_docs = self.vector_db.similarity_search(query, k=k)
        
        # 2. Với mỗi đoạn, tìm thêm ngữ cảnh trước và sau (Windowing)
        # Lưu ý: Với FAISS mặc định, ta sẽ quét trong docstore để lấy các index liền kề
        expanded_docs = []
        all_docs = list(self.vector_db.docstore._dict.values())
        
        for doc in initial_docs:
            idx = doc.metadata.get("chunk_index")
            f_name = doc.metadata.get("file_name")
            
            # Lấy cửa sổ lân cận: [idx-1, idx, idx+1]
            window = [d for d in all_docs if d.metadata.get("file_name") == f_name 
                      and abs(d.metadata.get("chunk_index") - idx) <= 1]
            
            # Sắp xếp theo mạch truyện
            window.sort(key=lambda x: x.metadata.get("chunk_index"))
            expanded_docs.extend(window)
            
        # Loại bỏ các đoạn trùng lặp
        unique_docs = []
        seen_contents = set()
        for d in expanded_docs:
            if d.page_content not in seen_contents:
                unique_docs.append(d)
                seen_contents.add(d.page_content)
                
        return unique_docs

    def rerank_and_compress(self, query, docs):
        """Dùng LLM lọc ra các đoạn thực sự liên quan (Tối ưu Token)"""
        context = "\n---\n".join([d.page_content for d in docs])
        
        refine_prompt = f"""
        Nhiệm vụ: Lọc ra các đoạn văn bản từ context dưới đây có chứa thông tin trả lời cho câu hỏi: "{query}"
        Chỉ giữ lại các câu/đoạn trích trực tiếp. Nếu không liên quan, hãy bỏ qua.
        
        Context:
        {context}
        
        Kết quả lọc (giữ nguyên văn bản gốc):
        """
        response = self.llm.invoke(refine_prompt)
        return response.content
