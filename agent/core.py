import json
import re
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

from config import settings
from agent.prompts.system_prompt import SYSTEM_PROMPT, build_analysis_prompt
from agent.tools.langchain_tools import ALL_TOOLS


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

    def analyze_event(self, event_data: dict, rag_context: str = "") -> str:
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=build_analysis_prompt(event_data, rag_context)),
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
                data = json.loads(json_str)
                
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
                                    location = event_data.get('location', 'Belirtilmemiş')
                                    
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

    def health_check(self) -> bool:
        try:
            messages = [HumanMessage(content="Merhaba, hazır mısın?")]
            response = self.llm.invoke(messages)
            return bool(response.content)
        except Exception:
            return False
