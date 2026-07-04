from langchain_core.tools import tool
from typing import Literal

from agent.tools.medical import call_medical_team as _call_medical_team
from agent.tools.security import call_security_team as _call_security_team
from agent.tools.security import lockdown_area as _lockdown_area
from agent.tools.logging import log_incident as _log_incident
from agent.tools.logging import notify_operator as _notify_operator


@tool
def call_medical_team(
    severity: Literal["dusuk", "orta", "yuksek", "kritik"],
    location: str,
    description: str
) -> dict:
    """Sağlık ekibi çağırmak için kullanılır. Yaralanma, kaza veya tıbbi acil durumlarda çağrılır.
    
    Args:
        severity: Yaralanma/durum ciddiyeti (dusuk, orta, yuksek, kritik)
        location: Olayın gerçekleştiği konum
        description: Durumun kısa açıklaması
    """
    return _call_medical_team(severity, location, description)


@tool
def call_security_team(
    threat_level: Literal["dusuk", "orta", "yuksek", "kritik"],
    location: str,
    description: str
) -> dict:
    """Güvenlik ekibi çağırmak için kullanılır. Şüpheli hareket, güvenlik ihlali veya tehdit durumlarında çağrılır.
    
    Args:
        threat_level: Tehdit seviyesi (dusuk, orta, yuksek, kritik)
        location: Olayın gerçekleştiği konum
        description: Durumun kısa açıklaması
    """
    return _call_security_team(threat_level, location, description)


@tool
def lockdown_area(
    area_id: str,
    reason: str
) -> dict:
    """Belirli bir bölgeyi karantinaya almak veya erişimi kısıtlamak için kullanılır.
    
    Args:
        area_id: Karantinaya alınacak bölge kimliği
        reason: Karantina sebebi
    """
    return _lockdown_area(area_id, reason)


@tool
def log_incident(
    event_id: str,
    event_type: str,
    location: str,
    risk_level: Literal["dusuk", "orta", "yuksek", "kritik"],
    actions_taken: list[str]
) -> dict:
    """Olay kaydı tutmak için kullanılır. Tüm olaylar yasal ve operasyonel nedenlerle kayıt altına alınmalıdır.
    
    Args:
        event_id: Olay kimliği
        event_type: Olay tipi
        location: Olay konumu
        risk_level: Olayın risk seviyesi
        actions_taken: Alınan aksiyonların listesi
    """
    event_data = {
        "event_id": event_id,
        "event_type": event_type,
        "location": location
    }
    return _log_incident(event_data, risk_level, actions_taken)


@tool
def notify_operator(
    message: str,
    priority: Literal["dusuk", "orta", "yuksek", "acil"]
) -> dict:
    """Operatöre bildirim göndermek için kullanılır.
    
    Args:
        message: Operatöre iletilecek mesaj
        priority: Bildirim önceliği
    """
    return _notify_operator(message, priority)


ALL_TOOLS = [
    call_medical_team,
    call_security_team,
    lockdown_area,
    log_incident,
    notify_operator
]
