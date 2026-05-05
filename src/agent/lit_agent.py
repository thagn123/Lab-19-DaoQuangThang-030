import json
from src.retrieval.searcher import LiteratureSearcher

class LiteratureAgent:
    def __init__(self, api_key):
        self.searcher = LiteratureSearcher(api_key)
        self.api_key = api_key

    def tool_search_literature(self, query):
        """Tool tra cứu tài liệu văn học"""
        raw_docs = self.searcher.search(query)
        compressed_context = self.searcher.rerank_and_compress(query, raw_docs)
        return compressed_context

    def get_tools_definition(self):
        return [
            {
                "type": "function",
                "function": {
                    "name": "search_literature",
                    "description": "Tra cứu thông tin, sự kiện, trích dẫn từ văn bản gốc",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Câu hỏi tra cứu chi tiết"}
                        },
                        "required": ["query"]
                    }
                }
            }
        ]

    def handle_tool_call(self, tool_name, args):
        if tool_name == "search_literature":
            return self.tool_search_literature(args["query"])
        return "Lỗi: Không tìm thấy tool."
