import os, json, sys
from openai import OpenAI
from dotenv import load_dotenv
from tools import weather_tools, funcs

# Ép terminal sử dụng UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()
client = OpenAI()

def chat_with_llm(messages, tools, max_turns=5):
    """Hàm xử lý chatbot với giới hạn số lượt suy luận (ReAct)"""
    if max_turns <= 0:
        return "Tôi đã thử suy luận quá nhiều lần mà chưa có kết quả cuối cùng. Vui lòng cung cấp thêm thông tin rõ ràng hơn."

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages, 
        tools=tools
    )
    
    msg = response.choices[0].message 
    messages.append(msg)
    
    # Kiểm tra nếu AI muốn gọi công cụ (Action)
    if msg.tool_calls:
        for tool in msg.tool_calls:
            f_name = tool.function.name
            args = json.loads(tool.function.arguments)
            
            # Thought & Action
            print(f"> Thought: AI muốn gọi hàm '{f_name}' với tham số {args}")
            
            if f_name in funcs:
                result = funcs[f_name](**args)
            else:
                result = f"Lỗi: Không tìm thấy công cụ '{f_name}'."
            
            # Observation
            messages.append({
                "role": "tool", 
                "tool_call_id": tool.id, 
                "name": f_name, 
                "content": json.dumps(result)
            })
        
        # Đệ quy cho đến khi có Final Answer hoặc hết lượt
        return chat_with_llm(messages, tools, max_turns - 1) 

    return msg.content 

if __name__ == "__main__":
    # Prompt ReAct chặt chẽ
    REACT_SYSTEM_PROMPT = """
Bạn là trợ lý du lịch thông minh hoạt động theo mô hình ReAct.
Nhiệm vụ của bạn là hỗ trợ người dùng về thời tiết, gợi ý trang phục (outfit) và tìm chuyến bay.

QUY TRÌNH SUY LUẬN:
1. Luôn xác định xem người dùng đã cung cấp đủ thông tin (địa điểm, nhu cầu) chưa.
2. Nếu THIẾU thông tin (ví dụ: không biết đi đâu), hãy HỎI LẠI ngay lập tức. KHÔNG TỰ BỊA ĐỊA ĐIỂM.
3. Nếu ĐỦ thông tin, hãy sử dụng các công cụ được cung cấp để lấy dữ liệu thực tế.
4. Tổng hợp dữ liệu từ kết quả các công cụ để đưa ra câu trả lời cuối cùng. KHÔNG HALLUCINATION.

LƯU Ý: 
- Chỉ gợi ý Outfit sau khi đã biết thời tiết.
- Trả lời bằng tiếng Việt thân thiện, chuyên nghiệp.
"""

    history = [{"role": "system", "content": REACT_SYSTEM_PROMPT}]
    
    print("--- Chatbot ReAct (Thời tiết - Outfit - Chuyến bay) đã sẵn sàng ---")
    print("(Gõ 'exit' để thoát)")

    while True:
        user_input = input("\nBạn: ")
        if user_input.lower() in ["exit", "quit"]: 
            break
        
        history.append({"role": "user", "content": user_input})
        
        # Gọi xử lý
        response = chat_with_llm(history, weather_tools)
        
        # Lưu câu trả lời cuối cùng của trợ lý vào lịch sử
        history.append({"role": "assistant", "content": response})
        
        print(f"\nAI: {response}")
