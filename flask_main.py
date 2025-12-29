from collections import defaultdict
from flask import Flask, render_template, request, jsonify, redirect, url_for, make_response, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import json
import os
import hashlib
import uuid
from datetime import datetime
from functools import wraps

# Импортируем нашу систему
from ww2_story_system import (
    generate_test_scenes,
    generate_transition_rules,
    StoryGraph,
    MDPStoryEngine,
    InteractiveStorySystem,
    ActionType,
    PlayerState,
    EnumEncoder
)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-please-change-in-production")

# Базовые пути
USERS_FILE = "users.json"
MODEL_DATA_DIR = "model_data"
os.makedirs(MODEL_DATA_DIR, exist_ok=True)

# Глобальные переменные для хранения состояния
story_system = None
user_sessions = {}  # session_id -> user_data
current_games = {}  # user_id -> game_state

# Файлы для хранения данных
Q_TABLE_FILE = os.path.join(MODEL_DATA_DIR, "q_table.json")
STORY_GRAPH_FILE = os.path.join(MODEL_DATA_DIR, "story_graph.json")


# ==================== 1. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

def load_users():
    """Загрузка пользователей из файла"""
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_users(users):
    """Сохранение пользователей в файл"""
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def hash_password(password: str) -> str:
    """Хеширование пароля"""
    return hashlib.sha256(password.encode()).hexdigest()


def create_session(user_data: dict) -> str:
    """Создание сессии для пользователя"""
    session_id = str(uuid.uuid4())
    user_sessions[session_id] = {
        "user_id": user_data["username"],
        "email": user_data["email"],
        "created_at": datetime.now().isoformat()
    }
    return session_id


def get_current_user():
    """Получение текущего пользователя из сессии"""
    session_id = request.cookies.get("session_id")
    if session_id and session_id in user_sessions:
        return user_sessions[session_id]
    return None


def login_required_decorator(f):
    """Декоратор для проверки авторизации"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)

    return decorated_function


def api_login_required(f):
    """Декоратор для API с проверкой авторизации"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({"error": "Требуется авторизация"}), 401
        return f(*args, **kwargs)

    return decorated_function


def init_story_system():
    """Инициализация системы сюжетов"""
    global story_system
    if story_system is None:
        story_system = InteractiveStorySystem()

        # Загрузка сохраненной модели, если есть
        if os.path.exists(Q_TABLE_FILE):
            try:
                with open(Q_TABLE_FILE, 'r', encoding='utf-8') as f:
                    q_table_data = json.load(f)
                    # Конвертируем обратно в defaultdict
                    q_table = defaultdict(lambda: defaultdict(float))
                    for scene_id, actions in q_table_data.items():
                        for action_str, value in actions.items():
                            q_table[scene_id][action_str] = value
                    story_system.mdp_engine.q_table = q_table
                    print("Загружена сохраненная Q-table")
            except Exception as e:
                print(f"Ошибка загрузки Q-table: {e}")


def save_model():
    """Сохранение модели"""
    if story_system:
        # Сохраняем Q-table
        q_table_data = {}
        for scene_id, actions in story_system.mdp_engine.q_table.items():
            q_table_data[scene_id] = dict(actions)

        with open(Q_TABLE_FILE, 'w', encoding='utf-8') as f:
            json.dump(q_table_data, f, ensure_ascii=False, indent=2)


# ==================== 2. ЭНДПОИНТЫ АУТЕНТИФИКАЦИИ ====================

@app.route('/', methods=['GET'])
def home():
    """Главная страница"""
    user = get_current_user()
    return render_template('index.html', user=user, page='home')


@app.route('/login', methods=['GET'])
def login_page():
    """Страница авторизации"""
    return render_template('login.html', page='login')


@app.route('/login', methods=['POST'])
def login():
    """Авторизация пользователя"""
    username = request.form.get('username')
    password = request.form.get('password')

    users = load_users()

    if username not in users:
        return render_template('login.html', error='Пользователь не найден')

    user_data = users[username]
    if user_data["password"] != hash_password(password):
        return render_template('login.html', error='Неверный пароль')

    # Создаем сессию
    session_id = create_session(user_data)

    response = make_response(redirect(url_for('home')))
    response.set_cookie('session_id', session_id)
    return response


@app.route('/register', methods=['GET'])
def register_page():
    """Страница регистрации"""
    return render_template('register.html', page='register')


@app.route('/register', methods=['POST'])
def register():
    """Регистрация нового пользователя"""
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')

    if password != confirm_password:
        return render_template('register.html', error='Пароли не совпадают')

    users = load_users()

    if username in users:
        return render_template('register.html', error='Пользователь уже существует')

    # Создаем нового пользователя
    users[username] = {
        "username": username,
        "email": email,
        "password": hash_password(password),
        "created_at": datetime.now().isoformat(),
        "stats": {
            "games_played": 0,
            "total_score": 0,
            "best_accuracy": 0
        }
    }

    save_users(users)

    # Создаем сессию
    session_id = create_session(users[username])

    response = make_response(redirect(url_for('home')))
    response.set_cookie('session_id', session_id)
    return response


@app.route('/logout')
def logout():
    """Выход из системы"""
    session_id = request.cookies.get('session_id')
    if session_id in user_sessions:
        del user_sessions[session_id]

    response = make_response(redirect(url_for('home')))
    response.delete_cookie('session_id')
    return response


# ==================== 3. ЭНДПОИНТЫ ОБУЧЕНИЯ МОДЕЛИ ====================

@app.route('/train', methods=['GET'])
@login_required_decorator
def train_page():
    """Страница обучения модели"""
    user = get_current_user()
    return render_template('train.html', user=user, page='train')


@app.route('/api/train', methods=['POST'])
@api_login_required
def train_model():
    """Обучение модели на заданное количество эпизодов"""
    episodes = int(request.form.get('episodes', 100))

    init_story_system()

    # Выполняем обучение
    results = []
    for episode in range(episodes):
        result = story_system.mdp_engine.train_episode()
        if episode % (max(episodes // 10, 1)) == 0 or episode == episodes - 1:
            results.append({
                "episode": episode,
                "reward": result["total_reward"],
                "accuracy": result["final_state"].historical_accuracy
            })

    # Сохраняем модель
    save_model()

    return jsonify({
        "message": f"Модель обучена на {episodes} эпизодах",
        "results": results,
        "stats": {
            "total_episodes": len(story_system.mdp_engine.stats["total_rewards"]),
            "avg_reward": sum(story_system.mdp_engine.stats["total_rewards"]) / len(
                story_system.mdp_engine.stats["total_rewards"]) if story_system.mdp_engine.stats[
                "total_rewards"] else 0,
            "avg_accuracy": sum(story_system.mdp_engine.stats["historical_accuracy"]) / len(
                story_system.mdp_engine.stats["historical_accuracy"]) if story_system.mdp_engine.stats[
                "historical_accuracy"] else 0
        }
    })


@app.route('/api/model/stats', methods=['GET'])
@api_login_required
def get_model_stats():
    """Получение статистики модели"""
    init_story_system()

    if not story_system:
        return jsonify({"error": "Модель не инициализирована"}), 400

    stats = story_system.mdp_engine.stats
    return jsonify({
        "total_episodes": len(stats["total_rewards"]),
        "avg_reward": sum(stats["total_rewards"]) / len(stats["total_rewards"]) if stats["total_rewards"] else 0,
        "avg_accuracy": sum(stats["historical_accuracy"]) / len(stats["historical_accuracy"]) if stats[
            "historical_accuracy"] else 0,
        "scenes_visited": dict(stats["scenes_visited"])
    })


# ==================== 4. ЭНДПОИНТЫ ГРАФА ====================

@app.route('/graph', methods=['GET'])
@login_required_decorator
def graph_page():
    """Страница визуализации графа"""
    init_story_system()
    user = get_current_user()

    return render_template('graph.html',
                           user=user,
                           page='graph',
                           scenes=story_system.story_graph.scenes if story_system else {})


@app.route('/api/graph/data', methods=['GET'])
@api_login_required
def get_graph_data():
    """Получение данных графа для визуализации"""
    init_story_system()

    if not story_system:
        return jsonify({"error": "Модель не инициализирована"}), 400

    # Преобразуем граф в формат для визуализации
    graph_data = {
        "nodes": [],
        "edges": []
    }

    # Узлы
    for scene_id, scene in story_system.story_graph.scenes.items():
        graph_data["nodes"].append({
            "id": scene_id,
            "label": scene["name"],
            "type": scene["scene_type"].value if scene["scene_type"] else None,
            "difficulty": scene["difficulty"],
            "group": scene["difficulty"]
        })

    # Добавляем узел победы
    graph_data["nodes"].append({
        "id": "VICTORY",
        "label": "ПОБЕДА",
        "type": "VICTORY",
        "difficulty": 0,
        "group": 0,
        "color": "#00ff00"
    })

    # Ребра
    for (from_scene, action), transitions in story_system.story_graph.transition_rules.items():
        for to_scene, probability in transitions:
            graph_data["edges"].append({
                "from": from_scene,
                "to": to_scene,
                "label": action.value,
                "probability": probability,
                "title": f"{action.value} (вероятность: {probability * 100:.0f}%)"
            })

    return jsonify(graph_data)


# ==================== 5. ЭНДПОИНТЫ ИГРЫ ====================

@app.route('/play', methods=['GET'])
@login_required_decorator
def play_page():
    """Страница игры"""
    init_story_system()
    user = get_current_user()

    # Начинаем новую игру или продолжаем существующую
    user_id = user["user_id"]
    if user_id not in current_games:
        current_games[user_id] = {
            "scene_id": story_system.story_graph.start_scene_id,
            "player_state": PlayerState().__dict__,
            "path_history": [story_system.story_graph.start_scene_id],
            "action_history": [],
            "score": 0,
            "started_at": datetime.now().isoformat()
        }

    game_state = current_games[user_id]
    current_scene = story_system.story_graph.scenes[game_state["scene_id"]]
    available_actions = story_system.story_graph.get_available_actions(game_state["scene_id"])

    return render_template('play.html',
                           user=user,
                           page='play',
                           game_state=game_state,
                           current_scene=current_scene,
                           available_actions=available_actions)


@app.route('/api/game/state', methods=['GET'])
@api_login_required
def get_game_state():
    """Получение текущего состояния игры"""
    init_story_system()
    user = get_current_user()
    user_id = user["user_id"]

    if user_id not in current_games:
        return jsonify({"error": "Игра не начата"}), 400

    game_state = current_games[user_id]
    current_scene = story_system.story_graph.scenes[game_state["scene_id"]]
    available_actions = story_system.story_graph.get_available_actions(game_state["scene_id"])

    return jsonify({
        "game_state": game_state,
        "current_scene": current_scene,
        "available_actions": [a.value for a in available_actions] if available_actions else []
    })


@app.route('/api/game/action', methods=['POST'])
@api_login_required
def perform_action():
    """Выполнение действия в игре"""
    action_str = request.form.get('action_str')

    user = get_current_user()
    user_id = user["user_id"]

    if user_id not in current_games:
        return jsonify({"error": "Игра не начата"}), 400

    game_state = current_games[user_id]

    # Преобразуем строку действия в ActionType
    action = None
    for act in ActionType:
        if act.value == action_str:
            action = act
            break

    if not action:
        return jsonify({"error": "Неверное действие"}), 400

    # Получаем возможные переходы
    possible_next = story_system.story_graph.get_next_scenes(game_state["scene_id"], action)

    if not possible_next:
        return jsonify({"error": "Действие недоступно"}), 400

    # Выбираем следующую сцену
    next_scenes, probabilities = zip(*possible_next)
    next_scene_id = next_scenes[0]  # Для простоты берем первую

    # Получаем награду
    current_scene = story_system.story_graph.scenes[game_state["scene_id"]]
    player_state_obj = PlayerState(**game_state["player_state"])
    reward = story_system.mdp_engine.get_reward(
        current_scene,
        action,
        next_scene_id,
        player_state_obj
    )

    # Обновляем Q-table
    story_system.mdp_engine.update_q_value(
        game_state["scene_id"],
        action,
        reward,
        next_scene_id,
        player_state_obj
    )

    # Обновляем состояние игрока
    story_system.mdp_engine.update_player_state(
        player_state_obj,
        current_scene,
        action,
        next_scene_id
    )

    # Обновляем состояние игры
    game_state["scene_id"] = next_scene_id
    game_state["player_state"] = player_state_obj.__dict__
    game_state["path_history"].append(next_scene_id)
    game_state["action_history"].append(action_str)
    game_state["score"] += reward

    # Проверяем победу
    is_victory = next_scene_id == "VICTORY"

    if is_victory:
        # Обновляем статистику пользователя
        users = load_users()
        if user_id in users:
            users[user_id]["stats"]["games_played"] += 1
            users[user_id]["stats"]["total_score"] += game_state["score"]
            if player_state_obj.historical_accuracy > users[user_id]["stats"]["best_accuracy"]:
                users[user_id]["stats"]["best_accuracy"] = player_state_obj.historical_accuracy
            save_users(users)

        # Сохраняем модель
        save_model()

    return jsonify({
        "success": True,
        "next_scene_id": next_scene_id,
        "next_scene_name": "ПОБЕДА!" if is_victory else story_system.story_graph.scenes[next_scene_id]["name"],
        "reward": reward,
        "total_score": game_state["score"],
        "player_state": player_state_obj.__dict__,
        "is_victory": is_victory,
        "action_taken": action_str
    })


@app.route('/api/game/restart', methods=['POST'])
@api_login_required
def restart_game():
    """Перезапуск игры"""
    user = get_current_user()
    user_id = user["user_id"]

    current_games[user_id] = {
        "scene_id": story_system.story_graph.start_scene_id,
        "player_state": PlayerState().__dict__,
        "path_history": [story_system.story_graph.start_scene_id],
        "action_history": [],
        "score": 0,
        "started_at": datetime.now().isoformat()
    }

    return jsonify({
        "success": True,
        "message": "Игра перезапущена"
    })


@app.route('/api/game/history', methods=['GET'])
@api_login_required
def get_game_history():
    """Получение истории игр пользователя"""
    user = get_current_user()
    users = load_users()
    user_data = users.get(user["user_id"], {})

    return jsonify({
        "stats": user_data.get("stats", {}),
        "current_game": current_games.get(user["user_id"])
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)