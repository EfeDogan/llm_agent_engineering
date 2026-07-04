import json
import sys

from agent.core import DefenseAgent


def test_single_cot():
    agent = DefenseAgent()

    print("=" * 70)
    print("GÜN 2 HIZLI TEST - Tek Senaryo CoT Kontrolü")
    print("=" * 70)

    print("\n[1] Ollama bağlantısı kontrol ediliyor...")
    if not agent.health_check():
        print("HATA: Ollama bağlantısı kurulamadı!")
        sys.exit(1)
    print("  ✓ Bağlantı başarılı")

    with open("mock_data/sample_events.json", "r", encoding="utf-8") as f:
        events = json.load(f)

    event = events[0]
    print(f"\n[2] Test senaryosu: {event['description']}")
    print(f"  Konum: {event['location']}")
    print(f"  Detay: {event['additional_info']}")

    print(f"\n{'─'*70}")
    print("MODEL ÇIKTISI (CoT ile):")
    print(f"{'─'*70}\n")

    result = agent.analyze_event(event)
    print(result)

    print(f"\n{'─'*70}")
    print("KONTROL LİSTESİ:")
    print(f"{'─'*70}")

    cot_steps = ["ADIM 1", "ADIM 2", "ADIM 3", "ADIM 4", "ADIM 5", "ADIM 6"]
    for step in cot_steps:
        found = "✓" if step in result else "✗"
        print(f"  {found} {step}")

    print(f"\nÇıktı uzunluğu: {len(result)} karakter")
    print("=" * 70)


if __name__ == "__main__":
    test_single_cot()
