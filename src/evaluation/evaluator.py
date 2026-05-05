import pandas as pd
from src.rag.flat_rag import FlatRAG
from src.rag.graph_rag import GraphRAG
from src.utils.logger import setup_logger
from tqdm import tqdm
import os

logger = setup_logger(__name__)

class Evaluator:
    def __init__(self, flat_rag: FlatRAG, graph_rag: GraphRAG):
        self.flat_rag = flat_rag
        self.graph_rag = graph_rag
        
    def evaluate(self, questions: list[dict], output_file: str):
        results = []
        for q in tqdm(questions, desc="Evaluating"):
            question_text = q['question']
            gold_answer = q['gold_answer']
            
            flat_answer = self.flat_rag.query(question_text)
            graph_res = self.graph_rag.query(question_text)
            graph_answer = graph_res['answer']
            
            results.append({
                "question": question_text,
                "gold_answer": gold_answer,
                "flat_answer": flat_answer,
                "graph_answer": graph_answer,
                "flat_score": "", # Dành cho human/LLM-as-a-judge review sau
                "graph_score": "",
                "notes": ""
            })
            
        df = pd.DataFrame(results)
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        if output_file.endswith('.csv'):
            df.to_csv(output_file, index=False, encoding='utf-8-sig')
        else:
            df.to_json(output_file, orient='records', force_ascii=False, indent=2)
            
        logger.info(f"Đã lưu kết quả đánh giá tại {output_file}")
