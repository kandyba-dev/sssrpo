import json

holiday_events = {
    "2024-01-01": [
        {"название": "Новогодний концерт", "время": "18:00"},
        {"название": "Фейерверк", "время": "23:50"},
        {"название": "Дискотека", "время": "21:00"}
    ],
    "2024-01-02": [
        {"название": "Каток", "время": "14:00"},
        {"название": "Киносеанс", "время": "16:30"},
        {"название": "Мастер-класс", "время": "12:00"}
    ],
    "2024-01-03": [
        {"название": "Экскурсия в музей", "время": "10:00"},
        {"название": "Спортивные соревнования", "время": "15:00"},
        {"название": "Вечер настольных игр", "время": "19:00"}
    ],
    "2024-01-04": [
        {"название": "Поход в горы", "время": "08:00"},
        {"название": "Барбекю", "время": "13:00"},
        {"название": "Караоке", "время": "20:00"}
    ],
    "2024-01-05": [
        {"название": "Творческая мастерская", "время": "11:00"},
        {"название": "Научное шоу", "время": "15:30"},
        {"название": "Выпускной вечер", "время": "18:00"}
    ]
}

print(f"\nID исходного словаря в памяти: {id(holiday_events)}")

dates = list(holiday_events.keys())
holiday_events[dates[0]], holiday_events[dates[-1]] = holiday_events[dates[-1]], holiday_events[dates[0]]

for date, events in holiday_events.items():
    print(f"{date}: {events}")

del holiday_events[dates[2]]

holiday_events["new_key"] = "new_value"


print("\nИтоговый словарь:")
for key, value in holiday_events.items():
    print(f"{key}: {value}")
print(f"\nID итогового словаря в памяти: {id(holiday_events)}")

with open('holiday_events.json', 'w', encoding='utf-8') as f:
    json.dump(holiday_events, f, ensure_ascii=False, indent=2)
print("\nСловарь успешно сохранен в файл 'holiday_events.json'")

with open('holiday_events.json', 'r', encoding='utf-8') as f:
    loaded_data = json.load(f)
print("\nПроверка загруженных данных (первые 3 записи):")
for i, (key, value) in enumerate(loaded_data.items()):
    if i < 3:
        print(f"{key}: {value}")
    else:
        break