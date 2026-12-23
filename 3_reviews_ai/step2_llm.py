"""Шаг 2. Размечает отзывы с помощью AI-модели и сохраняет ответы в базу.

Перед запуском нужен ключ в переменной LLM_API_KEY (как получить - в README).
Если скрипт прервался, запустите ещё раз: готовые отзывы он пропустит.
"""
import json
import os
import time

import pandas as pd
from openai import OpenAI
from db import SENTIMENTS, TOPICS, connect, save

BASE_URL = os.getenv("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash")
BATCH = 20          # отзывов в одном запросе
PAUSE = 7           # секунд между запросами, чтобы не упереться в лимит


def ask(client, prompt, batch):
    """Отправляет пачку отзывов, возвращает список словарей."""
    data = json.dumps(batch, ensure_ascii=False)
    answer = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": prompt},
                  {"role": "user", "content": data}],
    ).choices[0].message.content
    # модель иногда добавляет ```json вокруг ответа, берём только сам список
    return json.loads(answer[answer.index("["):answer.rindex("]") + 1])


def check(answers, batch):
    """Оставляет только правильные ответы: модель может ошибиться в формате."""
    ids = {review["id"] for review in batch}
    good = []
    for a in answers:
        if a.get("id") in ids and a.get("sentiment") in SENTIMENTS:
            topic = a.get("topic") if a.get("topic") in TOPICS else "другое"
            good.append((a["id"], a["sentiment"], topic))
    return good


key = os.getenv("LLM_API_KEY")
if not key:
    raise SystemExit("Нет ключа. Задайте переменную LLM_API_KEY, инструкция в README.")

client = OpenAI(api_key=key, base_url=BASE_URL)
with open("prompt.txt", encoding="utf-8") as f:
    prompt = f.read()

con = connect()
# берём только те отзывы, которых ещё нет в разметке llm
todo = pd.read_sql("""
    SELECT r.id, r.review
    FROM reviews r
    LEFT JOIN labels l ON l.review_id = r.id AND l.method = 'llm'
    WHERE l.review_id IS NULL
    ORDER BY r.id
""", con).to_dict("records")
print("Осталось разметить:", len(todo))

for start in range(0, len(todo), BATCH):
    batch = todo[start:start + BATCH]
    try:
        rows = check(ask(client, prompt, batch), batch)
        save(con, "llm", rows)
        print(f"{start + len(batch)}/{len(todo)}: сохранено {len(rows)} из {len(batch)}")
    except Exception as error:
        # пропускаем пачку, при следующем запуске скрипт к ней вернётся
        print("Ошибка, пачка пропущена:", error)
    time.sleep(PAUSE)

con.close()
