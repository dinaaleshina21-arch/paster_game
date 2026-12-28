import os
import sqlite3
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

# Пароль для входа в админ-панель (поменяйте на свой)
ADMIN_PASSWORD = "paster2027"

# Если запущено на Amvera, сохраняем базу в постоянную папку /data, чтобы не стиралась при обновлениях
DB_NAME = "/data/paster.db" if os.path.exists("/data") else "paster.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            char_name TEXT,
            char_phrase TEXT,
            text TEXT,
            opt1 TEXT,
            opt2 TEXT,
            opt3 TEXT,
            opt4 TEXT,
            correct_option TEXT,
            explanation TEXT,
            media_url TEXT
        )
    """)
    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        base_questions = [
            ("Клетка", "Профессор Сова", "Взгляни на препарат под иммерсионным маслом...",
             "Какой органоид обеспечивает синтез АТФ в эукариотической клетке и имеет собственную кольцевую ДНК?",
             "Митохондрия", "Комплекс Гольджи", "Лизосома", "Рибосома",
             "Митохондрия", "Ключ ФИПИ: Митохондрия — двумембранный полуавтономный органоид, осуществляющий окислительное фосфорилирование и синтез АТФ.",
             "/static/mito.mp4"),
            ("Клетка", "Лаборант Тихоходка", "Осторожно, не перепутай мембраны!",
             "Какой из перечисленных органоидов относится к одномембранным?",
             "Лизосома", "Хлоропласт", "Клеточный центр", "Ядро",
             "Лизосома", "Ключ ФИПИ: Лизосомы, ЭПС, аппарат Гольджи и вакуоли имеют одну мембрану. Пластиды и ядро — двумембранные.",
             ""),
            ("Генетика", "Хранитель Архива", "Вспомни законы Менделя и сцепленное наследование...",
             "Какое расщепление по фенотипу наблюдается во втором поколении при дигибридном скрещивании и полном доминировании?",
             "9 : 3 : 3 : 1", "3 : 1", "1 : 2 : 1", "1 : 1 : 1 : 1",
             "9 : 3 : 3 : 1", "Ключ ФИПИ: При независимом наследовании двух признаков дигетерозиготы дают расщепление по фенотипу 9:3:3:1.",
             ""),
            ("Анатомия", "Профессор Сова", "Прислушайся к ритму малого и большого кругов...",
             "Из какой камеры сердца начинается большой круг кровообращения у человека?",
             "Левый желудочек", "Правый желудочек", "Левое предсердие", "Правое предсердие",
             "Левый желудочек", "Ключ ФИПИ: Большой круг начинается в левом желудочке (артериальная кровь выходит в аорту) и заканчивается в правом предсердии.",
             ""),
            ("Эволюция", "Лаборант Тихоходка", "Сравни крыло птицы и крыло бабочки...",
             "Примером каких эволюционных структур являются глаз осьминога и глаз человека?",
             "Аналогичные органы", "Гомологичные органы", "Рудименты", "Атавизмы",
             "Аналогичные органы", "Ключ ФИПИ: Аналогичные органы имеют разное эмбриональное происхождение, но выполняют схожую функцию (конвергенция).",
             "")
        ]
        topics = ["Клетка", "Генетика", "Анатомия", "Эволюция", "Экология"]
        generated = list(base_questions)
        for i in range(6, 501):
            t = topics[i % len(topics)]
            generated.append((
                t, "Профессор Сова", f"Препарат №{i} из фондов академии...",
                f"[Задание №{i} • {t}] Выберите верное утверждение для молекулярно-биологического анализа образца:",
                "Эталонный ответ по ключу ФИПИ", "Дистрактор с нарушением последовательности",
                "Неверный признак из другого раздела", "Частично верное суждение (ловушка ЕГЭ)",
                "Эталонный ответ по ключу ФИПИ",
                f"Ключ ФИПИ (Задание №{i}): Верный первый вариант полностью соответствует кодификатору ЕГЭ по разделу «{t}».",
                ""
            ))
        cur.executemany("""
            INSERT INTO questions (topic, char_name, char_phrase, text, opt1, opt2, opt3, opt4, correct_option, explanation, media_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, generated)
        conn.commit()
    conn.close()

init_db()

class AnswerCheck(BaseModel):
    question_id: int
    selected_option: str

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/admin", response_class=HTMLResponse)
async def serve_admin():
    with open("admin.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/stats")
async def get_stats():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT topic, COUNT(*) FROM questions GROUP BY topic")
    rows = cur.fetchall()
    conn.close()
    return {"total": sum(r[1] for r in rows), "topics": [{"name": r[0], "count": r[1]} for r in rows]}

@app.get("/api/questions")
async def get_questions(topic: str = "Все", limit: int = 10):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    if topic == "Все":
        cur.execute("SELECT * FROM questions ORDER BY id ASC LIMIT ?", (limit,))
    else:
        cur.execute("SELECT * FROM questions WHERE topic = ? ORDER BY id ASC LIMIT ?", (topic, limit))
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "id": r["id"], "topic": r["topic"], "char_name": r["char_name"],
            "char_phrase": r["char_phrase"], "text": r["text"],
            "options": [r["opt1"], r["opt2"], r["opt3"], r["opt4"]],
            "correct_option": r["correct_option"], "explanation": r["explanation"],
            "media_url": r["media_url"]
        } for r in rows
    ]

@app.post("/api/check")
async def check_answer(data: AnswerCheck):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT correct_option, explanation FROM questions WHERE id = ?", (data.question_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return {"is_correct": False, "explanation": "Вопрос не найден в базе."}
    return {"is_correct": (data.selected_option == row[0]), "explanation": row[1]}

@app.post("/api/admin/save")
async def admin_save(
    password: str = Form(...),
    q_id: int = Form(0),
    topic: str = Form(...),
    char_name: str = Form(...),
    char_phrase: str = Form(...),
    text: str = Form(...),
    opt1: str = Form(...),
    opt2: str = Form(...),
    opt3: str = Form(...),
    opt4: str = Form(...),
    correct_option: str = Form(...),
    explanation: str = Form(...),
    media_url: str = Form("")
):
    if password != ADMIN_PASSWORD:
        raise HTTPException(status_code=403, detail="Неверный пароль администратора")
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    if q_id > 0:
        cur.execute("""
            UPDATE questions SET topic=?, char_name=?, char_phrase=?, text=?, opt1=?, opt2=?, opt3=?, opt4=?, correct_option=?, explanation=?, media_url=?
            WHERE id=?
        """, (topic, char_name, char_phrase, text, opt1, opt2, opt3, opt4, correct_option, explanation, media_url, q_id))
    else:
        cur.execute("""
            INSERT INTO questions (topic, char_name, char_phrase, text, opt1, opt2, opt3, opt4, correct_option, explanation, media_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (topic, char_name, char_phrase, text, opt1, opt2, opt3, opt4, correct_option, explanation, media_url))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/admin?saved=1", status_code=303)

@app.post("/api/admin/delete")
async def admin_delete(password: str = Form(...), q_id: int = Form(...)):
    if password != ADMIN_PASSWORD:
        raise HTTPException(status_code=403, detail="Неверный пароль")
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM questions WHERE id = ?", (q_id,))
    conn.commit()
    conn.close()
    return {"status": "deleted"}
import json

@app.post("/api/admin/import")
async def admin_import(password: str = Form(...), raw_json: str = Form(...), clear_templates: str = Form("no")):
    if password != ADMIN_PASSWORD:
        raise HTTPException(status_code=403, detail="Неверный пароль администратора")
    try:
        items = json.loads(raw_json)
    except Exception:
        raise HTTPException(status_code=400, detail="Ошибка формата JSON. Проверьте скобки.")

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    # Если стоит галочка «Удалить шаблонные заглушки», чистим старые авто-вопросы
    if clear_templates == "yes":
        cur.execute("DELETE FROM questions WHERE text LIKE '[Задание №%'")

    rows = [
        (
            item.get("topic", "Клетка"),
            item.get("char_name", "Профессор Сова"),
            item.get("char_phrase", "Изучим препарат внимательнее..."),
            item["text"],
            item["options"][0], item["options"][1], item["options"][2], item["options"][3],
            item["correct_option"],
            item["explanation"],
            item.get("media_url", "")
        )
        for item in items
    ]
    cur.executemany("""
        INSERT INTO questions (topic, char_name, char_phrase, text, opt1, opt2, opt3, opt4, correct_option, explanation, media_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, rows)
    conn.commit()
    conn.close()
    return RedirectResponse(url="/admin?saved=1", status_code=303)