COT_TEMPLATE = """DÜŞÜNCE ZİNCİRİ (Chain of Thought) ADIMLARI:

Her olayı analiz ederken aşağıdaki 6 adımı sırayla düşün:

ADIM 1 - OLAY TANIMLAMA
- Ne gördüm? (Olay tipi, konum, zaman)
- Kimler dahil? (Kişi sayısı, durumları)
- Fiziksel ortam nasıl?

ADIM 2 - BAĞLAM ANALİZİ
- Mevcut koşullar riski artırıyor mu?

ADIM 3 - RİSK FAKTÖRLERİ
- Can güvenliği riski var mı?
- Mal/tesis güvenliği riski var mı?
- Operasyonel risk var mı?
- Aciliyet seviyesi nedir?

ADIM 4 - RİSK SEVİYESİ KARARI
- Neden bu seviye? Somut gerekçe göster.

ADIM 5 - AKSİYON PLANLAMASI
- Hangi araçları kullanmalıyım?
- Öncelik sırası nedir?

ADIM 6 - ÖZET FORMÜLASYONU
- Operatör ne bilmeli? (max 50 kelime)

Bu adımları takip et, sonra araçları çağır ve JSON çıktısı üret."""


RISK_CRITERIA = """RİSK SEVİYESİ KRİTERLERİ:

KRİTİK (Acil müdahale 0-5 dk):
- Bilinç kaybı, hareketsiz kişi, ağır yaralanma, kanama
- Yangın, patlama, kimyasal sızıntı
- Silahlı saldırı, rehin alma
- Kritik altyapı hasarı
→ ZORUNLU: call_medical_team + call_security_team + lockdown_area + log_incident + notify_operator

YÜKSEK (Müdahale 5-15 dk):
- Her türlü yaralanma (bilinç açık dahil), duman, küçük çaplı yangın başlangıcı
- Şüpheli paket, bomba ihbarı
- Güvenlik ihlali (çit aşma, izinsiz giriş)
→ ZORUNLU: call_medical_team (yaralanma varsa) + call_security_team + lockdown_area + log_incident + notify_operator

ORTA (İzleme 15-60 dk):
- Sadece şüpheli hareket, keşif davranışı (YARALANMA YOK)
- Ekipman arızası (kritik olmayan, YARALANMA YOK)
- Prosedür ihlali (YARALANMA YOK)
→ ZORUNLU: call_security_team + lockdown_area + log_incident + notify_operator

DÜŞÜK (Kayıt yeterli):
- Rutin operasyonlar, planlı bakım
- Normal personel hareketi, olağan devriye
→ ZORUNLU: log_incident + notify_operator

ÖNEMLİ KURALLAR:
1. "Hareketsiz kişi" veya "bilinç kaybı" varsa risk seviyesi KRİTİK olmalıdır.
2. "Yaralanma", "yaralandı", "yaralı", "düştü", "kanama", "hareketsiz", "sıkışmış" kelimelerinden BİRİ varsa call_medical_team MUTLAKA çağrılmalı (bilinç açık olsa bile, risk ORTA olsa bile).
3. Konum (location) boşsa, olay açıklamasından çıkar ve JSON'daki "location" field'ına yaz.
4. "Patlama", "yangın", "kimyasal sızıntı" varsa risk seviyesi her zaman KRİTİK olmalıdır (ölçek önemli değil).
5. person_count: 0 ise ve yaralanma yoksa, call_medical_team çağırmayabilirsin."""


def build_cot_prompt() -> str:
    return COT_TEMPLATE + "\n\n" + RISK_CRITERIA
