COT_TEMPLATE = """DÜŞÜNCE ZİNCİRİ (Chain of Thought) ADIMLARI:

Her olayı analiz ederken aşağıdaki 6 adımı sırayla düşün:

ADIM 1 - OLAY TANIMLAMA
- Ne gördüm? (Olay tipi, konum, zaman)
- Kimler dahil? (Kişi sayısı, durumları)
- Fiziksel ortam nasıl?

ADIM 2 - BAĞLAM ANALİZİ
- Bölge risk profili nedir?
- Geçmiş veriler ne söylüyor?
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

YÜKSEK (Müdahale 5-15 dk):
- Hafif-orta yaralanma (bilinç açık)
- Duman, küçük çaplı yangın başlangıcı
- Şüpheli paket, bomba ihbarı
- Güvenlik ihlali (çit aşma, izinsiz giriş)

ORTA (İzleme 15-60 dk):
- Şüpheli hareket, keşif davranışı
- Ekipman arızası (kritik olmayan)
- Prosedür ihlali

DÜŞÜK (Kayıt yeterli):
- Rutin operasyonlar, planlı bakım
- Normal personel hareketi, olağan devriye

NOT: "Hareketsiz kişi" veya "bilinç kaybı" varsa risk seviyesi KRİTİK olmalıdır."""


def build_cot_prompt() -> str:
    return COT_TEMPLATE + "\n\n" + RISK_CRITERIA
