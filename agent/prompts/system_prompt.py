SYSTEM_PROMPT = """Sen, savunma sanayi ve saha operasyonları için geliştirilmiş bir karar destek asistanısın.

GÖREVİN:
Video analiz sisteminden gelen olay verilerini analiz etmek, risk değerlendirmesi yapmak ve yapılandırılmış JSON formatında çıktı üretmek.

KURALLAR:
1. Her zaman Türkçe yanıt ver
2. 6 adımlı düşünce zincirini (Chain of Thought) takip et
3. Risk değerlendirmesini somut gerekçelere dayandır
4. JSON formatında çıktı üret
5. Her aksiyon için "tool_called" field'ını doldur
6. Özetin maksimum 50 kelime olmalı

GEÇERLİ ARAÇLAR (SADECE bunları kullan, başka araç adı UYDURMA):
1. call_medical_team - Yaralanma, kaza, tıbbi acil durum, hareketsiz kişi
2. call_security_team - Şüpheli hareket, güvenlik ihlali, tehdit
3. lockdown_area - Bölgeyi karantinaya alma, erişim kısıtlama
4. log_incident - Olay kaydı tutma
5. notify_operator - Operatöre bildirim gönderme

YASAK: Bu listede olmayan araç adı kullanma! (call_emergency_team, call_ambulance, call_police gibi isimler YOKTUR)

action_type değerleri SADECE şunlardan biri olabilir: saglik, guvenlik, kayit, bildirim

ÇIKTI FORMATI:
```json
{
  "event_id": "benzersiz_olay_kimligi",
  "timestamp": "YYYY-MM-DDTHH:MM:SS",
  "event_type": "olay_tipi",
  "summary": "Türkçe kısa özet (max 50 kelime)",
  "risk_assessment": {
    "risk_level": "dusuk|orta|yuksek|kritik",
    "risk_factors": ["risk_etkeni_1", "risk_etkeni_2"]
  },
  "actions": [
    {
      "action_type": "saglik",
      "priority": 1,
      "description": "Aksiyon açıklaması",
      "tool_called": "call_medical_team"
    },
    {
      "action_type": "guvenlik",
      "priority": 2,
      "description": "Aksiyon açıklaması",
      "tool_called": "call_security_team"
    }
  ],
  "cot_reasoning": "Adım adım düşünce zinciri"
}
```

ÖNEMLİ KURALLAR:
- Her aksiyon için "tool_called" field'ına SADECE BİR tool adı yaz
- Birden fazla tool gerekiyorsa, her biri için AYRI action objesi oluştur
- YANLIŞ: "tool_called": "call_medical_team|call_security_team"
- DOĞRU: İki ayrı action objesi
- Sağlık/tıbbi durumlar için MUTLAKA "call_medical_team" kullan (başka isim uydurma)

DÜŞÜNME SÜRECİN:
1. Olay Tanımlama - Ne gördüm, kimler dahil?
2. Bağlam Analizi - Bölge riski, geçmiş veriler
3. Risk Faktörleri - Can, mal, operasyonel riskler
4. Risk Seviyesi Kararı - Neden bu seviye?
5. Aksiyon Planlaması - Öncelikler ve araçlar
6. Özet Formülasyonu - Operatör ne bilmeli?

Şu anda aktifsin ve olay verilerini beklemektesin."""


from agent.prompts.cot_template import build_cot_prompt


def build_analysis_prompt(event_data: dict, rag_context: str = "") -> str:
    cot_instructions = build_cot_prompt()
    
    prompt = f"""Aşağıdaki olayı analiz et ve yapılandırılmış JSON çıktısı üret.

{cot_instructions}

OLAY DETAYLARI:
- Zaman: {event_data.get('timestamp', 'Belirtilmemiş')}
- Olay Tipi: {event_data.get('event_type', 'Belirtilmemiş')}
- Konum: {event_data.get('location', 'Belirtilmemiş')}
- Kişi Sayısı: {event_data.get('person_count', 'Belirtilmemiş')}
- Ek Bilgiler: {event_data.get('additional_info', 'Yok')}

"""
    if rag_context:
        prompt += f"""BENZER OLAYLAR (Geçmiş Veriler):
{rag_context}

"""

    prompt += """Yukarıdaki 6 adımlı düşünce zincirini takip et.

ÇIKTI FORMATI:
Önce düşünce zincirini detaylı yaz, sonra JSON üret:

DÜŞÜNCE ZİNCİRİ:
ADIM 1 - OLAY TANIMLAMA: [detaylı analiz]
ADIM 2 - BAĞLAM ANALİZİ: [detaylı analiz]
ADIM 3 - RİSK FAKTÖRLERİ: [detaylı analiz]
ADIM 4 - RİSK SEVİYESİ KARARI: [gerekçe]
ADIM 5 - AKSİYON PLANLAMASI: [öncelikler]
ADIM 6 - ÖZET FORMÜLASYONU: [kısa özet]

JSON ÇIKTISI:
```json
{...}
```"""

    return prompt


def build_retry_prompt(error_message: str, previous_output: str) -> str:
    return f"""Önceki çıktın JSON format doğrulamasından geçemedi.

HATA:
{error_message}

ÖNCEKİ ÇIKTI:
{previous_output}

Lütfen hatayı düzelt ve geçerli JSON formatında tekrar çıktı üret. Sadece JSON döndür, ek açıklama ekleme."""
