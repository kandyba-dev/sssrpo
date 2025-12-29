import numpy as np
import random
from typing import Dict, List, Tuple, Optional
import networkx as nx
import matplotlib.pyplot as plt
from enum import Enum
import json
from dataclasses import dataclass
from collections import defaultdict


# ==================== 1. ОПРЕДЕЛЕНИЕ СТРУКТУР ====================

class ActionType(str, Enum):
    """Типы действий, которые может выбрать пользователь"""
    ATTACK = "Атаковать"  # Наступательная тактика
    DEFEND = "Обороняться"  # Оборонительная тактика
    RETREAT = "Отступить"  # Стратегическое отступление
    NEGOTIATE = "Переговоры"  # Дипломатический подход
    RECON = "Разведка"  # Сбор информации
    SUPPORT = "Поддержка"  # Поддержка союзников


class SceneType(str, Enum):
    """Типы сцен/узлов в графе сюжета"""
    BATTLE = "Боевое сражение"
    DECISION = "Стратегическое решение"
    DIPLOMACY = "Дипломатическая встреча"
    LOGISTICS = "Логистика и снабжение"
    INTELLIGENCE = "Разведка"
    MORALE = "Моральный выбор"


class EnumEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Enum):
            return obj.value # Serialize using the Enum's value
        return super().default(obj)

@dataclass
class PlayerState:
    """Состояние игрока/ученика"""
    military_power: float = 50.0  # Военная мощь (0-100)
    morale: float = 50.0  # Моральный дух (0-100)
    resources: float = 50.0  # Ресурсы (0-100)
    knowledge_level: int = 1  # Уровень знаний о ВОВ (1-3)
    historical_accuracy: float = 80.0  # Историческая точность действий (%)

    def to_vector(self) -> List[float]:
        """Преобразование состояния в вектор для ML"""
        return [
            self.military_power / 100,
            self.morale / 100,
            self.resources / 100,
            (self.knowledge_level - 1) / 2,  # Нормализация 0-1
            self.historical_accuracy / 100
        ]


# ==================== 2. ФОРМИРОВАНИЕ ТЕСТОВЫХ ДАННЫХ ====================

def generate_test_scenes() -> List[Dict]:
    """Генерация тестовых сцен о Великой Отечественной войне"""

    scenes = [
        # Уровень 1: Начальный (1941-1942)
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


def generate_transition_rules() -> Dict[Tuple[str, ActionType], List[Tuple[str, float]]]:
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


# ==================== 3. СОЗДАНИЕ ГРАФА СЮЖЕТА ====================

class StoryGraph:
    """Класс для представления графа сюжета"""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.scenes = {}
        self.transition_rules = {}
        self.start_scene_id = None

    def build_from_data(self, scenes_data: List[Dict], transition_rules: Dict):
        """Построение графа из данных"""

        # Добавляем узлы (сцены)
        for scene in scenes_data:
            scene_id = scene["id"]
            self.scenes[scene_id] = scene
            self.graph.add_node(scene_id, **scene)

            if scene["difficulty"] == 1 and self.start_scene_id is None:
                self.start_scene_id = scene_id

        # Добавляем ребра (переходы)
        self.transition_rules = transition_rules
        for (from_scene, action), transitions in transition_rules.items():
            for to_scene, probability in transitions:
                if from_scene in self.scenes and (to_scene in self.scenes or to_scene == "VICTORY"):
                    self.graph.add_edge(
                        from_scene,
                        to_scene,
                        action=action,
                        probability=probability,
                        weight=1.0 / probability if probability > 0 else 0
                    )

    def get_available_actions(self, scene_id: str) -> List[ActionType]:
        """Получить доступные действия из текущей сцены"""
        actions = set()
        for (from_scene, action) in self.transition_rules.keys():
            if from_scene == scene_id:
                actions.add(action)
        return list(actions)

    def get_next_scenes(self, scene_id: str, action: ActionType) -> List[Tuple[str, float]]:
        """Получить возможные следующие сцены для действия"""
        return self.transition_rules.get((scene_id, action), [])

    def visualize(self, path: List[str] = None):
        """Визуализация графа с выделенным путем"""
        plt.figure(figsize=(12, 8))

        pos = nx.spring_layout(self.graph, seed=42)

        # Цвета узлов по сложности
        node_colors = []
        for node in self.graph.nodes():
            if node == "VICTORY":
                node_colors.append('green')
            elif node in self.scenes:
                difficulty = self.scenes[node]["difficulty"]
                colors = ['lightblue', 'orange', 'red']
                node_colors.append(colors[difficulty - 1])
            else:
                node_colors.append('gray')

        nx.draw_networkx_nodes(self.graph, pos, node_color=node_colors,
                               node_size=2000, alpha=0.8)
        nx.draw_networkx_labels(self.graph, pos, font_size=10)

        # Рисуем ребра с подписями действий
        edge_labels = nx.get_edge_attributes(self.graph, 'action')
        nx.draw_networkx_edge_labels(self.graph, pos, edge_labels=edge_labels, font_size=8)

        # Выделяем путь, если он есть
        if path:
            edges_in_path = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
            nx.draw_networkx_edges(self.graph, pos, edgelist=edges_in_path,
                                   edge_color='red', width=3, alpha=0.7)

        plt.title("Граф сюжета Великой Отечественной войны")
        plt.axis('off')
        plt.tight_layout()
        plt.show()


# ==================== 4. MDP/RL МОДЕЛЬ (Q-LEARNING) ====================

class MDPStoryEngine:
    """Движок принятия нарративных решений на основе MDP/RL"""

    def __init__(self, story_graph: StoryGraph, learning_rate=0.1, discount_factor=0.9,
                 exploration_rate=0.3):
        self.story_graph = story_graph
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate

        # Инициализация Q-table
        self.q_table = defaultdict(lambda: defaultdict(float))
        self.initialize_q_table()

        # Статистика обучения
        self.stats = {
            "total_rewards": [],
            "historical_accuracy": [],
            "scenes_visited": defaultdict(int)
        }

    def initialize_q_table(self):
        """Инициализация Q-table начальными значениями"""
        for scene_id in self.story_graph.scenes.keys():
            for action in ActionType:
                # Начальные значения основаны на исторической правильности
                scene = self.story_graph.scenes[scene_id]
                initial_value = 0.1
                if action == scene.get("correct_historical_action"):
                    initial_value = 0.5  # Поощряем исторически верные действия
                self.q_table[scene_id][action.value] = initial_value

    def get_reward(self, current_scene: Dict, action: ActionType,
                   next_scene_id: str, player_state: PlayerState) -> float:
        """Вычисление награды за переход"""
        reward = 0.0

        # 1. Награда за историческую точность
        correct_action = current_scene.get("correct_historical_action")
        if action == correct_action:
            reward += 20.0 * (player_state.historical_accuracy / 100)

        # 2. Награда за образовательную ценность следующей сцены
        if next_scene_id in self.story_graph.scenes:
            next_scene = self.story_graph.scenes[next_scene_id]
            reward += next_scene["educational_value"]

        # 3. Награда за соответствие сложности уровню знаний
        if next_scene_id in self.story_graph.scenes:
            next_difficulty = self.story_graph.scenes[next_scene_id]["difficulty"]
            if next_difficulty <= player_state.knowledge_level:
                reward += 10.0
            else:
                reward -= 5.0  # Штраф за слишком сложную сцену

        # 4. Награда за достижение победы
        if next_scene_id == "VICTORY":
            reward += 100.0

        return reward

    def choose_action(self, scene_id: str, player_state: PlayerState,
                      force_explore: bool = False) -> ActionType:
        """Выбор действия на основе ε-greedy политики"""

        available_actions = self.story_graph.get_available_actions(scene_id)
        if not available_actions:
            return None

        # Exploration (исследование)
        if force_explore or random.random() < self.exploration_rate:
            return random.choice(available_actions)

        # Exploitation (использование)
        else:
            # Выбираем действие с максимальным Q-value
            q_values = {action: self.q_table[scene_id][action.value]
                        for action in available_actions}

            # Учитываем состояние игрока в выборе
            player_factor = self.calculate_player_factor(player_state, available_actions)

            # Корректируем Q-values с учетом состояния игрока
            for action in q_values:
                q_values[action] *= player_factor[action]

            return max(q_values.items(), key=lambda x: x[1])[0]

    def calculate_player_factor(self, player_state: PlayerState,
                                available_actions: List[ActionType]) -> Dict[ActionType, float]:
        """Вычисление коэффициента влияния состояния игрока на выбор действия"""
        factors = {}

        for action in available_actions:
            factor = 1.0

            # Если мораль низкая, избегаем атакующих действий
            if player_state.morale < 30 and action == ActionType.ATTACK:
                factor *= 0.5

            # Если ресурсов мало, избегаем дорогих действий
            if player_state.resources < 30:
                if action in [ActionType.ATTACK, ActionType.SUPPORT]:
                    factor *= 0.7
                elif action == ActionType.RECON:
                    factor *= 1.2  # Разведка дешевле

            # Если знание высокое, повышаем вес дипломатии
            if player_state.knowledge_level >= 2 and action == ActionType.NEGOTIATE:
                factor *= 1.3

            factors[action] = factor

        return factors

    def update_q_value(self, scene_id: str, action: ActionType, reward: float,
                       next_scene_id: str, player_state: PlayerState):
        """Обновление Q-value по формуле Q-learning"""

        # Максимальное Q-value для следующего состояния
        if next_scene_id == "VICTORY":
            next_max = 0  # Конечное состояние
        else:
            next_actions = self.story_graph.get_available_actions(next_scene_id)
            if next_actions:
                next_max = max([self.q_table[next_scene_id][a.value]
                                for a in next_actions])
            else:
                next_max = 0

        # Текущее Q-value
        current_q = self.q_table[scene_id][action.value]

        # Формула Q-learning
        new_q = current_q + self.learning_rate * (
                reward + self.discount_factor * next_max - current_q
        )

        # Обновляем Q-table
        self.q_table[scene_id][action.value] = new_q

        return new_q

    def train_episode(self, max_steps: int = 10) -> Dict:
        """Обучение на одном эпизоде (прохождение сюжета)"""

        # Начинаем со случайного начального состояния
        start_scenes = [s for s in self.story_graph.scenes.keys()
                        if self.story_graph.scenes[s]["difficulty"] == 1]
        current_scene_id = random.choice(start_scenes)

        player_state = PlayerState()
        total_reward = 0
        scene_path = [current_scene_id]
        actions_taken = []

        for step in range(max_steps):
            # Выбор действия
            action = self.choose_action(current_scene_id, player_state)
            if action is None:
                break

            # Получение следующей сцены
            possible_next = self.story_graph.get_next_scenes(current_scene_id, action)
            if not possible_next:
                break

            # Выбираем следующую сцену по вероятности
            next_scenes, probabilities = zip(*possible_next)
            next_scene_id = random.choices(next_scenes, weights=probabilities)[0]

            # Вычисление награды
            current_scene = self.story_graph.scenes[current_scene_id]
            reward = self.get_reward(current_scene, action, next_scene_id, player_state)
            total_reward += reward

            # Обновление Q-value
            self.update_q_value(current_scene_id, action, reward, next_scene_id, player_state)

            # Обновление состояния игрока
            self.update_player_state(player_state, current_scene, action, next_scene_id)

            # Обновление статистики
            self.stats["scenes_visited"][current_scene_id] += 1

            # Переход к следующей сцене
            current_scene_id = next_scene_id
            scene_path.append(current_scene_id)
            actions_taken.append(action)

            # Проверка на конец игры
            if current_scene_id == "VICTORY":
                reward += 50  # Дополнительная награда за победу
                break

        # Сохраняем статистику эпизода
        self.stats["total_rewards"].append(total_reward)
        self.stats["historical_accuracy"].append(player_state.historical_accuracy)

        return {
            "total_reward": total_reward,
            "path": scene_path,
            "actions": actions_taken,
            "final_state": player_state
        }

    def update_player_state(self, player_state: PlayerState, scene: Dict,
                            action: ActionType, next_scene_id: str):
        """Обновление состояния игрока после действия"""

        # Обновление знаний
        player_state.knowledge_level = min(3, player_state.knowledge_level +
                                           scene["educational_value"] // 10)

        # Обновление исторической точности
        correct_action = scene.get("correct_historical_action")
        if action == correct_action:
            player_state.historical_accuracy = min(100,
                                                   player_state.historical_accuracy + 5)
        else:
            player_state.historical_accuracy = max(0,
                                                   player_state.historical_accuracy - 3)

        # Обновление морали и ресурсов в зависимости от действий
        if action == ActionType.ATTACK:
            player_state.military_power -= 10
            player_state.morale += 5
        elif action == ActionType.DEFEND:
            player_state.military_power -= 5
            player_state.morale += 3
        elif action == ActionType.SUPPORT:
            player_state.resources -= 15
            player_state.morale += 10

    def get_optimal_path(self, start_scene_id: str, player_state: PlayerState) -> List[str]:
        """Получение оптимального пути на основе обученной Q-table"""
        path = [start_scene_id]
        current_scene_id = start_scene_id

        max_steps = 10
        for _ in range(max_steps):
            if current_scene_id == "VICTORY":
                break

            available_actions = self.story_graph.get_available_actions(current_scene_id)
            if not available_actions:
                break

            # Выбираем лучшее действие
            best_action = max(available_actions,
                              key=lambda a: self.q_table[current_scene_id][a.value])

            # Берем наиболее вероятный переход
            possible_next = self.story_graph.get_next_scenes(current_scene_id, best_action)
            if possible_next:
                # Выбираем переход с максимальной вероятностью
                next_scene = max(possible_next, key=lambda x: x[1])[0]
                path.append(next_scene)
                current_scene_id = next_scene
            else:
                break

        return path

    def print_q_table(self):
        """Вывод Q-table в читаемом формате"""
        print("\n" + "=" * 80)
        print("ТАБЛИЦА Q-VALUES (обученная)")
        print("=" * 80)

        for scene_id in sorted(self.q_table.keys()):
            scene_name = self.story_graph.scenes.get(scene_id, {}).get("name", scene_id)
            print(f"\n{scene_name}:")

            actions_q = self.q_table[scene_id]
            for action_str in sorted(actions_q.keys()):
                if actions_q[action_str] > 0.001:  # Показываем только значимые значения
                    print(f"  {action_str}: {actions_q[action_str]:.3f}")

        print("\n" + "=" * 80)
        print(f"Всего эпизодов обучения: {len(self.stats['total_rewards'])}")
        print(f"Средняя награда: {np.mean(self.stats['total_rewards']):.2f}")
        print(f"Средняя историческая точность: {np.mean(self.stats['historical_accuracy']):.2f}%")
        print("=" * 80)


# ==================== 5. ИНТЕРАКТИВНАЯ СИСТЕМА ====================

class InteractiveStorySystem:
    """Интерактивная система прохождения сюжета"""

    def __init__(self):
        # Генерация данных и построение графа
        scenes_data = generate_test_scenes()
        transition_rules = generate_transition_rules()

        self.story_graph = StoryGraph()
        self.story_graph.build_from_data(scenes_data, transition_rules)

        # Создание MDP движка
        self.mdp_engine = MDPStoryEngine(self.story_graph)

        # Текущее состояние
        self.current_scene_id = self.story_graph.start_scene_id
        self.player_state = PlayerState()
        self.path_history = []
        self.action_history = []

        # Обучение модели перед началом
        print("Обучение модели MDP/RL...")
        for episode in range(500):
            self.mdp_engine.train_episode()
        print("Обучение завершено!")

    def run_interactive_session(self):
        """Запуск интерактивной сессии"""
        print("\n" + "=" * 80)
        print("ИНТЕРАКТИВНЫЙ ОБУЧАЮЩИЙ СЮЖЕТ: ВЕЛИКАЯ ОТЕЧЕСТВЕННАЯ ВОЙНА")
        print("=" * 80)

        self.current_scene_id = self.story_graph.start_scene_id
        self.player_state = PlayerState()
        self.path_history = [self.current_scene_id]
        self.action_history = []

        step = 0
        max_steps = 15

        while step < max_steps and self.current_scene_id != "VICTORY":
            step += 1
            print(f"\n{'=' * 60}")
            print(f"ШАГ {step}")
            print(f"{'=' * 60}")

            # Отображение текущей сцены
            scene = self.story_graph.scenes[self.current_scene_id]
            self.display_scene(scene)

            # Получение доступных действий
            available_actions = self.story_graph.get_available_actions(self.current_scene_id)

            # Отображение рекомендации от MDP
            recommended_action = self.mdp_engine.choose_action(
                self.current_scene_id,
                self.player_state,
                force_explore=False  # Только эксплуатация
            )

            print(f"\nРекомендация системы: {recommended_action.value}")

            # Пользователь выбирает действие
            user_action = self.get_user_action(available_actions)

            # Определение следующей сцены
            next_scene_id = self.process_user_action(user_action)

            if next_scene_id == "VICTORY":
                print("\n🎉 ПОБЕДА! Вы успешно прошли сюжет Великой Отечественной войны!")
                break

            # Переход к следующей сцене
            self.current_scene_id = next_scene_id
            self.path_history.append(next_scene_id)
            self.action_history.append(user_action)

            # Обновление состояния игрока
            self.update_player_display()

            # Пауза для чтения
            input("\nНажмите Enter для продолжения...")

        # Завершение сессии
        self.end_session()

    def display_scene(self, scene: Dict):
        """Отображение информации о текущей сцене"""
        print(f"\n📜 {scene['name']}")
        print(f"{scene['description']}")
        print(f"\n📚 Исторический контекст: {scene['historical_context']}")
        print(f"🏆 Образовательная ценность: {scene['educational_value']} очков")
        print(f"🎯 Сложность: {scene['difficulty']}/3")

        # Правильное историческое действие
        correct_action = scene.get('correct_historical_action')
        if correct_action:
            print(f"✅ Исторически верное действие: {correct_action.value}")

    def get_user_action(self, available_actions: List[ActionType]) -> ActionType:
        """Получение действия от пользователя"""
        print("\n📋 Доступные действия:")

        action_map = {}
        for i, action in enumerate(available_actions, 1):
            print(f"  {i}. {action.value}")
            action_map[str(i)] = action

        while True:
            choice = input("\nВыберите действие (номер): ").strip()
            if choice in action_map:
                return action_map[choice]
            else:
                print("Неверный выбор. Попробуйте снова.")

    def process_user_action(self, user_action: ActionType) -> str:
        """Обработка действия пользователя и определение следующей сцены"""

        # Получаем возможные переходы
        possible_next = self.story_graph.get_next_scenes(self.current_scene_id, user_action)

        if not possible_next:
            print("⚠️  Это действие не приводит к переходу. Остаемся в текущей сцене.")
            return self.current_scene_id

        # Выбираем следующую сцену по вероятности
        next_scenes, probabilities = zip(*possible_next)
        next_scene_id = random.choices(next_scenes, weights=probabilities)[0]

        # Обучение на действии пользователя
        current_scene = self.story_graph.scenes[self.current_scene_id]
        reward = self.mdp_engine.get_reward(
            current_scene,
            user_action,
            next_scene_id,
            self.player_state
        )

        # Обновление Q-table
        self.mdp_engine.update_q_value(
            self.current_scene_id,
            user_action,
            reward,
            next_scene_id,
            self.player_state
        )

        # Обновление состояния игрока
        self.mdp_engine.update_player_state(
            self.player_state,
            current_scene,
            user_action,
            next_scene_id
        )

        print(f"\nВы выбрали: {user_action.value}")

        if next_scene_id == "VICTORY":
            return next_scene_id
        else:
            next_scene = self.story_graph.scenes[next_scene_id]
            print(f"Переход к: {next_scene['name']}")
            return next_scene_id

    def update_player_display(self):
        """Отображение текущего состояния игрока"""
        print(f"\n📊 Ваше текущее состояние:")
        print(f"  🎖️  Военная мощь: {self.player_state.military_power:.1f}/100")
        print(f"  💪 Моральный дух: {self.player_state.morale:.1f}/100")
        print(f"  📦 Ресурсы: {self.player_state.resources:.1f}/100")
        print(f"  🧠 Уровень знаний: {self.player_state.knowledge_level}/3")
        print(f"  📚 Историческая точность: {self.player_state.historical_accuracy:.1f}%")

    def end_session(self):
        """Завершение сессии и вывод статистики"""
        print("\n" + "=" * 80)
        print("СЕССИЯ ЗАВЕРШЕНА")
        print("=" * 80)

        # Статистика
        print(f"\n📈 Статистика прохождения:")
        print(f"  Пройдено сцен: {len(self.path_history)}")
        print(f"  Выполнено действий: {len(self.action_history)}")

        # Оценка исторической точности
        total_accuracy = self.player_state.historical_accuracy
        grade = "Отлично" if total_accuracy >= 80 else "Хорошо" if total_accuracy >= 60 else "Удовлетворительно"
        print(f"  Историческая точность: {total_accuracy:.1f}% ({grade})")

        # Путь прохождения
        print(f"\n🗺️  Ваш путь:")
        for i, scene_id in enumerate(self.path_history):
            if scene_id in self.story_graph.scenes:
                scene = self.story_graph.scenes[scene_id]
                action_str = ""
                if i < len(self.action_history):
                    action_str = f" → {self.action_history[i].value}"
                print(f"  {i + 1}. {scene['name']}{action_str}")

        # Оптимальный путь по мнению MDP
        print(f"\n🤖 Оптимальный путь (по мнению AI):")
        optimal_path = self.mdp_engine.get_optimal_path(
            self.story_graph.start_scene_id,
            self.player_state
        )
        for i, scene_id in enumerate(optimal_path):
            if scene_id in self.story_graph.scenes:
                scene = self.story_graph.scenes[scene_id]
                print(f"  {i + 1}. {scene['name']}")

        # Визуализация графа с вашим путем
        visualize = input("\nПоказать визуализацию графа с вашим путем? (да/нет): ")
        if visualize.lower() in ['да', 'д', 'yes', 'y']:
            self.story_graph.visualize(self.path_history)

        # Показать Q-table
        show_q = input("Показать таблицу принятия решений (Q-table)? (да/нет): ")
        if show_q.lower() in ['да', 'д', 'yes', 'y']:
            self.mdp_engine.print_q_table()


# ==================== 6. ЗАПУСК СИСТЕМЫ ====================

def main():
    """Основная функция запуска системы"""

    # Создаем и запускаем интерактивную систему
    system = InteractiveStorySystem()

    # Запускаем интерактивную сессию
    system.run_interactive_session()

    # Дополнительно: можем запустить обучение без взаимодействия
    print("\n" + "=" * 80)
    print("ДОПОЛНИТЕЛЬНОЕ ОБУЧЕНИЕ МОДЕЛИ")
    print("=" * 80)

    # Обучаем еще на 200 эпизодах
    for episode in range(200):
        result = system.mdp_engine.train_episode()
        if episode % 50 == 0:
            print(f"Эпизод {episode}: Награда = {result['total_reward']:.1f}, "
                  f"Точность = {result['final_state'].historical_accuracy:.1f}%")

    print("\n🎓 Обучение завершено! Модель готова к использованию.")


if __name__ == "__main__":
    main()
