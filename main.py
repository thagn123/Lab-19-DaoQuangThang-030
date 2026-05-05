import os
import json
import sys
from openai import OpenAI
from dotenv import load_dotenv
from src.agent.lit_agent import LiteratureAgent
from src.ingestion.processor import LiteratureIngestor
from src.utils.logger import log_conversation

# Ép terminal sử dụng UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
agent = None

SYSTEM_PROMPT = """
Bạn là một chuyên gia phân tích văn học Việt Nam. 
Nhiệm vụ của bạn là trả lời các câu hỏi về tác phẩm dựa TRỰC TIẾP trên ngữ cảnh được cung cấp.

QUY TẮC VỀ NGỮ CẢNH (FLOW):
1. Bạn sẽ nhận được các đoạn văn theo mạch truyện (trước, giữa, sau). Hãy đọc kỹ để hiểu hoàn cảnh diễn biến.
2. Trả lời chi tiết, không trả lời chung chung. Phải nêu rõ lý do, bối cảnh tâm lý nhân vật.
3. Luôn ưu tiên trích dẫn các câu văn gốc để minh chứng.
4. Nếu thông tin không có trong văn bản, hãy nói 'Tôi không tìm thấy thông tin này'.
"""

def chat_loop(messages, max_turns=3):
    if max_turns <= 0: return "Quá số lượt truy vấn dữ liệu."

    response = client.chat.completions.create(
        model="gpt-4o-mini", # Model rẻ nhất cho Production
        messages=messages,
        tools=agent.get_tools_definition()
    )
    
    msg = response.choices[0].message
    messages.append(msg)

    if msg.tool_calls:
        for tool in msg.tool_calls:
            query_tool = json.loads(tool.function.arguments).get("query", "")
            print(f"--- Đang tra cứu mạch truyện cho: {query_tool} ---")
            result = agent.handle_tool_call(tool.function.name, json.loads(tool.function.arguments))
            messages.append({
                "role": "tool",
                "tool_call_id": tool.id,
                "name": tool.function.name,
                "content": result
            })
        return chat_loop(messages, max_turns - 1)
    
    return msg.content

def init_system(dir_path):
    """Khởi tạo hệ thống lần đầu (Ingestion)"""
    if not os.path.exists("db/faiss_index"):
        print("--- Đang khởi tạo cơ sở dữ liệu văn học (với Metadata ngữ cảnh)... ---")
        ingestor = LiteratureIngestor(os.getenv("OPENAI_API_KEY"))
        chunks = ingestor.process_directory(dir_path)
        if chunks:
            ingestor.create_vector_db(chunks)
            print("--- Hoàn tất khởi tạo! ---")
        else:
            print("--- Không tìm thấy file hợp lệ! ---")

if __name__ == "__main__":
    # Thư mục chứa các file văn học
    DOC_DIR = "doc" 
    
    # Kiểm tra và Ingest nếu thư mục tồn tại
    if os.path.exists(DOC_DIR) and os.listdir(DOC_DIR):
        init_system(DOC_DIR)
        
        # Cần khởi tạo agent sau khi database đã được tạo
        agent = LiteratureAgent(os.getenv("OPENAI_API_KEY"))
        
        history = [{"role": "system", "content": SYSTEM_PROMPT}]
        print("\nVietLit AI Agent đã sẵn sàng.")
        
        while True:
            user_input = input("\nBạn hỏi: ")
            if user_input.lower() in ['exit', 'quit']: break
            
            history.append({"role": "user", "content": user_input})
            answer = chat_loop(history)
            
            # Ghi log lịch sử
            log_conversation(user_input, answer)
            
            history.append({"role": "assistant", "content": answer})
            print(f"\nAI: {answer}")
    else:
        print(f"Vui lòng tạo thư mục '{DOC_DIR}' và để các file PDF/DOCX văn học vào đó.")
