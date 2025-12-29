import pandas as pd
from enum import Enum

# Создаем перечисление для типов сцен и действий
class SceneType(Enum):
    BATTLE = "Битва"
    DECISION = "Принятие решения"
    LOGISTICS = "Логистика"
    DIPLOMACY = "Дипломатия"

class ActionType(Enum):
    DEFEND = "Защита"
    ATTACK = "Атака"
    SUPPORT = "Поддержка"
    RETREAT = "Отступление"
    NEGOTIATE = "Переговоры"

# Данные сцен
scenes = [
    {
        "id": "victory",
        "name": "Победа",
        "description": "",
        "scene_type": None,
        "historical_context": "",
        "educational_value": 0,
        "difficulty": 0,
        "correct_historical_action": None
    },
    {
        "id": "stalingrad_start",
        "name": "Сталинград: Начало битвы",
        "description": "Сентябрь 1942. Немецкие войска подошли к Сталинграду. Ваша задача - организовать оборону города.",
        "scene_type": SceneType.BATTLE,
        "historical_context": "Сталинградская битва (17.07.1942 - 02.02.1943)",
        "educational_value": 10,
        "difficulty": 1,
        "correct_historical_action": ActionType.DEFEND
    },
    {
        "id": "moscow_defense",
        "name": "Оборона Москвы",
        "description": "Октябрь 1941. Немецкие войска в 20 км от Москвы. Как защитить столицу?",
        "scene_type": SceneType.DECISION,
        "historical_context": "Битва за Москву (30.09.1941 - 20.04.1942)",
        "educational_value": 8,
        "difficulty": 1,
        "correct_historical_action": ActionType.DEFEND
    },
    {
        "id": "kursk_battle",
        "name": "Курская дуга",
        "description": "Июль 1943. Крупнейшее танковое сражение. Немцы планируют операцию 'Цитадель'.",
        "scene_type": SceneType.BATTLE,
        "historical_context": "Курская битва (05.07.1943 - 23.08.1943)",
        "educational_value": 15,
        "difficulty": 2,
        "correct_historical_action": ActionType.ATTACK
    },
    {
        "id": "leningrad_siege",
        "name": "Блокада Ленинграда",
        "description": "Зима 1942. Город в блокаде. Как организовать снабжение по 'Дороге жизни'?",
        "scene_type": SceneType.LOGISTICS,
        "historical_context": "Блокада Ленинграда (08.09.1941 - 27.01.1944)",
        "educational_value": 12,
        "difficulty": 2,
        "correct_historical_action": ActionType.SUPPORT
    },
    {
        "id": "berlin_offensive",
        "name": "Штурм Берлина",
        "description": "Апрель 1945. Последний штурм. Как минимизировать потери при взятии города?",
        "scene_type": SceneType.BATTLE,
        "historical_context": "Берлинская операция (16.04.1945 - 08.05.1945)",
        "educational_value": 20,
        "difficulty": 3,
        "correct_historical_action": ActionType.ATTACK
    },
    {
        "id": "yalta_conference",
        "name": "Ялтинская конференция",
        "description": "Февраль 1945. Встреча лидеров СССР, США и Великобритании. Как отстаивать интересы СССР?",
        "scene_type": SceneType.DIPLOMACY,
        "historical_context": "Ялтинская конференция (04-11.02.1945)",
        "educational_value": 18,
        "difficulty": 3,
        "correct_historical_action": ActionType.NEGOTIATE
    }
]

# Создаем DataFrame
df = pd.read_csv("./scenes.csv")
# df = pd.DataFrame(scenes)
# df.to_csv("scenes.csv", index=False)


# 3. Вывести первые 20 строк с помощью head
print("=" * 80)
print("3. ПЕРВЫЕ 20 СТРОК ДАТАСЕТА:")
print("=" * 80)
print(df.head(20))
print()

# 4. Обзор данных - описание колонок и предметной области
print("=" * 80)
print("4. ОПИСАНИЕ КОЛОНОК И ПРЕДМЕТНОЙ ОБЛАСТИ:")
print("=" * 80)
print("""
ПРЕДМЕТНАЯ ОБЛАСТЬ: Обучающая игра по истории Великой Отечественной войны (1941-1945 гг.)
Игрок принимает решения в ключевых сценах (битвах, дипломатических встречах, логистических операциях).

КОЛОНКИ:
1. id - уникальный идентификатор сцены
2. name - название сцены/события
3. description - описание сцены для игрока
4. scene_type - тип сцены (битва, дипломатия, логистика и т.д.)
5. historical_context - исторический контекст события
6. educational_value - образовательная ценность сцены (в баллах)
7. difficulty - уровень сложности сцены (1-3)
8. correct_historical_action - исторически верное действие для этой сцены
""")

# 5. С помощью метода .info оцените данные
print("=" * 80)
print("5. ИНФОРМАЦИЯ О ДАТАСЕТЕ (df.info()):")
print("=" * 80)
print(df.info())
print()

# 6. Выведите на экран названия столбцов
print("=" * 80)
print("6. НАЗВАНИЯ КОЛОНОК И ИХ АНАЛИЗ:")
print("=" * 80)
print("Названия колонок:")
print(df.columns.tolist())
print()

print("Анализ названий колонок:")
print("-" * 40)
print()

# 7. Выявите пропуски и устраните их
print("=" * 80)
print("7. ПРОВЕРКА НА ПРОПУЩЕННЫЕ ЗНАЧЕНИЯ:")
print("=" * 80)
print("Количество пропусков по колонкам:")
print(df.isnull().sum())
print()

print("Устранение пропусков:")
print("-" * 40)
# Для аналитических целей можем заполнить пропуски специальными значениями
df_filled = df.copy()
df_filled['description'] = df_filled['scene_type'].fillna('Окончание')
df_filled['scene_type'] = df_filled['scene_type'].fillna('VICTORY')
df_filled['historical_context'] = df_filled['historical_context'].fillna('Конец войны')
df_filled['correct_historical_action'] = df_filled['correct_historical_action'].fillna('WIN')

print("После заполнения пропусков:")
print(df_filled.isnull().sum())
print()

# 8. Проверьте данные на наличие дубликатов
print("=" * 80)
print("8. ПРОВЕРКА НА ДУБЛИКАТЫ:")
print("=" * 80)
print("Количество полных дубликатов строк:", df.duplicated().sum())
print("Количество дубликатов по ID:", df['id'].duplicated().sum())
print()

print("Проверка уникальности ключевых полей:")
print("-" * 40)
print(f"Уникальных id: {df['id'].nunique()} из {len(df)}")
print(f"Уникальных названий: {df['name'].nunique()} из {len(df)}")
print()

# 9. Проверьте все ли типы данных соответствуют действительности
print("=" * 80)
print("9. ПРОВЕРКА ТИПОВ ДАННЫХ:")
print("=" * 80)
print("Текущие типы данных:")
print(df.dtypes)
print()

# Преобразуем Enum в строки для лучшего отображения
df_typed = df.copy()

# Преобразуем scene_type в строки
def scene_type_to_str(st):
    if pd.isna(st):
        return None
    elif isinstance(st, SceneType):
        return st.value
    else:
        return str(st)

df_typed['scene_type'] = df_typed['scene_type'].apply(scene_type_to_str)

# Преобразуем correct_historical_action в строки
def action_to_str(action):
    if pd.isna(action):
        return None
    elif isinstance(action, ActionType):
        return action.value
    else:
        return str(action)

df_typed['correct_historical_action'] = df_typed['correct_historical_action'].apply(action_to_str)

print("Типы данных после преобразования:")
print(df_typed.dtypes)
print()

# 10. Создание сводной таблицы с помощью pivot_table
print("=" * 80)
print("10. СВОДНЫЕ ТАБЛИЦЫ:")
print("=" * 80)

# Сводная таблица: Средняя образовательная ценность по типам сцен и уровням сложности
print("Сводная таблица 1: Средняя образовательная ценность по типам сцен и уровням сложности")
print("-" * 80)
pivot1 = pd.pivot_table(
    df_typed[df_typed['scene_type'] != 'VICTORY'],  # Исключаем финальную сцену
    values='educational_value',
    index='scene_type',
    columns='difficulty',
    aggfunc='mean',
    fill_value=0
)
print(pivot1)
print()

# 11. Еще две группировки с помощью groupby или pivot_table
print("=" * 80)
print("11. ДОПОЛНИТЕЛЬНЫЕ ГРУППИРОВКИ:")
print("=" * 80)

# Группировка 1: Количество сцен по уровням сложности
print("Группировка 1: Количество сцен по уровням сложности")
print("-" * 80)
group1 = df_typed.groupby('difficulty').agg(
    count_scenes=('id', 'count'),
    avg_educational_value=('educational_value', 'mean'),
    scenes_list=('name', lambda x: ', '.join(x))
).reset_index()
print(group1)
print()

# Группировка 2: Статистика по типам сцен
print("Группировка 2: Статистика по типам сцен")
print("-" * 80)
group2 = df_typed[df_typed['scene_type'] != 'VICTORY'].groupby('scene_type').agg(
    count=('id', 'count'),
    avg_difficulty=('difficulty', 'mean'),
    total_educational_value=('educational_value', 'sum'),
    max_difficulty=('difficulty', 'max'),
    min_difficulty=('difficulty', 'min')
).reset_index()
print(group2)
print()

# Сводная таблица 2: Частота действий по уровням сложности
print("Сводная таблица 2: Правильные действия по уровням сложности")
print("-" * 80)
# Создаем сводную таблицу для корректных действий
pivot2 = pd.pivot_table(
    df_typed[df_typed['correct_historical_action'].notna()],
    values='educational_value',
    index='correct_historical_action',
    columns='difficulty',
    aggfunc=['count', 'mean', 'sum'],
    fill_value=0
)
print(pivot2)
print()

# Дополнительный анализ: Визуализация структуры данных
print("=" * 80)
print("ДОПОЛНИТЕЛЬНЫЙ АНАЛИЗ:")
print("=" * 80)
print("Описательная статистика числовых колонок:")
print(df_typed[['educational_value', 'difficulty']].describe())
print()

print("Распределение сцен по типам:")
print(df_typed['scene_type'].value_counts())
print()

print("Распределение правильных действий:")
print(df_typed['correct_historical_action'].value_counts())

print("\n" + "="*80)
print("АНАЛИЗ ПРАВИЛ ПЕРЕХОДА МЕЖДУ СЦЕНАМИ:")
print("="*80)

# Правила переходов между сценами
rules = {
    # Из начальных сцен
    ("stalingrad_start", ActionType.DEFEND): [("stalingrad_start", 0.3), ("kursk_battle", 0.7)],
    ("stalingrad_start", ActionType.ATTACK): [("moscow_defense", 1.0)],  # Исторически неверно

    ("moscow_defense", ActionType.DEFEND): [("leningrad_siege", 0.5), ("kursk_battle", 0.5)],
    ("moscow_defense", ActionType.RETREAT): [("stalingrad_start", 1.0)],  # Неверное решение

    # Из средних сцен
    ("kursk_battle", ActionType.ATTACK): [("berlin_offensive", 0.8), ("yalta_conference", 0.2)],
    ("kursk_battle", ActionType.DEFEND): [("leningrad_siege", 1.0)],  # Менее эффективно

    ("leningrad_siege", ActionType.SUPPORT): [("berlin_offensive", 0.6), ("yalta_conference", 0.4)],
    ("leningrad_siege", ActionType.RETREAT): [("stalingrad_start", 1.0)],  # Катастрофа

    # Из финальных сцен (конечные состояния)
    ("berlin_offensive", ActionType.ATTACK): [("VICTORY", 1.0)],
    ("yalta_conference", ActionType.NEGOTIATE): [("VICTORY", 1.0)],
}

# Преобразуем правила в DataFrame для анализа
rules_data = []
for (scene_id, action), transitions in rules.items():
    for next_scene, probability in transitions:
        rules_data.append({
            'from_scene': scene_id,
            'action': action.value if isinstance(action, ActionType) else str(action),
            'to_scene': next_scene,
            'probability': probability
        })

rules_df = pd.DataFrame(rules_data)

print("\n1. Правила переходов между сценами:")
print(rules_df)

print("\n2. Статистика по правилам:")
print(f"Всего правил: {len(rules)}")
print(f"Всего переходов: {len(rules_df)}")
print(f"Уникальных исходных сцен: {rules_df['from_scene'].nunique()}")
print(f"Уникальных целевых сцен: {rules_df['to_scene'].nunique()}")

print("\n3. Распределение вероятностей переходов:")
print(rules_df['probability'].describe())

print("\n4. Частота действий в правилах:")
action_counts = rules_df.groupby('action').agg(
    count_rules=('probability', 'count'),
    avg_probability=('probability', 'mean')
).reset_index()
print(action_counts)

print("\n5. Самые вероятные переходы:")
top_transitions = rules_df.sort_values('probability', ascending=False).head(5)
print(top_transitions[['from_scene', 'action', 'to_scene', 'probability']])