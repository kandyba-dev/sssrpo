from history_types import ActionType


def generate_transition_rules() -> dict[tuple[str, ActionType], list[tuple[str, float]]]:
    """Генерация правил переходов между сценами"""

    # Правила: (текущая_сцена, действие) -> [(следующая_сцена, вероятность), ...]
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

    return rules
