# Savunma Sanayi Karar Destek Sistemi

Video analiz sisteminden gelen olay verilerini analiz eden, risk değerlendirmesi yapan ve otomatik aksiyon önerileri sunan bir karar destek sistemi.

## Proje Amacı

Savunma sanayi ve saha operasyonları için yüksek hacimli video verisini analiz ederek:
- Olayları, kişileri ve riskleri tespit etmek
- Kritik olayları zaman damgası ile belirlemek
- Yapılandırılmış JSON formatında risk değerlendirmesi yapmak
- Operatöre uygulanabilir aksiyon önerileri sunmak
- Türkçe özet çıkarmak

## Proje Yapısı

```
llm_agent_competition/
├── agent/                          # Ana agent modülü
│   ├── core.py                     # DefenseAgent sınıfı - ana mantık
│   ├── rag_processor.py            # RAG verisi işleme
│   ├── summarizer.py               # Özet doğrulama ve Türkçe karakter normalizasyonu
│   │
│   ├── prompts/                    # Prompt şablonları
│   │   ├── system_prompt.py        # Sistem prompt'u ve analiz prompt'u
│   │   └── cot_template.py         # 6 adımlı Chain-of-Thought şablonu
│   │
│   ├── schemas/                    # Pydantic veri modelleri
│   │   └── output.py               # EventAnalysis, RiskAssessment, Action modelleri
│   │
│   ├── tools/                      # Mock tool fonksiyonları
│   │   ├── langchain_tools.py      # LangChain tool wrapper'ları
│   │   ├── medical.py              # call_medical_team
│   │   ├── security.py             # call_security_team, lockdown_area
│   │   └── logging.py              # log_incident, notify_operator
│   │
│   └── validators/                 # (Gelecek: Gün 8 retry/correction)
│
├── mock_data/                      # Test verileri
│   ├── sample_events.json          # Örnek olay verileri
│   ├── sample_rag_response.json    # Örnek RAG yanıtları
│   └── edge_cases.json             # Edge case test senaryoları (16 adet)
│
├── tests/                          # (Gelecek: Unit testler)
│
├── config.py                       # Ollama ve model ayarları
├── main.py                         # Ana giriş noktası
├── test_edge_cases.py              # Edge case test scripti
├── requirements.txt                # Python bağımlılıkları
└── README.md                       # Bu dosya
```

## Kurulum

### Gereksinimler

- Python 3.8+
- Ollama 
- llama3.1:8b modeli

### Adımlar

1. **Ollama'yı kur ve başlat:**
   ```bash
   # macOS
   brew install ollama
   
   # Ollama servisini başlat
   ollama serve
   ```

2. **llama3.1:8b modelini indir:**
   ```bash
   ollama pull llama3.1:8b
   ```

3. **Python bağımlılıklarını yükle:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Sistemi çalıştır:**
   ```bash
   python main.py
   ```

## Kullanım

### Temel Kullanım

```python
from agent.core import DefenseAgent
from agent.rag_processor import convert_rag_to_events

# Agent'ı başlat
agent = DefenseAgent()

# RAG verilerini yükle ve olay listesine çevir
with open("mock_data/sample_rag_response.json") as f:
    rag_data = json.load(f)

events = convert_rag_to_events(rag_data)

# Her olayı analiz et
for event in events:
    result = agent.analyze_event(event)
    print(result)
```

### Çıktı Formatı

Sistem aşağıdaki JSON formatında çıktı üretir:

```json
{
  "event_id": "OLAY-20260702-153000",
  "timestamp": "2026-07-02T15:30:00Z",
  "event_type": "forklift_devrilmesi",
  "location": "Depo alanı",
  "summary": "Forklift devrildi, hareketsiz işçi var. Acil müdahale gereklidir.",
  "risk_assessment": {
    "risk_level": "kritik",
    "risk_factors": ["hareketsiz_kisi", "arac_devrilmesi"]
  },
  "actions": [
    {
      "action_type": "saglik",
      "priority": 1,
      "description": "Sağlık ekibi çağrıldı",
      "tool_called": "call_medical_team"
    },
    {
      "action_type": "guvenlik",
      "priority": 2,
      "description": "Güvenlik ekibi çağrıldı",
      "tool_called": "call_security_team"
    },
    {
      "action_type": "guvenlik",
      "priority": 3,
      "description": "Bölge karantinaya alındı",
      "tool_called": "lockdown_area"
    },
    {
      "action_type": "kayit",
      "priority": 4,
      "description": "Olay kayıt altına alındı",
      "tool_called": "log_incident"
    },
    {
      "action_type": "bildirim",
      "priority": 5,
      "description": "Operatöre bildirim gönderildi",
      "tool_called": "notify_operator"
    }
  ],
  "cot_reasoning": "6 adımlı düşünce zinciri özeti",
  "tool_execution_results": [...]
}
```

## Teknolojiler

- **LLM:** llama3.1:8b (Ollama)
- **Framework:** LangChain
- **Validation:** Pydantic v2
- **Language:** Python 3.8+
- **Integration:** Hybrid approach (Python-side tool execution)

## Test

### Normal Senaryolar
```bash
python main.py
```

### Edge Case Testleri
```bash
python test_edge_cases.py
```

Edge case testleri 16 farklı senaryoyu kapsar:
- Eksik veri (timestamp, event_type, location yok)
- Bağlam dışı (metin belgesi, İngilizce, çok kısa)
- Çelişkili veri (rutin + yaralanma, yangın + kişi yok)
- Belirsiz/sınır durumları (şüpheli + tehdit yok, yaralanma + kontrol altında)
- False positive/negative (şaka, arka planda tehlike)

Test sonuçları otomatik olarak `edge_case_results_TIMESTAMP.json` dosyasına kaydedilir.

## Özellikler

- **6 Adımlı Chain-of-Thought:** Olay tanımlama, bağlam analizi, risk faktörleri, risk seviyesi kararı, aksiyon planlaması, özet formülasyonu
- **Hybrid Tool Calling:** Python tarafında tool execution (llama3.1:8b function calling limiti nedeniyle)
- **Pydantic Validation:** JSON format doğrulama, risk_factors ASCII normalizasyonu
- **Enforcement Mekanizmaları:**
  - Medical team: Yaralanma varsa otomatik ekle, person_count: 0 ise kaldır
  - Lockdown area: KRİTİK/YÜKSEK risk ise otomatik ekle
  - Risk level: Patlama/yangın/kimyasal varsa KRİTİK yap
  - Location translation: İngilizce → Türkçe otomatik çeviri
- **Edge Case Handling:** Eksik veri, bağlam dışı, çelişkili senaryolar için robust davranış

## Lisans

Bu proje bir yarışma projesidir.

