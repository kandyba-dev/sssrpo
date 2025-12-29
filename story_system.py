from player_state import PlayerState
from rules import generate_transition_rules
from story_engine import MDPStoryEngine
from story_graph import StoryGraph
from story_test_scenes import generate_test_scenes
from history_types import ActionType, ActionState
import random


class InteractiveStorySystem:
    """Интерактивная система прохождения сюжета"""

    def __init__(self):
        # Генерация данных и построение графа
        scenes_data = generate_test_scenes()
        transition_rules = generate_transition_rules()

        self.story_graph = StoryGraph()
        self.story_graph.build_from_data(scenes_data, transition_rules)

        # Создание MDP движка
        self.mdp_engine = MDPStoryEngine(self.story_graph, ActionState.PROCESSING)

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

    def display_scene(self, scene: dict):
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

    def get_user_action(self, available_actions: list[ActionType]) -> ActionType:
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
        self.story_graph.visualize(self.path_history)

        # Показать Q-table
        show_q = input("Показать таблицу принятия решений (Q-table)? (да/нет): ")
        if show_q.lower() in ['да', 'д', 'yes', 'y']:
            self.mdp_engine.print_q_table()