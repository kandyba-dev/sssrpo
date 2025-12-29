from collections import defaultdict

from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import json
import os
import hashlib
from typing import Dict, List, Optional
import uuid
from datetime import datetime
import asyncio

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

app = FastAPI(title="WW2 Story Learning System")

# Монтируем статические файлы и шаблоны
app.mount("/templates", StaticFiles(directory="templates"), name="templates")
templates = Jinja2Templates(directory="templates")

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


def get_current_user(request: Request):
    """Получение текущего пользователя из сессии"""
    session_id = request.cookies.get("session_id")
    if session_id and session_id in user_sessions:
        return user_sessions[session_id]
    return None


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

        # Сохраняем граф сюжета
        graph_data = {
            "scenes": story_system.story_graph.scenes,
            "transition_rules": story_system.story_graph.transition_rules,
            "start_scene_id": story_system.story_graph.start_scene_id
        }
        # with open(STORY_GRAPH_FILE, 'w', encoding='utf-8') as f:
        #     # for scene_name in graph_data["scenes"]:
        #     #     graph_data["scenes"][scene_name]["scene_type"] =  graph_data["scenes"][scene_name]["scene_type"].value
        #     for rule in graph_data["transition_rules"]:
        #         " ".join(map(str, tup))
        #         graph_data["transition_rules"][1] = rule[1].value
        #
        #
        #     json.dump(graph_data, f, ensure_ascii=False, indent=2)



# ==================== 2. ЭНДПОИНТЫ АУТЕНТИФИКАЦИИ ====================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Главная страница"""
    user = get_current_user(request)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "user": user,
        "page": "home"
    })


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Страница авторизации"""
    return templates.TemplateResponse("login.html", {
        "request": request,
        "page": "login"
    })


@app.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    """Авторизация пользователя"""
    users = load_users()

    if username not in users:
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Пользователь не найден"
        })

    user_data = users[username]
    if user_data["password"] != hash_password(password):
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Неверный пароль"
        })

    # Создаем сессию
    session_id = create_session(user_data)

    response = RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    response.set_cookie(key="session_id", value=session_id)
    return response


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Страница регистрации"""
    return templates.TemplateResponse("register.html", {
        "request": request,
        "page": "register"
    })


@app.post("/register")
async def register(
        request: Request,
        username: str = Form(...),
        email: str = Form(...),
        password: str = Form(...),
        confirm_password: str = Form(...)
):
    """Регистрация нового пользователя"""
    if password != confirm_password:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Пароли не совпадают"
        })

    users = load_users()

    if username in users:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Пользователь уже существует"
        })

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

    response = RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    response.set_cookie(key="session_id", value=session_id)
    return response


@app.get("/logout")
async def logout():
    """Выход из системы"""
    response = RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    response.delete_cookie(key="session_id")
    return response


# ==================== 3. ЭНДПОИНТЫ ОБУЧЕНИЯ МОДЕЛИ ====================

@app.get("/train", response_class=HTMLResponse)
async def train_page(request: Request):
    """Страница обучения модели"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login")

    return templates.TemplateResponse("train.html", {
        "request": request,
        "user": user,
        "page": "train"
    })


@app.post("/api/train")
async def train_model(request: Request, episodes: int = Form(100)):
    """Обучение модели на заданное количество эпизодов"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    init_story_system()

    # Выполняем обучение асинхронно
    results = []
    for episode in range(episodes):
        result = story_system.mdp_engine.train_episode()
        if episode % (episodes // 10) == 0 or episode == episodes - 1:
            results.append({
                "episode": episode,
                "reward": result["total_reward"],
                "accuracy": result["final_state"].historical_accuracy
            })

    # Сохраняем модель
    save_model()

    return JSONResponse({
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


@app.get("/api/model/stats")
async def get_model_stats(request: Request):
    """Получение статистики модели"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    init_story_system()

    if not story_system:
        return JSONResponse({"error": "Модель не инициализирована"}, status_code=400)

    stats = story_system.mdp_engine.stats
    return JSONResponse({
        "total_episodes": len(stats["total_rewards"]),
        "avg_reward": sum(stats["total_rewards"]) / len(stats["total_rewards"]) if stats["total_rewards"] else 0,
        "avg_accuracy": sum(stats["historical_accuracy"]) / len(stats["historical_accuracy"]) if stats[
            "historical_accuracy"] else 0,
        "scenes_visited": dict(stats["scenes_visited"])
    })


# ==================== 4. ЭНДПОИНТЫ ГРАФА ====================

@app.get("/graph", response_class=HTMLResponse)
async def graph_page(request: Request):
    """Страница визуализации графа"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login")

    init_story_system()

    return templates.TemplateResponse("graph.html", {
        "request": request,
        "user": user,
        "page": "graph",
        "scenes": story_system.story_graph.scenes if story_system else {}
    })


@app.get("/api/graph/data")
async def get_graph_data(request: Request):
    """Получение данных графа для визуализации"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    init_story_system()

    if not story_system:
        return JSONResponse({"error": "Модель не инициализирована"}, status_code=400)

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

    return JSONResponse(graph_data)


# ==================== 5. ЭНДПОИНТЫ ИГРЫ ====================

@app.get("/play", response_class=HTMLResponse)
async def play_page(request: Request):
    """Страница игры"""
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login")

    init_story_system()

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

    return templates.TemplateResponse("play.html", {
        "request": request,
        "user": user,
        "page": "play",
        "game_state": game_state,
        "current_scene": current_scene,
        "available_actions": story_system.story_graph.get_available_actions(game_state["scene_id"])
    })


@app.get("/api/game/state")
async def get_game_state(request: Request):
    """Получение текущего состояния игры"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    init_story_system()

    user_id = user["user_id"]
    if user_id not in current_games:
        return JSONResponse({"error": "Игра не начата"}, status_code=400)

    game_state = current_games[user_id]
    current_scene = story_system.story_graph.scenes[game_state["scene_id"]]

    return JSONResponse({
        "game_state": game_state,
        "current_scene": current_scene,
        "available_actions": [a.value for a in story_system.story_graph.get_available_actions(game_state["scene_id"])]
    })


@app.post("/api/game/action")
async def perform_action(request: Request, action_str: str = Form(...)):
    """Выполнение действия в игре"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    init_story_system()

    user_id = user["user_id"]
    if user_id not in current_games:
        return JSONResponse({"error": "Игра не начата"}, status_code=400)

    game_state = current_games[user_id]

    # Преобразуем строку действия в ActionType
    action = None
    for act in ActionType:
        if act.value == action_str:
            action = act
            break

    if not action:
        return JSONResponse({"error": "Неверное действие"}, status_code=400)

    # Получаем возможные переходы
    possible_next = story_system.story_graph.get_next_scenes(game_state["scene_id"], action)

    if not possible_next:
        return JSONResponse({"error": "Действие недоступно"}, status_code=400)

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

    return JSONResponse({
        "success": True,
        "next_scene_id": next_scene_id,
        "next_scene_name": "ПОБЕДА!" if is_victory else story_system.story_graph.scenes[next_scene_id]["name"],
        "reward": reward,
        "total_score": game_state["score"],
        "player_state": player_state_obj.__dict__,
        "is_victory": is_victory,
        "action_taken": action_str
    })


@app.post("/api/game/restart")
async def restart_game(request: Request):
    """Перезапуск игры"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    user_id = user["user_id"]

    current_games[user_id] = {
        "scene_id": story_system.story_graph.start_scene_id,
        "player_state": PlayerState().__dict__,
        "path_history": [story_system.story_graph.start_scene_id],
        "action_history": [],
        "score": 0,
        "started_at": datetime.now().isoformat()
    }

    return JSONResponse({
        "success": True,
        "message": "Игра перезапущена"
    })


@app.get("/api/game/history")
async def get_game_history(request: Request):
    """Получение истории игр пользователя"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    users = load_users()
    user_data = users.get(user["user_id"], {})

    return JSONResponse({
        "stats": user_data.get("stats", {}),
        "current_game": current_games.get(user["user_id"])
    })


@app.get("/api/game/state")
async def get_game_state(request: Request):
    """Получение текущего состояния игры"""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "Требуется авторизация"}, status_code=401)

    init_story_system()

    user_id = user["user_id"]
    if user_id not in current_games:
        return JSONResponse({"error": "Игра не начата"}, status_code=400)

    game_state = current_games[user_id]
    current_scene = story_system.story_graph.scenes[game_state["scene_id"]]

    # Получаем доступные действия
    available_actions = story_system.story_graph.get_available_actions(game_state["scene_id"])

    return JSONResponse({
        "game_state": game_state,
        "current_scene": current_scene,
        "available_actions": [a.value for a in available_actions] if available_actions else []
    })

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)