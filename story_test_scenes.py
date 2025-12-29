from history_types import SceneType, ActionType


def generate_test_scenes() -> list[dict]:
    """Генерация тестовых сцен о Великой Отечественной войне"""

    scenes = [
        # Уровень 1: Начальный (1941-1942)
        {
            "id": "stalingrad_start",
            "name": "Сталинград: Начало битвы",
            "description": "Сентябрь 1942. Немецкие войска подошли к Сталинграду. "
                           "Ваша задача - организовать оборону города.",
            "scene_type": SceneType.BATTLE,
            "historical_context": "Сталинградская битва (17.07.1942 - 02.02.1943)",
            "educational_value": 10,
            "difficulty": 1,
            "correct_historical_action": ActionType.DEFEND
        },
        {
            "id": "moscow_defense",
            "name": "Оборона Москвы",
            "description": "Октябрь 1941. Немецкие войска в 20 км от Москвы. "
                           "Как защитить столицу?",
            "scene_type": SceneType.DECISION,
            "historical_context": "Битва за Москву (30.09.1941 - 20.04.1942)",
            "educational_value": 8,
            "difficulty": 1,
            "correct_historical_action": ActionType.DEFEND
        },

        # Уровень 2: Средний (1942-1943)
        {
            "id": "kursk_battle",
            "name": "Курская дуга",
            "description": "Июль 1943. Крупнейшее танковое сражение. "
                           "Немцы планируют операцию 'Цитадель'.",
            "scene_type": SceneType.BATTLE,
            "historical_context": "Курская битва (05.07.1943 - 23.08.1943)",
            "educational_value": 15,
            "difficulty": 2,
            "correct_historical_action": ActionType.ATTACK
        },
        {
            "id": "leningrad_siege",
            "name": "Блокада Ленинграда",
            "description": "Зима 1942. Город в блокаде. "
                           "Как организовать снабжение по 'Дороге жизни'?",
            "scene_type": SceneType.LOGISTICS,
            "historical_context": "Блокада Ленинграда (08.09.1941 - 27.01.1944)",
            "educational_value": 12,
            "difficulty": 2,
            "correct_historical_action": ActionType.SUPPORT
        },

        # Уровень 3: Продвинутый (1944-1945)
        {
            "id": "berlin_offensive",
            "name": "Штурм Берлина",
            "description": "Апрель 1945. Последний штурм. "
                           "Как минимизировать потери при взятии города?",
            "scene_type": SceneType.BATTLE,
            "historical_context": "Берлинская операция (16.04.1945 - 08.05.1945)",
            "educational_value": 20,
            "difficulty": 3,
            "correct_historical_action": ActionType.ATTACK
        },
        {
            "id": "yalta_conference",
            "name": "Ялтинская конференция",
            "description": "Февраль 1945. Встреча лидеров СССР, США и Великобритании. "
                           "Как отстаивать интересы СССР?",
            "scene_type": SceneType.DIPLOMACY,
            "historical_context": "Ялтинская конференция (04-11.02.1945)",
            "educational_value": 18,
            "difficulty": 3,
            "correct_historical_action": ActionType.NEGOTIATE
        }
    ]

    return scenes
