import json
import re
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import ValidationError

from config import settings
from agent.prompts.system_prompt import SYSTEM_PROMPT, build_analysis_prompt
from agent.tools.langchain_tools import ALL_TOOLS
from agent.schemas import EventAnalysis
from agent.summarizer import (
    validate_summary,
    validate_risk_factors,
    validate_event_id,
    generate_event_id,
    remove_turkish_chars,
)


class DefenseAgent:
    def __init__(self):
        self.llm = ChatOllama(
            base_url=settings.ollama_base_url,
            model=settings.model_name,
            temperature=settings.temperature,
            num_predict=settings.max_tokens,
        )
        self.system_prompt = SYSTEM_PROMPT
        self.tools = {tool.name: tool for tool in ALL_TOOLS}
        self.tool_aliases = {
            "call_emergency_team": "call_medical_team",
            "call_ambulance": "call_medical_team",
            "call_medic": "call_medical_team",
            "call_fire_department": "call_security_team",
            "call_police": "call_security_team",
            "call_guard": "call_security_team",
            "lock_area": "lockdown_area",
            "lockdown_zone": "lockdown_area",
            "create_log": "log_incident",
            "record_incident": "log_incident",
            "send_notification": "notify_operator",
            "alert_operator": "notify_operator",
        }
        self.injury_keywords = [
            "yaralanma", "yaralandı", "yaralı", "düştü", "kanama",
            "hareketsiz", "sıkışmış", "bilinç kaybı", "bayıldı"
        ]

    def analyze_event(self, event_data: dict) -> str:
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=build_analysis_prompt(event_data)),
        ]
        
        response = self.llm.invoke(messages)
        content = response.content
        
        print("\n[AGENT] Model yanıtı alındı, tool'lar çalıştırılıyor...")
        content = self._execute_tools_from_json(content, event_data)
        
        return content

    def _execute_tools_from_json(self, content: str, event_data: dict) -> str:
        try:
            json_match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
            if not json_match:
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
            
            if json_match:
                json_str = json_match.group(1) if '```json' in json_match.group(0) else json_match.group(0)
                json_str = re.sub(r'//.*?$', '', json_str, flags=re.MULTILINE)
                json_str = re.sub(r'/\*.*?\*/', '', json_str, flags=re.DOTALL)
                data = json.loads(json_str)
                
                self._post_process_json(data, event_data)
                self._translate_location(data)
                self._enforce_risk_level(data, event_data)
                self._enforce_medical_team(data, event_data)
                self._enforce_lockdown_area(data, event_data)
                
                try:
                    validated = EventAnalysis.model_validate(data)
                    print(f"\n[VALID] JSON doğrulandı: {validated.event_id}")
                    data = validated.model_dump()
                except ValidationError as e:
                    print(f"\n[HATA] JSON doğrulama hatası: {e}")
                
                if "actions" in data:
                    tool_results = []
                    actions_taken = []
                    
                    for action in data["actions"]:
                        tool_name = action.get("tool_called")
                        if tool_name:
                            if "|" in tool_name:
                                tool_name = tool_name.split("|")[0].strip()
                            
                            if tool_name not in self.tools and tool_name in self.tool_aliases:
                                original_name = tool_name
                                tool_name = self.tool_aliases[tool_name]
                                print(f"\n[ALIAS] {original_name} -> {tool_name} olarak eşleştirildi")
                                action["tool_called"] = tool_name
                            
                            if tool_name in self.tools:
                                print(f"\n[TOOL] {tool_name} çağrılıyor...")
                                try:
                                    location = data.get("location", "") or event_data.get('location', 'Belirtilmemiş')
                                    
                                    if tool_name == "call_medical_team":
                                        result = self.tools[tool_name].invoke({
                                            "severity": data.get("risk_assessment", {}).get("risk_level", "orta"),
                                            "location": location,
                                            "description": action.get("description", "")
                                        })
                                    elif tool_name == "call_security_team":
                                        result = self.tools[tool_name].invoke({
                                            "threat_level": data.get("risk_assessment", {}).get("risk_level", "orta"),
                                            "location": location,
                                            "description": action.get("description", "")
                                        })
                                    elif tool_name == "lockdown_area":
                                        result = self.tools[tool_name].invoke({
                                            "area_id": location,
                                            "reason": action.get("description", "")
                                        })
                                    elif tool_name == "log_incident":
                                        result = self.tools[tool_name].invoke({
                                            "event_id": data.get("event_id", "N/A"),
                                            "event_type": data.get("event_type", "N/A"),
                                            "location": location,
                                            "risk_level": data.get("risk_assessment", {}).get("risk_level", "orta"),
                                            "actions_taken": actions_taken
                                        })
                                    elif tool_name == "notify_operator":
                                        result = self.tools[tool_name].invoke({
                                            "message": data.get("summary", ""),
                                            "priority": "acil" if data.get("risk_assessment", {}).get("risk_level") == "kritik" else "yuksek"
                                        })
                                    else:
                                        continue
                                    
                                    tool_results.append({
                                        "tool": tool_name,
                                        "success": result.get("success", False),
                                        "response": result.get("response", ""),
                                        "id": result.get("team_id") or result.get("lockdown_id") or result.get("log_id") or result.get("notification_id", "")
                                    })
                                    actions_taken.append(action.get("description", ""))
                                    
                                except Exception as e:
                                    print(f"  HATA: {e}")
                                    tool_results.append({
                                        "tool": tool_name,
                                        "success": False,
                                        "error": str(e)
                                    })
                            else:
                                print(f"\n[UYARI] Bilinmeyen tool: {tool_name} (çağrılamadı)")
                    
                    if tool_results:
                        data["tool_execution_results"] = tool_results
                        updated_json = json.dumps(data, ensure_ascii=False, indent=2)
                        
                        if '```json' in content:
                            content = re.sub(
                                r'```json\s*.*?\s*```',
                                f'```json\n{updated_json}\n```',
                                content,
                                flags=re.DOTALL
                            )
                        else:
                            content = f"```json\n{updated_json}\n```"
                        
                        print(f"\n[AGENT] {len(tool_results)} tool başarıyla çalıştırıldı")
                        
        except json.JSONDecodeError as e:
            print(f"\n[AGENT] JSON parse hatası: {e}")
        except Exception as e:
            print(f"\n[AGENT] Beklenmeyen hata: {e}")
        
        return content

    def _post_process_json(self, data: dict, event_data: dict) -> None:
        timestamp = event_data.get("timestamp", "")
        
        event_id = data.get("event_id", "")
        id_validation = validate_event_id(event_id, timestamp)
        if not id_validation["valid"]:
            new_id = generate_event_id(timestamp)
            print(f"\n[DÜZELT] event_id: '{event_id}' -> '{new_id}'")
            data["event_id"] = new_id
        
        summary = data.get("summary", "")
        summary_validation = validate_summary(summary)
        if not summary_validation["valid"]:
            print(f"\n[UYARI] Özet kalite sorunu: {summary_validation['issues']}")
        
        risk_factors = data.get("risk_assessment", {}).get("risk_factors", [])
        if risk_factors:
            rf_validation = validate_risk_factors(risk_factors)
            if not rf_validation["valid"]:
                print(f"\n[DÜZELT] risk_factors Türkçe karakter: {rf_validation['issues']}")
                data["risk_assessment"]["risk_factors"] = rf_validation["corrected"]

    def _translate_location(self, data: dict) -> None:
        location = data.get("location", "")
        
        translations = {
            "zone": "Bölge",
            "hangar": "Hangar",
            "warehouse": "Depo",
            "workshop": "Atölye",
            "office": "Ofis",
            "parking": "Otopark",
            "corridor": "Koridor",
            "entrance": "Giriş",
            "exit": "Çıkış",
        }
        
        for eng, tr in translations.items():
            if eng.lower() in location.lower():
                location = location.replace(eng, tr).replace(eng.capitalize(), tr)
        
        if location != data.get("location", ""):
            print(f"\n[DÜZELT] Location çevrildi: '{data.get('location')}' -> '{location}'")
            data["location"] = location

    def _enforce_risk_level(self, data: dict, event_data: dict) -> None:
        event_type = event_data.get("event_type", "").lower()
        additional_info = event_data.get("additional_info", "").lower()
        
        critical_keywords = ["patlama", "yangın", "kimyasal", "sızıntı"]
        has_critical = any(kw in event_type or kw in additional_info for kw in critical_keywords)
        
        if has_critical:
            current_risk = data.get("risk_assessment", {}).get("risk_level", "")
            if current_risk != "kritik":
                print(f"\n[DÜZELT] Patlama/yangın/kimyasal tespit edildi, risk seviyesi KRİTİK yapıldı (önceki: {current_risk})")
                data["risk_assessment"]["risk_level"] = "kritik"

    def _enforce_medical_team(self, data: dict, event_data: dict) -> None:
        additional_info = event_data.get("additional_info", "").lower()
        person_count_raw = event_data.get("person_count", 0)
        
        try:
            person_count = int(person_count_raw)
        except (ValueError, TypeError):
            person_count = 1
        
        has_injury = any(kw in additional_info for kw in self.injury_keywords)
        
        if has_injury and person_count > 0:
            tool_names = [a.get("tool_called") for a in data.get("actions", [])]
            if "call_medical_team" not in tool_names:
                print("\n[DÜZELT] Yaralanma tespit edildi, call_medical_team otomatik eklendi")
                data["actions"].insert(0, {
                    "action_type": "saglik",
                    "priority": 1,
                    "description": "Yaralanma tespit edildi - otomatik eklendi",
                    "tool_called": "call_medical_team"
                })
        
        elif person_count == 0:
            original_actions = data.get("actions", [])
            filtered_actions = [a for a in original_actions if a.get("tool_called") != "call_medical_team"]
            if len(filtered_actions) < len(original_actions):
                print("\n[DÜZELT] person_count: 0, call_medical_team kaldırıldı")
                data["actions"] = filtered_actions

    def _enforce_lockdown_area(self, data: dict, event_data: dict) -> None:
        risk_level = data.get("risk_assessment", {}).get("risk_level", "")
        if risk_level in ["kritik", "yuksek"]:
            tool_names = [a.get("tool_called") for a in data.get("actions", [])]
            if "lockdown_area" not in tool_names:
                print("\n[DÜZELT] Kritik/Yüksek risk, lockdown_area otomatik eklendi")
                data["actions"].append({
                    "action_type": "guvenlik",
                    "priority": len(data["actions"]) + 1,
                    "description": "Bölge karantinaya alınmalı - otomatik eklendi",
                    "tool_called": "lockdown_area"
                })

    def health_check(self) -> bool:
        try:
            messages = [HumanMessage(content="Merhaba, hazır mısın?")]
            response = self.llm.invoke(messages)
            return bool(response.content)
        except Exception:
            return False
