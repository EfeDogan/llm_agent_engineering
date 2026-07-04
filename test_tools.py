from agent.tools import (
    call_medical_team,
    call_security_team,
    lockdown_area,
    log_incident,
    notify_operator
)


def test_all_tools():
    print("=" * 70)
    print("GÜN 3 TESTİ - Mock Tool Fonksiyonları")
    print("=" * 70)
    
    print("\n[1] call_medical_team testi...")
    result1 = call_medical_team(
        severity="kritik",
        location="Bölge A - Hangar 3 girişi",
        description="1 kişi bilinci kapalı, araç altında"
    )
    assert result1["success"] == True
    print(f"  ✓ Başarılı - Team ID: {result1['team_id']}")
    
    print("\n[2] call_security_team testi...")
    result2 = call_security_team(
        threat_level="orta",
        location="Bölge C - Çit hattı",
        description="Şüpheli şahıs gözlem yapıyor"
    )
    assert result2["success"] == True
    print(f"  ✓ Başarılı - Team ID: {result2['team_id']}")
    
    print("\n[3] lockdown_area testi...")
    result3 = lockdown_area(
        area_id="Bölge A",
        reason="Kurtarma operasyonu"
    )
    assert result3["success"] == True
    print(f"  ✓ Başarılı - Lockdown ID: {result3['lockdown_id']}")
    
    print("\n[4] log_incident testi...")
    event_data = {
        "event_id": "EVT-001",
        "timestamp": "2026-07-02T14:32:15",
        "event_type": "kaza",
        "location": "Bölge A"
    }
    result4 = log_incident(
        event_data=event_data,
        risk_level="kritik",
        actions_taken=["Sağlık ekibi çağrıldı", "Bölge karantinaya alındı"]
    )
    assert result4["success"] == True
    print(f"  ✓ Başarılı - Log ID: {result4['log_id']}")
    
    print("\n[5] notify_operator testi...")
    result5 = notify_operator(
        message="Kritik kaza, sağlık ekibi yönlendirildi",
        priority="acil"
    )
    assert result5["success"] == True
    print(f"  ✓ Başarılı - Notification ID: {result5['notification_id']}")
    
    print("\n" + "=" * 70)
    print("TÜM TOOL TESTLERİ BAŞARILI")
    print("=" * 70)
    print("\nSonraki adım: Gün 4 - LangChain tool entegrasyonu")


if __name__ == "__main__":
    test_all_tools()
