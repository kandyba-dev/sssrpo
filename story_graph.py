from history_types import ActionType
import networkx as nx
import matplotlib.pyplot as plt

class StoryGraph:
    """Класс для представления графа сюжета"""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.scenes = {}
        self.transition_rules = {}
        self.start_scene_id = None

    def build_from_data(self, scenes_data: list[dict], transition_rules: dict):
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

    def get_available_actions(self, scene_id: str) -> list[ActionType]:
        """Получить доступные действия из текущей сцены"""
        actions = set()
        for (from_scene, action) in self.transition_rules.keys():
            if from_scene == scene_id:
                actions.add(action)
        return list(actions)

    def get_next_scenes(self, scene_id: str, action: ActionType) -> list[tuple[str, float]]:
        """Получить возможные следующие сцены для действия"""
        return self.transition_rules.get((scene_id, action), [])

    def visualize(self, path: list[str] = None):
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
        nx.draw_networkx_edges(self.graph, pos, edge_color="grey", width=3, alpha=0.7)
        nx.draw_networkx_edge_labels(self.graph, pos, edge_labels=edge_labels, font_size=8)

        # Выделяем путь, если он есть
        if path:
            edges_in_path = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
            nx.draw_networkx_edges(self.graph, pos, edgelist=edges_in_path,
                                   edge_color='red', width=3, alpha=0.7)

        plt.title("Граф сюжета Великой Отечественной войны")
        plt.axis('off')
        plt.tight_layout()
        plt.savefig("C:/Users/Vladimir/Desktop/ссрпо/лаб1")
        plt.show()
