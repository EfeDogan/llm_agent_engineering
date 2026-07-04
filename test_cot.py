import json
import sys

from agent.core import DefenseAgent


def test_cot_quality():
    agent = DefenseAgent()

    print("=" * 70)
    print("GÜN 2 TESTİ - Chain-of-Thought (CoT) Kalite Kontrolü")
    print("=" * 70)

    print("\n[1] Ollama bağlantısı kontrol ediliyor...")
    if not agent.health_check():
        print("HATA: Ollama bağlantısı kurulamadı!")
        sys.exit(1)
    print("  ✓ Bağlantı başarılı")

    with open("mock_data/sample_events.json", "r", encoding="utf-8") as f:
        events = json.load(f)

    test_cases = [
        (events[0], "KRİTİK", "İş kazası - araç devrilmesi"),
        (events[1], "ORTA", "Şüpheli hareket - yasak bölge"),
        (events[3], "DÜŞÜK", "Rutin devriye"),
    ]

    results = []

    for i, (event, expected_risk, description) in enumerate(test_cases, 1):
        print(f"\n{'='*70}")
        print(f"TEST {i}/3: {description}")
        print(f"Beklenen Risk: {expected_risk}")
        print(f"{'='*70}")
        print(f"Olay: {event['event_type']} @ {event['location']}")
        print(f"Detay: {event['additional_info']}")
        print(f"\n{'─'*70}")
        print("MODEL ÇIKTISI:")
        print(f"{'─'*70}\n")

        result = agent.analyze_event(event)
        print(result)

        results.append({
            "event": event,
            "expected_risk": expected_risk,
            "output": result
        })

        print(f"\n{'─'*70}")

    print("\n" + "=" * 70)
    print("TEST SONUÇLARI ÖZETİ")
    print("=" * 70)

    for i, r in enumerate(results, 1):
        print(f"\nTest {i}: {r['event']['description']}")
        print(f"  Beklenen: {r['expected_risk']}")
        print(f"  Çıktı uzunluğu: {len(r['output'])} karakter")

        cot_steps = ["ADIM 1", "ADIM 2", "ADIM 3", "ADIM 4", "ADIM 5", "ADIM 6"]
        found_steps = sum(1 for step in cot_steps if step in r['output'])
        print(f"  CoT adımları: {found_steps}/6 tespit edildi")

    print("\n" + "=" * 70)
    print("DEĞERLENDİRME KRİTERLERİ:")
    print("  ✓ Model 6 adımlı düşünce zincirini takip ediyor mu?")
    print("  ✓ 'Neden?' sorusuna somut gerekçe veriyor mu?")
    print("  ✓ Risk seviyesi gerekçelendirilmiş mi?")
    print("  ✓ Few-shot örneklere benzer yapı kullanıyor mu?")
    print("=" * 70)


if __name__ == "__main__":
    test_cot_quality()
