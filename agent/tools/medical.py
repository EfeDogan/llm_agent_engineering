from datetime import datetime
from typing import Literal


def call_medical_team(
    severity: Literal["dusuk", "orta", "yuksek", "kritik"],
    location: str,
    description: str
) -> dict:
    """
    Sağlık ekibi çağırmak için kullanılır. Yaralanma, kaza veya tıbbi acil durumlarda çağrılır.
    
    Args:
        severity: Yaralanma/durum ciddiyeti (dusuk, orta, yuksek, kritik)
        location: Olayın gerçekleştiği konum (ör: "Bölge A - Hangar 3 girişi")
        description: Durumun kısa açıklaması (ör: "1 kişi bilinci kapalı, araç altında")
    
    Returns:
        dict: Çağrı sonucu ve detaylar
    """
    timestamp = datetime.now().isoformat()
    
    print(f"\n[TOOL CALL] call_medical_team")
    print(f"  Severity: {severity}")
    print(f"  Location: {location}")
    print(f"  Description: {description}")
    print(f"  Timestamp: {timestamp}")
    
    return {
        "success": True,
        "tool_name": "call_medical_team",
        "timestamp": timestamp,
        "severity": severity,
        "location": location,
        "description": description,
        "response": f"Sağlık ekibi {severity} öncelik ile {location} konumuna yönlendirildi. Tahmini varış süresi: 3-5 dakika.",
        "team_id": f"MED-{timestamp.replace(':', '').replace('-', '')[:14]}"
    }
