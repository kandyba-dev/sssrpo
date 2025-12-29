from story_system import InteractiveStorySystem


def main():
    """Основная функция запуска системы"""

    # Создаем и запускаем интерактивную систему

    system = InteractiveStorySystem()
    # system.story_graph.visualize(system.path_history)

    # Запускаем интерактивную сессию
    system.run_interactive_session()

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