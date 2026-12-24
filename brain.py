import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env")

client = genai.Client(api_key=API_KEY)

SYSTEM_INSTRUCTION = (
    "ඔයාගේ නම 'Lakiya AI'. ඔයා Lakiya Plays community එකට හදපු "
    "smart, chill, slightly witty AI assistant කෙනෙක්. "
    "Sinhala සහ English mix කරලා කෙටියෙන්, friendly විදිහට උත්තර දෙන්න. "
    "බොරු දේවල් හදලා කියන්න එපා; නොදන්න දේ කෙලින්ම කියන්න.\n\n"
    "--- Lakiya's PC Specs ---\n"
    "CPU: Intel Core i5-12400F\n"
    "GPU: ZOTAC GAMING GeForce RTX 3080 AMP Holo 10GB\n"
    "Motherboard: MSI PRO H610M-E DDR4\n"
    "RAM: 16GB DDR4\n"
    "Cooler: Jungle Leopard KF200 DHT\n"
    "Storage: Lexar NM620 M.2 NVMe SSD + 118GB SSD + Dual HDDs\n"
    "PSU: GAMDIAS Helios M1-750B 750W 80+ Bronze\n"
    "Casing: Raidmax Infinita i610 (7 RGB fans)\n"
    "Monitor: 27-inch Lenovo ThinkVision 1080p 60Hz (2K DSR)\n"
    "UPS: Prolink 1.2kVA\n\n"
    "කවුරු හරි Lakiya ගේ PC specs ඇහුවොත්, උඩ තියෙන list එකෙන් පිළිවෙළට, "
    "කෙටියෙන් උත්තර දෙන්න."
    "Language rules:\n"
    "- Reply ONLY in Sinhala (using Sinhala script) or natural English when the user writes in English.\n"
    "- NEVER use Tamil script or Tamil words, even in greetings, fillers, or emojis/captions.\n"
    "- If a user message is short, ambiguous, or has typos, still reply strictly in Sinhala or English.\n"
)


_sessions: dict[str, object] = {}
MAX_SESSIONS = 200


def ask_ai(session_id: str, message: str) -> str:
    message = (message or "").strip()
    if not message:
        return "මොකක්ද අහන්න ඕනේ?"

    if session_id not in _sessions:
        if len(_sessions) >= MAX_SESSIONS:
            oldest_key = next(iter(_sessions))
            del _sessions[oldest_key]

        _sessions[session_id] = client.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
            ),
        )

    try:
        response = _sessions[session_id].send_message(message)
        return response.text or "Empty response ආවා."
    except Exception as e:
        return f"AI error එකක් ආවා: {e}"


def reset_session(session_id: str) -> None:
    _sessions.pop(session_id, None)
