"""Шаг 3. Сравнивает разметку с оценками покупателей и собирает отчёт report.md."""
import pandas as pd
import matplotlib.pyplot as plt
from db import SENTIMENTS, connect

con = connect()

accuracy = pd.read_sql("""
    SELECT l.method,
           COUNT(*) AS reviews,
           ROUND(100.0 * AVG(l.sentiment = r.true_sentiment), 1) AS accuracy_pct
    FROM labels l
    JOIN reviews r ON r.id = l.review_id
    GROUP BY l.method
""", con)

# если AI ещё не запускали, строим отчёт по правилам
method = "llm" if "llm" in accuracy["method"].values else "rules"

pairs = pd.read_sql("""
    SELECT r.id, r.review, r.true_sentiment, l.sentiment, l.topic
    FROM labels l
    JOIN reviews r ON r.id = l.review_id
    WHERE l.method = ?
""", con, params=[method])

topics = pd.read_sql("""
    SELECT l.topic,
           COUNT(*) AS reviews,
           ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
    FROM labels l
    JOIN reviews r ON r.id = l.review_id
    WHERE l.method = ? AND r.true_sentiment = 'negative'
    GROUP BY l.topic
    ORDER BY reviews DESC
""", con, params=[method])
con.close()

confusion = pd.crosstab(pairs["true_sentiment"], pairs["sentiment"])
confusion = confusion.reindex(index=SENTIMENTS, columns=SENTIMENTS, fill_value=0)

# ошибки полезно прочитать глазами
errors = pairs[pairs["true_sentiment"] != pairs["sentiment"]]
errors.to_csv("errors.csv", index=False, encoding="utf-8-sig")

chart = topics.sort_values("reviews")
plt.figure(figsize=(8, 3.5))
bars = plt.barh(chart["topic"], chart["reviews"], color="#257de0", height=0.6)
plt.bar_label(bars, padding=4)
plt.title("На что жалуются в плохих отзывах, число отзывов", loc="left")
plt.gca().spines[["top", "right", "bottom"]].set_visible(False)
plt.xticks([])
plt.tight_layout()
plt.savefig("topics.png", dpi=150)

names = {"rules": "правила (список слов)", "llm": "AI-модель"}
lines = ["# Отчёт по отзывам", "", f"Отчёт построен по разметке: **{names[method]}**", "",
         "## Точность определения тональности", "",
         "| Способ | Отзывов | Верно, % |", "|---|---|---|"]
for row in accuracy.itertuples():
    lines.append(f"| {names[row.method]} | {row.reviews} | {row.accuracy_pct} |")

lines += ["", "Если угадывать случайно, было бы около 33%: классов три, они одинакового размера.", "",
          "## Где ошибки", "", "Строки - как на самом деле, столбцы - что ответила программа.", "",
          "| | " + " | ".join(SENTIMENTS) + " |", "|---|---|---|---|"]
for name, row in confusion.iterrows():
    lines.append(f"| {name} | " + " | ".join(str(x) for x in row) + " |")

lines += ["", "## Темы в плохих отзывах", "", "| Тема | Отзывов | Доля, % |", "|---|---|---|"]
for row in topics.itertuples():
    lines.append(f"| {row.topic} | {row.reviews} | {row.share_pct} |")
lines += ["", "![Темы](topics.png)", ""]

with open("report.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(accuracy.to_string(index=False))
print("Готово: report.md, topics.png, errors.csv")
