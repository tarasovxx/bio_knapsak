#!/usr/bin/env python3
"""
Точка входа: генерация → решение → сохранение в SQLite → анализ → графики.

Запуск:
    python main.py
"""

import random
import time

import numpy as np

from knapsack import (
    brute_force,
    generate_dataset,
    genetic_algorithm,
    init_db,
    load_all_results,
    save_bf_result,
    save_ga_result,
    save_task,
    save_vector,
)
from knapsack import config
from knapsack.analysis import dataframe_from_db, print_statistics
from knapsack.plots import plot_results


def main() -> None:
    random.seed(config.SEED)
    np.random.seed(config.SEED)

    print("=" * 70)
    print(f"ЗАДАЧА О РЮКЗАКЕ — Вариант 2  (n={config.N}, amax={config.AMAX})")
    print("=" * 70)

    # 1. Инициализация БД
    conn = init_db()
    print(f"\nБД: {conn.execute('PRAGMA database_list').fetchone()[2]}")

    # 2. Генерация задач
    print("Генерация задач...")
    tasks = generate_dataset()
    total = len(tasks)
    print(
        f"Сгенерировано {total} задач "
        f"({config.NUM_VECTORS} векторов × {config.TASKS_PER_VECTOR} задач)"
    )

    # Сохраняем векторы и задачи в БД
    saved_vecs: set[int] = set()
    for task in tasks:
        if task.vec_idx not in saved_vecs:
            save_vector(conn, task.vec_idx, config.N, config.AMAX,
                        task.weights)
            saved_vecs.add(task.vec_idx)
        save_task(conn, task)
    conn.commit()

    # 3. Решение
    print("\nЗапуск экспериментов...\n")
    t0 = time.perf_counter()

    for i, task in enumerate(tasks):
        tag = f"[{i + 1:3d}/{total}] vec={task.vec_idx:2d} task={task.task_idx:2d}"

        # Полный перебор
        bf = brute_force(task.weights, task.target)
        save_bf_result(conn, task, bf)

        # ГА: лимит = 2× время полного перебора (минимум 0.5 с)
        ga_limit = max(bf.time_all * 2.0, 0.5)
        ga = genetic_algorithm(task.weights, task.target, ga_limit)
        save_ga_result(conn, task, ga)

        conn.commit()

        status = "OK" if ga.best_fitness == 0 else f"fit={ga.best_fitness}"
        print(
            f"{tag}  bf={bf.time_all:.4f}s  "
            f"ga={ga.elapsed:.4f}s [{ga.stop_reason:9s}] {status}"
        )

    wall = time.perf_counter() - t0
    print(f"\nОбщее время: {wall:.1f} с")

    # 4. Анализ из БД
    rows = load_all_results(conn)
    conn.close()

    df = dataframe_from_db(rows)
    df.to_csv("knapsack_results.csv", index=False)
    print("Результаты сохранены в knapsack_results.csv и knapsack_results.db")

    print_statistics(df)

    # 5. Визуализация
    plot_results(df)


if __name__ == "__main__":
    main()
