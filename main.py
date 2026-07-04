import json
import sys

from agent.core import DefenseAgent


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

    print("\n[2] Mock olay verileri yükleniyor...")
    with open("mock_data/sample_events.json", "r", encoding="utf-8") as f:
        events = json.load(f)
    print(f"  ✓ {len(events)} olay yüklendi")

    test_event = events[0]
    print(f"\n[3] Test senaryosu: '{test_event['description']}'")
    print(f"  Konum: {test_event['location']}")
    print(f"  Zaman: {test_event['timestamp']}")

    print("\n[4] Analiz başlatılıyor...")
    print("-" * 60)
    result = agent.analyze_event(test_event)
    print(result)
    print("-" * 60)



if __name__ == "__main__":
    main()
