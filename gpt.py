from datetime import datetime
from zoneinfo import ZoneInfo
from openai import OpenAI

def season_for_month(m: int) -> str:
    if m in (12, 1, 2):
        return "зима"
    if m in (3, 4, 5):
        return "весна"
    if m in (6, 7, 8):
        return "лето"
    return "осень"

def daypart(h: int) -> str:
    if 5 <= h <= 10:
        return "утро"
    if 11 <= h <= 16:
        return "день"
    if 17 <= h <= 22:
        return "вечер"
    return "ночь"

class FortuneGPT:
    def __init__(self, api_key: str, model: str):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate(self, tz: str = "Europe/Tallinn") -> str:
        now = datetime.now(ZoneInfo(tz))
        season = season_for_month(now.month)
        part = daypart(now.hour)

        instructions = (
            "Ты — генератор коротких предсказаний для печенья с предсказанием. "
            "Пиши по-русски. 1–2 предложения + короткий совет в конце (с новой строки). "
            "Тон: умный, доброжелательный, слегка остроумный. Без мистических обещаний и без страшилок. "
            "Длина: до 60 слов. Добавь один уместный эмодзи."
        )

        user_input = (
            f"Сезон: {season}. Время суток: {part}. "
            f"Дата/время: {now:%Y-%m-%d %H:%M} ({tz}). "
            "Сгенерируй одно уникальное предсказание."
        )

        # Responses API — рекомендуемый интерфейс для новых проектов. :contentReference[oaicite:2]{index=2}
        resp = self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=user_input,
        )

        text = (resp.output_text or "").strip()
        return text or "Сегодня удача тихая, но упрямая. ✨\nСовет: сделай одно маленькое дело — и оно потянет остальные."
