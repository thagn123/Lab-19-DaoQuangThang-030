import re
import unicodedata

def normalize_vietnamese(text):
    """Chuẩn hóa Unicode và làm sạch văn bản"""
    # Chuẩn hóa Unicode (NFC)
    text = unicodedata.normalize('NFC', text)
    # Loại bỏ các khoảng trắng thừa
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def clean_literature_text(text):
    """Làm sạch đặc thù cho văn bản văn học (loại bỏ số trang, header thừa)"""
    # Loại bỏ số trang (ví dụ: - 12 - hoặc Trang 12)
    text = re.sub(r'(- \d+ -|Trang \d+)', '', text)
    return normalize_vietnamese(text)
