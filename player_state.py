from dataclasses import dataclass


@dataclass
class PlayerState:
    """Состояние игрока/ученика"""
    military_power: float = 50.0  # Военная мощь (0-100)
    morale: float = 50.0  # Моральный дух (0-100)
    resources: float = 50.0  # Ресурсы (0-100)
    knowledge_level: int = 1  # Уровень знаний о ВОВ (1-3)
    historical_accuracy: float = 80.0  # Историческая точность действий (%)

    def to_vector(self) -> list[float]:
        """Преобразование состояния в вектор для ML"""
        return [
            self.military_power / 100,
            self.morale / 100,
            self.resources / 100,
            (self.knowledge_level - 1) / 2,  # Нормализация 0-1
            self.historical_accuracy / 100
        ]