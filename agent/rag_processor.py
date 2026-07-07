def convert_rag_to_events(rag_json: dict) -> list[dict]:
    """
    RAG JSON'unu olay listesine çevirir.
    Her RAG result'ını sample_events.json formatına dönüştürür.
    """
    if not rag_json or "results" not in rag_json:
        return []
    
    events = []
    for i, result in enumerate(rag_json["results"], 1):
        metadata = result.get("metadata", {})
        
        event = {
            "event_id": f"RAG-{i:03d}",
            "timestamp": metadata.get("timestamp", ""),
            "event_type": metadata.get("event_type", "bilinmiyor"),
            "location": "Belirtilmemiş",
            "person_count": "Belirtilmemiş",
            "additional_info": result.get("content", ""),
            "description": metadata.get("event_type", "Bilinmeyen olay")
        }
        events.append(event)
    
    return events
