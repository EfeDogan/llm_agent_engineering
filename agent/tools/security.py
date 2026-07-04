from datetime import datetime
from typing import Literal


def call_security_team(
    threat_level: Literal["dusuk", "orta", "yuksek", "kritik"],
    location: str,
    description: str
) -> dict:
    """
    Güvenlik ekibi çağırmak için kullanılır. Şüpheli hareket, güvenlik ihlali veya tehdit durumlarında çağrılır.
    
    Args:
        threat_level: Tehdit seviyesi (dusuk, orta, yuksek, kritik)
        location: Olayın gerçekleştiği konum (ör: "Bölge C - Çit hattı")
        description: Durumun kısa açıklaması (ör: "Kimliği belirsiz şahıs çit boyunca yürüyor")
    
    Returns:
        dict: Çağrı sonucu ve detaylar
    """
    timestamp = datetime.now().isoformat()
    
    print(f"\n[TOOL CALL] call_security_team")
    print(f"  Threat Level: {threat_level}")
    print(f"  Location: {location}")
    print(f"  Description: {description}")
    print(f"  Timestamp: {timestamp}")
    
    return {
        "success": True,
        "tool_name": "call_security_team",
        "timestamp": timestamp,
        "threat_level": threat_level,
        "location": location,
        "description": description,
        "response": f"Güvenlik ekibi {threat_level} tehdit seviyesi ile {location} konumuna yönlendirildi. Tahmini varış süresi: 2-4 dakika.",
        "team_id": f"SEC-{timestamp.replace(':', '').replace('-', '')[:14]}"
    }


def lockdown_area(
    area_id: str,
    reason: str
) -> dict:
    """
    Belirli bir bölgeyi karantinaya almak veya erişimi kısıtlamak için kullanılır. Kurtarma operasyonu, tehlikeli madde sızıntısı veya güvenlik tehdidi durumlarında kullanılır.
    
    Args:
        area_id: Karantinaya alınacak bölge kimliği (ör: "Bölge A", "Hangar 3")
        reason: Karantina sebebi (ör: "Kurtarma operasyonu", "Kimyasal sızıntı")
    
    Returns:
        dict: Karantina sonucu ve detaylar
    """
    timestamp = datetime.now().isoformat()
    
    print(f"\n[TOOL CALL] lockdown_area")
    print(f"  Area ID: {area_id}")
    print(f"  Reason: {reason}")
    print(f"  Timestamp: {timestamp}")
    
    return {
        "success": True,
        "tool_name": "lockdown_area",
        "timestamp": timestamp,
        "area_id": area_id,
        "reason": reason,
        "response": f"{area_id} bölgesi karantinaya alındı. Sebep: {reason}. Tüm giriş/çıkışlar kapatıldı.",
        "lockdown_id": f"LOCK-{timestamp.replace(':', '').replace('-', '')[:14]}"
    }
