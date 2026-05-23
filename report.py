def generate_report(user_id, user_data, results):
    """Возвращает строку с отчётом для пользователя"""
    report = f"📊 ОТЧЁТ ПО ТЕСТИРОВАНИЮ (ID: {user_id})\n\n"
    report += "🔹 РЕЗУЛЬТАТЫ ПО МЕТОДИКЕ ХОЛЛАНДА:\n"
    h = results["holland"]
    report += f"   Ведущий тип: {h['best']}\n"
    report += "   Баллы по типам:\n"
    for typ, score in h['scores'].items():
        report += f"      - {typ}: {score}\n"
    
    report += "\n🔹 РЕЗУЛЬТАТЫ ПО МЕТОДИКЕ КЛИМОВА:\n"
    k = results["klimov"]
    report += f"   Лучшая сфера деятельности: {k['best']}\n"
    
    report += "\n🔹 ЛИЧНОСТНЫЙ ПРОФИЛЬ (MBTI):\n"
    report += f"   Тип: {results['mbti']}\n"
    
    report += "\n🔹 РЕКОМЕНДАЦИИ:\n"
    # Простые рекомендации на основе типов
    if "Предприимчивый" in h['best']:
        report += "   - Вам подходят руководящие роли, продажи, управление проектами.\n"
    elif "Исследовательский" in h['best']:
        report += "   - Вам подходят наука, аналитика, IT, исследования.\n"
    elif "Социальный" in h['best']:
        report += "   - Вам подходят педагогика, медицина, психология, волонтёрство.\n"
    else:
        report += "   - Рекомендуем обратиться к профориентологу за детальной консультацией.\n"
    
    report += "\nСпасибо за прохождение теста! ✨"
    return report