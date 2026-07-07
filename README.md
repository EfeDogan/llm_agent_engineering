# Savunma Sanayi Karar Destek Sistemi

Video analiz sisteminden gelen olay verilerini analiz eden, risk değerlendirmesi yapan ve otomatik aksiyon önerileri sunan bir karar destek sistemi.

## 🎯 Proje Amacı

Savunma sanayi ve saha operasyonları için yüksek hacimli video verisini analiz ederek:
- Olayları, kişileri ve riskleri tespit etmek
- Kritik olayları zaman damgası ile belirlemek
- Yapılandırılmış JSON formatında risk değerlendirmesi yapmak
- Operatöre uygulanabilir aksiyon önerileri sunmak
- Türkçe özet çıkarmak

## 🏗️ Proje Yapısı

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
│   └── sample_rag_response.json    # Örnek RAG yanıtları
│
├── tests/                          # (Gelecek: Unit testler)
│
├── config.py                       # Ollama ve model ayarları
├── main.py                         # Ana giriş noktası
├── requirements.txt                # Python bağımlılıkları
└── README.md                       # Bu dosya
```

## 🚀 Kurulum

### Gereksinimler

- Python 3.8+
- Ollama (lokal LLM çalıştırma için)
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

## 💻 Kullanım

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

## ✨ Tamamlanan Özellikler

### Gün 1: Sistem Prompt ve Ollama Entegrasyonu
- Türkçe dil desteği
- Sistem prompt'u tasarımı
- Ollama bağlantısı (llama3.1:8b)

### Gün 2: Chain-of-Thought (CoT) Şablonu
- 6 adımlı düşünce zinciri:
  1. Olay Tanımlama
  2. Bağlam Analizi
  3. Risk Faktörleri
  4. Risk Seviyesi Kararı
  5. Aksiyon Planlaması
  6. Özet Formülasyonu
- Risk kriterleri (KRİTİK/YÜKSEK/ORTA/DÜŞÜK)

### Gün 3: Mock Tool Fonksiyonları
- `call_medical_team` - Sağlık ekibi çağırma
- `call_security_team` - Güvenlik ekibi çağırma
- `lockdown_area` - Bölge karantinaya alma
- `log_incident` - Olay kaydı tutma
- `notify_operator` - Operatöre bildirim gönderme

### Gün 4: Hybrid Tool Calling Entegrasyonu
- Python tarafında tool çalıştırma (llama3.1:8b function calling limiti nedeniyle)
- Tool alias mapping (model hayali tool adları uydurursa düzeltme)
- JSON'dan tool çağrısı çıkarma

### Gün 5: RAG Entegrasyonu
- RAG JSON'unu olay listesine çevirme
- Her olay için bağımsız analiz
- Geçmiş olay referansları

### Gün 6: Türkçe Özet Optimizasyonu
- Özet doğrulama (kelime sayısı, jargon kontrolü)
- Risk factors ASCII normalizasyonu
- Event ID otomatik üretimi
- Medical team enforcement (yaralanma varsa otomatik ekleme)

### Gün 7: Pydantic JSON Doğrulama
- Pydantic modelleri (EventAnalysis, RiskAssessment, Action)
- Field validator'lar (risk_level, action_type, tool_called)
- JSON yorum temizleme regex
- Location extraction (olay açıklamasından konum çıkarma)

### Gün 7.5: Prompt İyileştirmeleri
- lockdown_area zorunluluğu (Kritik/Yüksek risk için)
- "VEYA" → "VE" düzeltmesi

## 🔧 Teknolojiler

- **LLM:** llama3.1:8b (Ollama)
- **Framework:** LangChain
- **Validation:** Pydantic v2
- **Language:** Python 3.8+
- **Integration:** Hybrid approach (Python-side tool execution)

## 📊 Test Senaryoları

Sistem 3 farklı senaryoda test edildi:

1. **Forklift Devrilmesi** (KRİTİK)
   - Hareketsiz işçi
   - 4-5/5 tool çağrıldı

2. **Araç Devrilmesi** (KRİTİK)
   - Sürücü sıkışmış
   - 4-5/5 tool çağrıldı

3. **İş Kazası** (KRİTİK)
   - Palet düşmesi, yaralanma
   - 4-5/5 tool çağrıldı

## 🗺️ Yol Haritası

### Tamamlanan
- [x] Gün 1-7: Temel sistem

### Planlanan
- [ ] Gün 8: Retry/Correction mekanizması (JSON parse hataları için)
- [ ] Gün 9: Edge case testleri (bağlam dışı, eksik veri, çelişkili senaryolar)
- [ ] Gün 10: Uçtan uca entegrasyon testi ve jüri demo'su

## 👥 Takım Rolleri

- **Agent & Prompt Engineer:** Sistem beyni, CoT, tool calling, JSON çıktısı
- **RAG Engineer:** Vektör DB, embedding, benzer olay araması
- **Video Analysis Engineer:** Video işleme, olay tespiti, timestamp çıkarma
- **UI/UX Engineer:** Operatör arayüzü, görselleştirme

## 📝 Lisans

Bu proje bir yarışma projesidir.

## 🤝 Katkıda Bulunma

Bu repo yarışma süresince geliştirilmektedir. Yarışma sonrası açık kaynak olarak paylaşılabilir.

---

**Son Güncelleme:** 7 Temmuz 2026  
**Versiyon:** 1.0.0 (Gün 7 tamamlandı)
