from pydantic import BaseModel, Field, field_validator
from typing import Literal


class RiskAssessment(BaseModel):
    risk_level: Literal["dusuk", "orta", "yuksek", "kritik"]
    risk_factors: list[str] = Field(default_factory=list)
    
    @field_validator('risk_factors')
    @classmethod
    def validate_risk_factors(cls, v):
        from agent.summarizer import remove_turkish_chars
        
        issues = []
        corrected = []
        
        for factor in v:
            if any(c in factor for c in "çğıöşüÇĞİÖŞÜ"):
                issues.append(f"Türkçe karakter: '{factor}'")
                corrected.append(remove_turkish_chars(factor).replace(" ", "_"))
            elif " " in factor:
                issues.append(f"Boşluk: '{factor}'")
                corrected.append(factor.replace(" ", "_"))
            else:
                corrected.append(factor)
        
        if issues:
            print(f"\n[DÜZELT] risk_factors: {issues}")
            return corrected
        
        return v


class Action(BaseModel):
    action_type: Literal["saglik", "guvenlik", "kayit", "bildirim"]
    priority: int = Field(ge=1, le=10)
    description: str
    tool_called: Literal[
        "call_medical_team",
        "call_security_team",
        "lockdown_area",
        "log_incident",
        "notify_operator"
    ]


class EventAnalysis(BaseModel):
    event_id: str
    timestamp: str
    event_type: str
    location: str = ""
    summary: str
    
    risk_assessment: RiskAssessment
    actions: list[Action]
    cot_reasoning: str = ""
    
    @field_validator('event_id')
    @classmethod
    def validate_event_id(cls, v):
        if v in ["benzersiz_olay_kimligi", "N/A", ""]:
            raise ValueError("event_id placeholder veya boş")
        if not v.startswith("OLAY-"):
            raise ValueError("event_id 'OLAY-' ile başlamalı")
        return v
    
    @field_validator('summary')
    @classmethod
    def validate_summary(cls, v):
        from agent.summarizer import validate_summary as validate_summary_func
        
        result = validate_summary_func(v, max_words=50)
        if not result["valid"]:
            print(f"\n[UYARI] Özet: {result['issues']}")
        
        return v
