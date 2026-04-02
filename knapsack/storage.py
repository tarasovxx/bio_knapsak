"""Хранение результатов экспериментов в SQLite."""

import json
import sqlite3
from pathlib import Path

from .generate import KnapsackInstance
from .solvers import BruteForceResult, GAResult

DB_PATH = Path("knapsack_results.db")


def init_db(path: Path = DB_PATH) -> sqlite3.Connection:
    """Создаёт БД и таблицы, если их нет."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS vectors (
            vec_idx   INTEGER PRIMARY KEY,
            n         INTEGER NOT NULL,
            a_max     INTEGER NOT NULL,
            weights   TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS tasks (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            vec_idx   INTEGER NOT NULL,
            task_idx  INTEGER NOT NULL,
            target    INTEGER NOT NULL,
            known_mask TEXT   NOT NULL,
            FOREIGN KEY (vec_idx) REFERENCES vectors(vec_idx),
            UNIQUE (vec_idx, task_idx)
        );

        CREATE TABLE IF NOT EXISTS bf_results (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            vec_idx        INTEGER NOT NULL,
            task_idx       INTEGER NOT NULL,
            time_first     REAL    NOT NULL,
            time_all       REAL    NOT NULL,
            num_solutions  INTEGER NOT NULL,
            FOREIGN KEY (vec_idx) REFERENCES vectors(vec_idx),
            UNIQUE (vec_idx, task_idx)
        );

        CREATE TABLE IF NOT EXISTS ga_results (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            vec_idx         INTEGER NOT NULL,
            task_idx        INTEGER NOT NULL,
            elapsed         REAL    NOT NULL,
            best_fitness    INTEGER NOT NULL,
            stop_reason     TEXT    NOT NULL,
            last_generation INTEGER NOT NULL,
            solution        TEXT    NOT NULL,
            FOREIGN KEY (vec_idx) REFERENCES vectors(vec_idx),
            UNIQUE (vec_idx, task_idx)
        );
    """)
    conn.commit()
    return conn


def save_vector(conn: sqlite3.Connection, vec_idx: int,
                n: int, a_max: int, weights: list[int]) -> None:
    """Сохраняет весовой вектор (INSERT OR IGNORE)."""
    conn.execute(
        "INSERT OR IGNORE INTO vectors (vec_idx, n, a_max, weights) "
        "VALUES (?, ?, ?, ?)",
        (vec_idx, n, a_max, json.dumps(weights)),
    )


def save_task(conn: sqlite3.Connection, task: KnapsackInstance) -> None:
    """Сохраняет экземпляр задачи."""
    conn.execute(
        "INSERT OR IGNORE INTO tasks (vec_idx, task_idx, target, known_mask) "
        "VALUES (?, ?, ?, ?)",
        (task.vec_idx, task.task_idx, task.target,
         json.dumps(task.known_mask)),
    )


def save_bf_result(conn: sqlite3.Connection, task: KnapsackInstance,
                   result: BruteForceResult) -> None:
    """Сохраняет результат полного перебора."""
    conn.execute(
        "INSERT OR REPLACE INTO bf_results "
        "(vec_idx, task_idx, time_first, time_all, num_solutions) "
        "VALUES (?, ?, ?, ?, ?)",
        (task.vec_idx, task.task_idx,
         result.time_first, result.time_all, result.num_solutions),
    )


def save_ga_result(conn: sqlite3.Connection, task: KnapsackInstance,
                   result: GAResult) -> None:
    """Сохраняет результат генетического алгоритма."""
    conn.execute(
        "INSERT OR REPLACE INTO ga_results "
        "(vec_idx, task_idx, elapsed, best_fitness, stop_reason, "
        "last_generation, solution) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (task.vec_idx, task.task_idx,
         result.elapsed, result.best_fitness, result.stop_reason,
         result.last_generation, json.dumps(result.solution)),
    )


def load_all_results(conn: sqlite3.Connection) -> list[dict]:
    """Загружает все результаты через JOIN трёх таблиц."""
    rows = conn.execute("""
        SELECT
            t.vec_idx,
            t.task_idx,
            t.target,
            b.time_first  AS bf_time_first,
            b.time_all    AS bf_time_all,
            b.num_solutions AS bf_num_solutions,
            g.elapsed     AS ga_time,
            g.best_fitness AS ga_fitness,
            g.stop_reason AS ga_stop,
            g.last_generation AS ga_generations
        FROM tasks t
        JOIN bf_results b ON t.vec_idx = b.vec_idx
                         AND t.task_idx = b.task_idx
        JOIN ga_results g ON t.vec_idx = g.vec_idx
                         AND t.task_idx = g.task_idx
        ORDER BY t.vec_idx, t.task_idx
    """).fetchall()
    return [dict(r) for r in rows]
