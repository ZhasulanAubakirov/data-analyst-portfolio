"""Шаг 1. Загружает отзывы в базу и размечает их простыми правилами, без AI.

Это точка отсчёта: если AI не лучше списка слов, платить за него незачем.
"""
import pandas as pd
from db import connect, save

GOOD = ["отличн", "супер", "хорош", "понравил", "рекоменд", "красив", "спасибо",
        "довольн", "класс", "прекрасн", "идеальн", "мягк"]
BAD = ["ужас", "плох", "не рекоменд", "не понравил", "отврат", "кошмар", "деньги",
       "спор", "не приш", "порван", "дыр", "брак", "разочаров", "воня", "не совет"]

TOPIC_WORDS = {
    "доставка": ["достав", "не приш", "не получил", "ждал", "посылк", "трек", "почт"],
    "не как на фото": ["фото", "картинк", "не соответств", "описани"],
    "размер": ["размер", "маломер", "большемер", "мал ", "мала", "велик", "больш", "коротк"],
    "продавец": ["продав", "спор"],
    "качество": ["качеств", "ткан", "нитк", "шв", "сшит", "материал", "синтетик", "запах"],
}


def count(text, words):
    return sum(word in text for word in words)


def label(text):
    text = text.lower()
    bad = count(text, BAD)
    # «не понравилось» содержит «понравил», поэтому такие случаи вычитаем
    good = count(text, GOOD) - count(text, ["не рекоменд", "не понравил"])

    if good > bad:
        sentiment = "positive"
    elif bad > good:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    topic = "другое"
    best = 0
    for name, words in TOPIC_WORDS.items():
        if count(text, words) > best:
            best = count(text, words)
            topic = name
    return sentiment, topic


reviews = pd.read_csv("data/reviews.csv")
con = connect()
reviews.to_sql("reviews", con, if_exists="replace", index=False)
save(con, "rules", [(int(r.id), *label(r.review)) for r in reviews.itertuples()])
con.close()
print("Размечено правилами:", len(reviews))
