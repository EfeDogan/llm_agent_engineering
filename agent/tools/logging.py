from datetime import datetime
from typing import Literal


def log_incident(
    event_data: dict,
    risk_level: Literal["dusuk", "orta", "yuksek", "kritik"],
    actions_taken: list[str]
) -> dict:
    """
    Olay kaydı tutmak için kullanılır. Tüm olaylar yasal ve operasyonel nedenlerle kayıt altına alınmalıdır.
    
    Args:
        event_data: Olay detaylarını içeren dictionary (event_id, timestamp, event_type, location, vb.)
        risk_level: Olayın risk seviyesi (dusuk, orta, yuksek, kritik)
        actions_taken: Alınan aksiyonların listesi (ör: ["Sağlık ekibi çağrıldı", "Bölge karantinaya alındı"])
    
    Returns:
        dict: Kayıt sonucu ve log ID
    """
    timestamp = datetime.now().isoformat()
    
    print(f"\n[TOOL CALL] log_incident")
    print(f"  Event ID: {event_data.get('event_id', 'N/A')}")
    print(f"  Risk Level: {risk_level}")
    print(f"  Actions Taken: {', '.join(actions_taken)}")
    print(f"  Timestamp: {timestamp}")
    
    log_id = f"LOG-{timestamp.replace(':', '').replace('-', '')[:14]}"
    
    return {
        "success": True,
        "tool_name": "log_incident",
        "timestamp": timestamp,
        "event_data": event_data,
        "risk_level": risk_level,
        "actions_taken": actions_taken,
        "response": f"Olay kayıt altına alındı. Log ID: {log_id}",
        "log_id": log_id
    }


def notify_operator(
    message: str,
    priority: Literal["dusuk", "orta", "yuksek", "acil"]
) -> dict:
    """
    Operatöre bildirim göndermek için kullanılır. Önemli durumlar, acil müdahale gerektiren olaylar veya rutin bilgilendirmeler için kullanılır.
    
    Args:
        message: Operatöre iletilecek mesaj (ör: "Kritik kaza, sağlık ekibi yönlendirildi")
        priority: Bildirim önceliği (dusuk, orta, yuksek, acil)
    
    Returns:
        dict: Bildirim sonucu ve detaylar
    """
    timestamp = datetime.now().isoformat()
    
    print(f"\n[TOOL CALL] notify_operator")
    print(f"  Priority: {priority}")
    print(f"  Message: {message}")
    print(f"  Timestamp: {timestamp}")
    
    notification_id = f"NOTIF-{timestamp.replace(':', '').replace('-', '')[:14]}"
    
    return {
        "success": True,
        "tool_name": "notify_operator",
        "timestamp": timestamp,
        "message": message,
        "priority": priority,
        "response": f"Operatöre {priority} öncelikli bildirim gönderildi: {message}",
        "notification_id": notification_id
    }
