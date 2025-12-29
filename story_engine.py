# ==================== MDP/RL МОДЕЛЬ (Q-LEARNING) ====================
from collections import defaultdict

from player_state import PlayerState
from story_graph import StoryGraph
from history_types import ActionType, MAX_DIFFICULTY, ActionState
import networkx as nx
import random
import numpy as np


class MDPStoryEngine:
    """Движок принятия нарративных решений на основе MDP/RL"""

    def __init__(
            self,
            story_graph: StoryGraph,
            current_state,
            learning_rate=0.1,
            discount_factor=0.9,
            exploration_rate=0.3,
    ):
        self.story_graph = story_graph
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate

        # Инициализация Q-table
        self.q_table = defaultdict(lambda: defaultdict(float))
        self.initialize_q_table()
        self.current_scene = None
        self.current_state = current_state

        # Статистика обучения
        self.stats = {
            "total_rewards": [],
            "historical_accuracy": [],
            "scenes_visited": defaultdict(int)
        }

    def find_optimal_path_by_education(self, start_scene_id: str, max_depth: int = 7) -> list[str] | None:
        """
        Находит оптимальный путь по образовательной ценности
        с использованием алгоритма Дейкстры
        """
        # Используем обратную образовательную ценность как вес
        # (мы хотим максимизировать сумму, но Дейкстра минимизирует)
        if self.current_state == ActionState.TRAINING:
            return None
        G = nx.DiGraph()

        # Добавляем узлы
        for node in self.story_graph.graph.nodes():
            G.add_node(node)

        # Добавляем ребра с весом (обратная образовательная ценность + сложность)
        for u, v, data in self.story_graph.graph.edges(data=True):
            if v == "VICTORY":
                educational_value = 0
                difficulty = MAX_DIFFICULTY
            else:
                educational_value = self.story_graph.scenes[v]["educational_value"]
                difficulty = self.story_graph.scenes[v]["difficulty"]
                # Вес = 100 - educational_value + difficulty (чем меньше, тем лучше)
            weight = 100 - educational_value + (difficulty * 5)

            G.add_edge(u, v, weight=weight, action=data['action'])

        # Находим кратчайший путь до VICTORY
        try:
            path = nx.shortest_path(G, source=start_scene_id, target="VICTORY", weight='weight')
            return path
        except nx.NetworkXNoPath:
            return []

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

    def get_reward(self, current_scene: dict, action: ActionType,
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
                                available_actions: list[ActionType]) -> dict[ActionType, float]:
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

    def train_episode(self, max_steps: int = 10) -> dict:
        """Обучение на одном эпизоде (прохождение сюжета)"""
        self.current_state = ActionState.TRAINING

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

    def update_player_state(self, player_state: PlayerState, scene: dict,
                            action: ActionType, next_scene_id: str):
        """Обновление состояния игрока после действия"""

        # Обновление знаний
        player_state.knowledge_level = min(10, player_state.knowledge_level +
                                           scene["educational_value"] // 10)

        # Обновление исторической точности
        correct_action = scene.get("correct_historical_action")
        if action == correct_action:
            player_state.historical_accuracy = min(100, player_state.historical_accuracy + 5)
        else:
            player_state.historical_accuracy = max(0, player_state.historical_accuracy - 3)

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
        historical_way = self.find_optimal_path_by_education(scene.get("id"))
        if historical_way:
            print(f"{historical_way}")

    def get_optimal_path(self, start_scene_id: str, player_state: PlayerState) -> list[str]:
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