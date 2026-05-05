# Lab 19: So sánh Flat RAG và GraphRAG trong Phân tích Văn học Việt Nam
**Học viên:** Đào Quang Thắng - 030  
**Khóa học/Lab:** Lab Day 19  
**Repository:** [https://github.com/thagn123/Lab-19-DaoQuangThang-030](https://github.com/thagn123/Lab-19-DaoQuangThang-030)

---

## 📖 Giới thiệu Dự án
Dự án này là một phiên bản triển khai hoàn chỉnh của hệ thống **Retrieval-Augmented Generation (RAG)**, được thiết kế đặc biệt để phân tích các tác phẩm văn học Việt Nam nổi tiếng như *"Chị Dậu" (Tắt đèn)* và *"Vợ nhặt"*.

Mục tiêu chính của bài Lab là đánh giá, chứng minh và **so sánh hiệu suất giữa 2 kiến trúc RAG**:
1. **Flat RAG (Vector RAG):** Sử dụng FAISS Vector Database và OpenAI Embeddings để tìm kiếm các đoạn văn bản (chunks) gần nghĩa với câu hỏi dựa trên độ tương đồng cosine.
2. **GraphRAG:** Sử dụng mô hình đồ thị tri thức (Knowledge Graph) mạnh mẽ. Thay vì tìm kiếm văn bản đơn thuần, hệ thống trích xuất các **Entities** (Thực thể: Nhân vật, Địa điểm, Sự kiện) và **Relations** (Quan hệ) để xây dựng mạng lưới tri thức bằng `NetworkX`. Khi có câu hỏi, hệ thống map các seed nodes và duyệt đồ thị bằng thuật toán **BFS 2-hop** để bắt các luồng thông tin phức tạp và ẩn sâu.

## 🚀 Tính năng Nổi bật
- **Bất đồng bộ (Async):** Xử lý trích xuất song song (AsyncOpenAI) toàn bộ 670 chunks dữ liệu thực tế thành hơn 4,400 Triples chỉ trong ~2 phút.
- **Tối ưu Chi phí:** Hoạt động hoàn hảo với `gpt-4o-mini`, lược bỏ các framework nặng (như Langchain-Graph hoặc Neo4j), tối giản hóa quy trình trích xuất và truy vấn.
- **Interactive Visualization:** Hỗ trợ render Knowledge Graph theo dạng HTML tương tác (kéo-thả) bằng `pyvis`, giúp trình bày sinh động mạng lưới quan hệ phức tạp của văn học Việt Nam.
- **Evaluation Pipeline:** Tự động đánh giá benchmark trên 20 câu hỏi cài sẵn.

---

## 📂 Cấu trúc Thư mục

```text
📦 project/
 ┣ 📂 db/                # Lưu trữ FAISS Vector Database gốc
 ┣ 📂 doc/               # Các tài liệu PDF thô (Chí Phèo, Vợ Nhặt, Tắt Đèn)
 ┣ 📂 outputs/           # File lưu Graph (JSON, GraphML) và file HTML Visualization
 ┣ 📂 scripts/           # Scripts thực thi tự động hóa
 ┃ ┣ 📜 build_graph.py         # Engine Async build đồ thị từ 100% Data FAISS
 ┃ ┣ 📜 demo_visualization.py  # Visualize đồ thị quy mô nhỏ (Demo)
 ┃ ┣ 📜 run_evaluation.py      # Chạy Benchmark đánh giá
 ┃ ┣ 📜 run_query.py           # Chatbot Interactive CLI
 ┃ ┗ 📜 visualize_real_data.py # Vẽ HTML Graph từ data thật
 ┣ 📂 src/               # Core Logic Modular
 ┃ ┣ 📂 agent/           # Agent Logic
 ┃ ┣ 📂 evaluation/      # Dataset & Evaluator Module
 ┃ ┣ 📂 graph/           # Trái tim của GraphRAG (Triples, Retriever, Builder)
 ┃ ┣ 📂 ingestion/       # Xử lý PDF/DOCX thành Chunks
 ┃ ┣ 📂 rag/             # Flat RAG & Graph RAG pipelines
 ┃ ┣ 📂 retrieval/       # Base Retriever
 ┃ ┗ 📂 utils/           # Utilities, Loggers
 ┣ 📜 .env.example       # Template API Keys
 ┣ 📜 README.md          # Bạn đang ở đây
 ┗ 📜 requirements.txt   # Thư viện
```

---

## ⚙️ Hướng dẫn Cài đặt & Sử dụng

### 1. Cài đặt môi trường
Hệ thống yêu cầu `Python 3.10+`.
```bash
pip install -r requirements.txt
```

### 2. Cấu hình API Key
Tạo file `.env` từ file mẫu:
```bash
cp .env.example .env
```
Mở `.env` và cập nhật OpenAI API Key của bạn:
```env
OPENAI_API_KEY=sk-proj-...
```

### 3. Quy trình Thực thi

**A. Xây dựng Knowledge Graph từ dữ liệu thật:**
Lệnh này sẽ quét toàn bộ FAISS Vector DB, gọi Async LLM để trích xuất Triples và lưu vào thư mục `outputs/`.
```bash
python scripts/build_graph.py
```

**B. Chatbot Tương tác (Hỏi & Đáp):**
Chat với tác phẩm văn học thông qua Flat RAG và GraphRAG.
```bash
python scripts/run_query.py
```

**C. Visualization Đồ thị:**
Phân tích 5 câu hỏi trọng điểm, in ra diễn giải truy xuất và xuất file HTML tương tác. (Mở các file `.html` trong thư mục `outputs/` bằng Chrome/Edge).
```bash
python scripts/visualize_real_data.py
```

**D. Đánh giá hệ thống (Evaluation):**
Chạy benchmark với bộ câu hỏi test và lưu kết quả CSV.
```bash
python scripts/run_evaluation.py
```

---

## 📊 So sánh Kết quả (Flat RAG vs GraphRAG)
Dựa trên quan sát trực quan từ `visualize_real_data.py`:
- **Flat RAG** thường xuyên gặp khó khăn với những câu hỏi nhân quả xa (Multi-hop Reasoning) do Vector không nắm bắt được chuỗi hành động dài. Nếu Chunk không chứa đủ text trực tiếp, nó sẽ không trả lời được.
- **GraphRAG** kết nối mượt mà từ *(Nhân vật A)* -> *(Hành động X)* -> *(Hậu quả Y)* -> *(Nhân vật B)*, trả về bối cảnh ngữ nghĩa (Subgraph) đầy đủ và chính xác cao hơn hẳn. Do đó, mô hình giảm thiểu hoàn toàn hiện tượng Hallucination.

---
*Developed with ❤️ for Lab 19.*
