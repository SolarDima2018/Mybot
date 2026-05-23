def compute_holland(answers):
    """
    answers: список из 24 ответов (0=Нет, 1=Да)
    Возвращает словарь с баллами по 6 типам и ведущий тип
    """
    # Группируем по 4 ответа на тип (R, I, A, S, E, C)
    scores = {
        "Реалистичный (R)": sum(answers[0:4]),
        "Исследовательский (I)": sum(answers[4:8]),
        "Артистичный (A)": sum(answers[8:12]),
        "Социальный (S)": sum(answers[12:16]),
        "Предприимчивый (E)": sum(answers[16:20]),
        "Конвенциональный (C)": sum(answers[20:24])
    }
    best_type = max(scores, key=scores.get)
    return {"scores": scores, "best": best_type}

def compute_klimov(answers):
    """answers: список ответов на вопросы Климова (0/1). Возвращает лучшую сферу"""
    # Группировка по сферам (упрощённо: вопросы 0-1 природа, 2-3 техника, 4-5 человек, 6-8 знак)
    spheres = {
        "Природа": sum(answers[0:2]),
        "Техника": sum(answers[2:4]),
        "Человек": sum(answers[4:6]),
        "Знак": sum(answers[6:9])
    }
    best = max(spheres, key=spheres.get)
    return {"scores": spheres, "best": best}

def compute_mbti(answers):
    """answers: список из 8 ответов (0/1), где 1=да, 0=нет. Возвращает тип MBTI"""
    # Первый (EI): сумма по вопросам 0 и 4. Если >1 то E, иначе I
    ei = "E" if (answers[0] + answers[4]) >= 2 else "I"
    sn = "S" if (answers[1] + answers[5]) >= 2 else "N"
    tf = "T" if (answers[2] + answers[6]) >= 2 else "F"
    jp = "J" if (answers[3] + answers[7]) >= 2 else "P"
    return ei + sn + tf + jp