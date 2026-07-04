import json
import sys

from agent.core import DefenseAgent


def test_tool_calling():
    agent = DefenseAgent()

    print("=" * 70)
    print("GÜN 4 TESTİ - LangChain Tool Calling Entegrasyonu")
    print("=" * 70)

    print("\n[1] Ollama bağlantısı kontrol ediliyor...")
    if not agent.health_check():
        print("HATA: Ollama bağlantısı kurulamadı!")
        sys.exit(1)
    print("  ✓ Bağlantı başarılı")

    print("\n[2] Tool'lar yüklendi:")
    for tool_name in agent.tools.keys():
        print(f"  • {tool_name}")

    with open("mock_data/sample_events.json", "r", encoding="utf-8") as f:
        events = json.load(f)

    event = events[0]
    print(f"\n[3] Test senaryosu: {event['description']}")
    print(f"  Konum: {event['location']}")
    print(f"  Detay: {event['additional_info']}")

    print(f"\n{'─'*70}")
    print("ANALİZ BAŞLATILIYOR (Tool Calling aktif)")
    print(f"{'─'*70}\n")

    result = agent.analyze_event(event)
    
    print(f"\n{'─'*70}")
    print("FİNAL ÇIKTI:")
    print(f"{'─'*70}\n")
    print(result)

    print(f"\n{'─'*70}")
    print("TEST TAMAMLANDI")
    print(f"{'─'*70}")


if __name__ == "__main__":
    test_tool_calling()
