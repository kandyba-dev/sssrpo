from enum import Enum


MAX_DIFFICULTY = 3

class SceneType(Enum):
    """Типы сцен/узлов в графе сюжета"""
    BATTLE = "Боевое сражение"
    DECISION = "Стратегическое решение"
    DIPLOMACY = "Дипломатическая встреча"
    LOGISTICS = "Логистика и снабжение"
    INTELLIGENCE = "Разведка"
    MORALE = "Моральный выбор"

class ActionType(Enum):
    """Типы действий, которые может выбрать пользователь"""
    ATTACK = "Атаковать"  # Наступательная тактика
    DEFEND = "Обороняться"  # Оборонительная тактика
    RETREAT = "Отступить"  # Стратегическое отступление
    NEGOTIATE = "Переговоры"  # Дипломатический подход
    RECON = "Разведка"  # Сбор информации
    SUPPORT = "Поддержка"  # Поддержка союзников

class ActionState(Enum):
    TRAINING = "TRAINING"
    PROCESSING = "PROCESSING"