def textualize_triples(triples: list[dict]) -> str:
    """Chuyển đổi danh sách triples thành văn bản tự nhiên dễ đọc cho LLM."""
    if not triples:
        return "Không có thông tin từ đồ thị tri thức."
        
    lines = []
    for t in triples:
        subj = t.get('subject', 'Unknown')
        pred = t.get('predicate', 'related to')
        obj = t.get('object', 'Unknown')
        lines.append(f"- {subj} {pred} {obj}")
        
    return "\n".join(lines)
