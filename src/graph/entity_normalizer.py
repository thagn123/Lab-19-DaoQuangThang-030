import re

def normalize_entity(entity: str) -> str:
    """Chuẩn hóa thực thể (lowercase, bỏ dấu ngoặc, xử lý từ nhân xưng)."""
    e = entity.lower().strip()
    e = re.sub(r'[^\w\s]', '', e)
    # Loại bỏ kính ngữ/đại từ nhân xưng dư thừa (Heuristic cho văn học VN)
    e = re.sub(r'^(chị|anh|ông|bà|cậu|mợ|thị|lão|hắn)\s+', '', e)
    return e.strip()

def deduplicate_entities(triples: list[dict]) -> list[dict]:
    """Lọc và thêm trường chuẩn hóa vào danh sách triples."""
    for t in triples:
        t['normalized_subject'] = normalize_entity(t.get('subject', ''))
        t['normalized_object'] = normalize_entity(t.get('object', ''))
    return triples
