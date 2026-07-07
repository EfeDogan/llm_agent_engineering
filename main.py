import json
import sys

from agent.core import DefenseAgent
from agent.rag_processor import convert_rag_to_events


def main():
    agent = DefenseAgent()

    print("=" * 60)
    print("SAVUNMA KARAR DESTEK SİSTEMİ - Agent Başlatılıyor")
    print("=" * 60)

    print("\n[1] Ollama bağlantısı kontrol ediliyor...")
    if not agent.health_check():
        print("HATA: Ollama bağlantısı kurulamadı!")
        print("  - Ollama çalışıyor mu? (ollama serve)")
        print("  - llama3.1:8b modeli indirilmiş mi? (ollama pull llama3.1:8b)")
        sys.exit(1)
    print("  ✓ Ollama bağlantısı başarılı")

    print("\n[2] RAG verileri yükleniyor...")
    with open("mock_data/sample_rag_response.json", "r", encoding="utf-8") as f:
        rag_data = json.load(f)
    
    events = convert_rag_to_events(rag_data)
    print(f"  ✓ {len(events)} olay yüklendi")

    for i, event in enumerate(events, 1):
        print(f"\n{'='*60}")
        print(f"OLAY {i}/{len(events)}: '{event['description']}'")
        print(f"  Zaman: {event['timestamp']}")
        print(f"  Detay: {event['additional_info']}")
        print(f"{'='*60}")

        print("\nAnaliz başlatılıyor...")
        print("-" * 60)
        result = agent.analyze_event(event)
        print(result)
        print("-" * 60)


if __name__ == "__main__":
    main()
