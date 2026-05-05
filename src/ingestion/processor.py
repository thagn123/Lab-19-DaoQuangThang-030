import os
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from src.utils.text_processor import clean_literature_text

class LiteratureIngestor:
    def __init__(self, api_key):
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small", # Model rẻ nhất và hiệu quả cao
            openai_api_key=api_key
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100,
            separators=["\n\n", "\n", ".", " ", ""] # Ưu tiên giữ đoạn văn
        )

    def process_file(self, file_path):
        """Load và xử lý file với metadata đánh số thứ tự chunk"""
        if file_path.endswith('.pdf'):
            loader = PyPDFLoader(file_path)
        elif file_path.endswith('.docx'):
            loader = Docx2txtLoader(file_path)
        else:
            raise ValueError("Chỉ hỗ trợ PDF và DOCX")

        documents = loader.load()
        
        # Làm sạch text trong từng page
        for doc in documents:
            doc.page_content = clean_literature_text(doc.page_content)
            
        # Chia nhỏ văn bản
        chunks = self.text_splitter.split_documents(documents)
        
        # Thêm Metadata: index để sau này lấy được các đoạn liền kề (giữ mạch truyện)
        file_name = os.path.basename(file_path)
        for i, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = i
            chunk.metadata["file_name"] = file_name
            
        return chunks

    def create_vector_db(self, chunks, save_path="db/faiss_index"):
        """Tạo và lưu Vector DB"""
        vector_db = FAISS.from_documents(chunks, self.embeddings)
        vector_db.save_local(save_path)
        return vector_db

    def process_directory(self, dir_path):
        """Load và xử lý tất cả các file trong thư mục"""
        all_chunks = []
        for filename in os.listdir(dir_path):
            file_path = os.path.join(dir_path, filename)
            if file_path.endswith('.pdf') or file_path.endswith('.docx'):
                print(f"Đang xử lý: {filename}")
                chunks = self.process_file(file_path)
                all_chunks.extend(chunks)
        return all_chunks
