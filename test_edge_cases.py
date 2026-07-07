import json
import sys
from datetime import datetime
from agent.core import DefenseAgent


def test_edge_cases():
    agent = DefenseAgent()

    print("=" * 70)
    print("GÜN 9 - EDGE CASE TESTLERİ")
    print("=" * 70)

    print("\n[1] Ollama bağlantısı kontrol ediliyor...")
    if not agent.health_check():
        print("HATA: Ollama bağlantısı kurulamadı!")
        print("  - Ollama çalışıyor mu? (ollama serve)")
        print("  - llama3.1:8b modeli indirilmiş mi? (ollama pull llama3.1:8b)")
        sys.exit(1)
    print("  ✓ Bağlantı başarılı")

    print("\n[2] Edge case senaryoları yükleniyor...")
    with open("mock_data/edge_cases.json", "r", encoding="utf-8") as f:
        edge_cases = json.load(f)
    print(f"  ✓ {len(edge_cases)} senaryo yüklendi")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"edge_case_results_{timestamp}.json"

    results = {
        "test_session": timestamp,
        "total_tests": len(edge_cases),
        "completed": 0,
        "errors": 0,
        "results": []
    }

    for i, case in enumerate(edge_cases, 1):
        print(f"\n{'='*70}")
        print(f"TEST {i}/{len(edge_cases)}: {case['test_id']} - {case['description']}")
        print(f"Kategori: {case['category']}")
        print(f"Beklenen Davranış: {case['expected_behavior']}")
        print(f"{'='*70}")

        print("\nOlay Detayları:")
        for key, value in case['event_data'].items():
            print(f"  {key}: {value}")

        print("\n" + "-" * 70)
        print("ANALİZ BAŞLATILIYOR...")
        print("-" * 70)

        test_result = {
            "test_id": case['test_id'],
            "category": case['category'],
            "description": case['description'],
            "expected_behavior": case['expected_behavior'],
            "event_data": case['event_data'],
            "timestamp": datetime.now().isoformat(),
            "status": None,
            "output": None,
            "error": None
        }

        try:
            output = agent.analyze_event(case['event_data'])
            print(output)

            test_result["status"] = "completed"
            test_result["output"] = output
            results["completed"] += 1

        except Exception as e:
            print(f"\n[HATA] {str(e)}")

            test_result["status"] = "error"
            test_result["error"] = str(e)
            results["errors"] += 1

        results["results"].append(test_result)

        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        print("\n" + "-" * 70)

        if i < len(edge_cases):
            response = input("\nDevam etmek için Enter'a basın (çıkmak için 'q'): ")
            if response.lower() == 'q':
                print(f"\n[INFO] Test erken sonlandırıldı. Sonuçlar {log_file} dosyasına kaydedildi.")
                break

    print(f"\n{'='*70}")
    print("TEST ÖZETİ")
    print(f"{'='*70}")
    print(f"Toplam test: {len(results['results'])}")
    print(f"Başarılı: {results['completed']}")
    print(f"Hatalı: {results['errors']}")
    print(f"Log dosyası: {log_file}")
    print(f"{'='*70}")


if __name__ == "__main__":
    test_edge_cases()
