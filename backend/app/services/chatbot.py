import json
import os
import random
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from openai import OpenAI
from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")

CATEGORY_KEYWORDS = {12:("관광지","명소","볼거리","자연"),14:("문화","박물관","미술관","전시"),15:("축제","행사","공연"),25:("코스","여행코스","드라이브"),28:("레포츠","체험","액티비티"),32:("숙박","호텔","펜션","숙소"),38:("쇼핑","시장","기념품"),39:("음식","음식점","맛집","식당","카페","먹거리")}
AREA_KEYWORDS = {"광주":"5","전북":"37","전라북도":"37","전남":"38","전라남도":"38"}
TIME_LABELS = ("오전 10:00","오후 12:30","오후 3:00","오후 6:00")
INSTRUCTIONS = """당신은 광주·전라권 전문 여행 상담사입니다. 자연스러운 한국어로 대화하세요.
사용자가 앞서 말한 여행 기간, 동행인, 이동수단, 관심사, 예산과 제약을 기억하고 후속 답변에 반영하세요.
정보가 부족하면 한 번에 가장 중요한 질문 1~2개만 물어보세요.
제공된 관광 DB 후보에 관한 사실은 후보 데이터만 근거로 사용하고, 없는 운영시간·가격은 단정하지 마세요.
매번 정형화된 코스를 강요하지 말고 질문에 직접 답하세요. 추천할 때는 이유와 현실적인 동선을 설명하세요."""

class ChatbotService:
    def __init__(self, repository, connection: sqlite3.Connection):
        self.repository, self.connection = repository, connection
        self._ensure_memory_table()

    def reply(self, session_id: str, message: str) -> dict:
        normalized = re.sub(r"\s+", " ", message.strip().lower())
        detected_types = self._detect_content_types(normalized)
        detected_area, area_code = self._detect_area(normalized)
        candidates = self.repository.find_all()
        if area_code: candidates = [p for p in candidates if p["area_code"] == area_code]
        picks = self._pick_places(candidates, detected_types or [12,14,39], normalized)
        itinerary = [{"order":i+1,"time_label":TIME_LABELS[i],"place":p,"reason":f'{p["content_type_name"]} 관심사를 반영한 후보예요.'} for i,p in enumerate(picks)]
        response = self._ask_openai(session_id, message, picks)
        self._save_response_id(session_id, response.id)
        return {"session_id":session_id,"answer":response.output_text,"detected_content_types":detected_types,"detected_area":detected_area,"itinerary":itinerary if detected_types else []}

    def forget(self, session_id: str):
        self.connection.execute("DELETE FROM chat_memories WHERE session_id = ?", (session_id,)); self.connection.commit()

    def _ask_openai(self, session_id, message, places):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key: raise RuntimeError("OPENAI_API_KEY가 설정되지 않았습니다.")
        context = [{"name":p["title"],"category":p["content_type_name"],"address":p["address"]} for p in places]
        params = {"model":os.getenv("OPENAI_MODEL","gpt-5.6-luna"),"instructions":INSTRUCTIONS,"input":f"사용자 메시지:\n{message}\n\n관광 DB 후보:\n{json.dumps(context,ensure_ascii=False)}","store":True,"reasoning":{"effort":"low"},"text":{"verbosity":"medium"},"safety_identifier":session_id}
        previous_id = self._get_response_id(session_id)
        if previous_id: params["previous_response_id"] = previous_id
        return OpenAI(api_key=api_key).responses.create(**params)

    def _ensure_memory_table(self):
        self.connection.execute("CREATE TABLE IF NOT EXISTS chat_memories (session_id TEXT PRIMARY KEY, previous_response_id TEXT NOT NULL, updated_at TEXT NOT NULL)"); self.connection.commit()
    def _get_response_id(self, session_id):
        row=self.connection.execute("SELECT previous_response_id FROM chat_memories WHERE session_id=?",(session_id,)).fetchone(); return row["previous_response_id"] if row else None
    def _save_response_id(self, session_id, response_id):
        self.connection.execute("INSERT INTO chat_memories VALUES (?,?,?) ON CONFLICT(session_id) DO UPDATE SET previous_response_id=excluded.previous_response_id,updated_at=excluded.updated_at",(session_id,response_id,datetime.now(timezone.utc).isoformat())); self.connection.commit()
    @staticmethod
    def _detect_content_types(message): return [key for key,words in CATEGORY_KEYWORDS.items() if any(word in message for word in words)]
    @staticmethod
    def _detect_area(message):
        for name,code in AREA_KEYWORDS.items():
            if name in message: return name,code
        return None,None
    @staticmethod
    def _pick_places(candidates, types, message):
        rng=random.Random(sum(map(ord,message))); selected=[]
        for type_id in types:
            matches=[p for p in candidates if p["content_type_id"]==type_id and p not in selected]
            if matches:
                images=[p for p in matches if p["image_url"]]; selected.append(rng.choice(images or matches))
            if len(selected)==len(TIME_LABELS): break
        return selected
