from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()

from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory="static"), name="static")

QUESTIONS = [
    {
        "id": 1,
        "topic": "Строение клетки 3D • 1 из 7",
        "char_name": "Профессор Сова",
        "char_idle": "https://lottie.host",
        "char_win": "https://lottie.host",
        "char_fail": "https://lottie.host",
        "char_phrase": "Начнём с базы! Взгляни на энергетическую станцию клетки в разрезе.",
        "media_url": "/static/mito.mp4",
        "text": "Какие структуры внутренней мембраны митохондрии увеличивают её площадь для размещения ферментов синтеза АТФ?",
        "options": ["Тилакоиды", "Кристы", "Цистерны", "Граны"],
        "correct": "Кристы",
        "explanation": "Ключ ФИПИ: Впячивания внутренней мембраны митохондрий называются кристами; на них расположена АТФ-синтаза."
    },
    {
        "id": 2,
        "topic": "Строение клетки 3D • 2 из 7",
        "char_name": "Тихоходка-Эксперт",
        "char_idle": "https://lottie.host",
        "char_win": "https://lottie.host",
        "char_fail": "https://lottie.host",
        "char_phrase": "Частая ловушка первой части! Не перепутай два похожих органоида.",
        "media_url": "",
        "text": "Какой органоид отвечает за сортировку, модификацию белков и образование первичных лизосом?",
        "options": ["Шероховатая ЭПС", "Аппарат Гольджи", "Клеточный центр", "Пероксисома"],
        "correct": "Аппарат Гольджи",
        "explanation": "Ключ ФИПИ: Аппарат Гольджи упаковывает вещества в мембранные пузырьки (везикулы) и формирует лизосомы."
    },
    {
        "id": 3,
        "topic": "Строение клетки 3D • 3 из 7",
        "char_name": "Профессор Сова",
        "char_idle": "https://lottie.host",
        "char_win": "https://lottie.host",
        "char_fail": "https://lottie.host",
        "char_phrase": "Смотрим на мембрану! Что придаёт ей избирательную проницаемость?",
        "media_url": "",
        "text": "Какой структурный компонент плазматической мембраны образует её двойной слой (бислой)?",
        "options": ["Гликопротеины", "Фосфолипиды", "Целлюлоза", "Гликоген"],
        "correct": "Фосфолипиды",
        "explanation": "Ключ ФИПИ: Основа мембраны — билипидный слой из фосфолипидов (гидрофильные головки наружу, гидрофобные хвосты внутрь)."
    },
    {
        "id": 4,
        "topic": "Строение клетки 3D • 4 из 7",
        "char_name": "Дафния-Спринтер",
        "char_idle": "https://lottie.host",
        "char_win": "https://lottie.host",
        "char_fail": "https://lottie.host",
        "char_phrase": "Блиц-вопрос! Вспомни классификацию органоидов по наличию мембраны.",
        "media_url": "",
        "text": "Какой из перечисленных органоидов НЕ имеет мембранного строения и встречается как у прокариот, так и у эукариот?",
        "options": ["Лизосома", "Рибосома", "Вакуоль", "Хлоропласт"],
        "correct": "Рибосома",
        "explanation": "Ключ ФИПИ: Рибосомы — немембранные органоиды, состоящие из рРНК и белков (у прокариот 70S, у эукариот 80S)."
    },
    {
        "id": 5,
        "topic": "Строение клетки 3D • 5 из 7",
        "char_name": "Тихоходка-Эксперт",
        "char_idle": "https://lottie.host",
        "char_win": "https://lottie.host",
        "char_fail": "https://lottie.host",
        "char_phrase": "Вопрос из второй части ЕГЭ! Почему митохондрии называют полуавтономными?",
        "media_url": "",
        "text": "Какой признак подтверждает симбиотическую теорию происхождения митохондрий и пластид?",
        "options": [
            "Наличие одной мембраны",
            "Наличие собственной кольцевой ДНК и рибосом 70S",
            "Способность к фагоцитозу",
            "Отсутствие собственных белков"
        ],
        "correct": "Наличие собственной кольцевой ДНК и рибосом 70S",
        "explanation": "Ключ ФИПИ: Полуавтономные органоиды имеют кольцевую ДНК, рибосомы прокариотического типа (70S) и делятся бинарным делением."
    },
    {
        "id": 6,
        "topic": "Строение клетки 3D • 6 из 7",
        "char_name": "Профессор Сова",
        "char_idle": "https://lottie.host",
        "char_win": "https://lottie.host",
        "char_fail": "https://lottie.host",
        "char_phrase": "Заглянем в ядро! Где собираются субъединицы рибосом?",
        "media_url": "",
        "text": "Какая структура клеточного ядра отвечает за синтез рРНК и сборку субъединиц рибосом?",
        "options": ["Кариоплазма", "Ядрышко", "Ядерная пора", "Хроматин"],
        "correct": "Ядрышко",
        "explanation": "Ключ ФИПИ: Ядрышко — плотный участок внутри ядра, где синтезируется рРНК и формируются большая и малая субъединицы рибосом."
    },
    {
        "id": 7,
        "topic": "Строение клетки 3D • 7 из 7",
        "char_name": "Тихоходка-Эксперт",
        "char_idle": "https://lottie.host",
        "char_win": "https://lottie.host",
        "char_fail": "https://lottie.host",
        "char_phrase": "Финальный босс уровня! Сравним растительную и животную клетки.",
        "media_url": "",
        "text": "Какой комплекс структур характерен ТОЛЬКО для растительной клетки и отсутствует у животных?",
        "options": [
            "Митохондрии, ЭПС, ядро",
            "Пластиды, клеточная стенка из целлюлозы, крупная центральная вакуоль",
            "Рибосомы, клеточный центр, гликокаликс",
            "Аппарат Гольджи, лизосомы, плазмалемма"
        ],
        "correct": "Пластиды, клеточная стенка из целлюлозы, крупная центральная вакуоль",
        "explanation": "Ключ ФИПИ: Растительная клетка отличается наличием пластид, целлюлозной клеточной стенки и центральной вакуоли с клеточным соком (гликокаликс есть только у животных)."
    }
]

class AnswerRequest(BaseModel):
    question_id: int
    selected_option: str

@app.get("/", response_class=HTMLResponse)
async def get_game():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/questions")
async def get_questions():
    return [
        {
            "id": q["id"],
            "topic": q["topic"],
            "char_name": q["char_name"],
            "char_idle": q["char_idle"],
            "char_win": q["char_win"],
            "char_fail": q["char_fail"],
            "char_phrase": q["char_phrase"],
            "media_url": q["media_url"],
            "text": q["text"],
            "options": q["options"]
        }
        for q in QUESTIONS
    ]

@app.post("/api/check")
async def check_answer(data: AnswerRequest):
    for q in QUESTIONS:
        if q["id"] == data.question_id:
            is_correct = (q["correct"] == data.selected_option)
            return {
                "is_correct": is_correct,
                "explanation": q["explanation"] if is_correct else f"Ошибка. Правильный ответ: {q['correct']}. {q['explanation']}"
            }
    return {"error": "Вопрос не найден"}

