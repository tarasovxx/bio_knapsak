"""Генерация рюкзачных векторов и экземпляров задач."""

import random
from dataclasses import dataclass

from . import config


@dataclass
class KnapsackInstance:
    """Один экземпляр задачи о рюкзаке."""

    vec_idx: int
    task_idx: int
    weights: list[int]
    target: int
    known_mask: list[int]


def make_weight_vector(n: int, amax: int) -> list[int]:
    """Случайный вектор весов длины n, каждый вес из [1, amax]."""
    return sorted(
        [random.randint(1, amax) for _ in range(n)],
        reverse=True,
    )


def make_task(
    weights: list[int], vec_idx: int, task_idx: int,
) -> KnapsackInstance:
    """Создаёт экземпляр задачи с гарантированным решением."""
    n = len(weights)
    k = max(1, int(n * random.uniform(*config.ITEM_RATIO_RANGE)))
    chosen = random.sample(range(n), k)
    mask = [0] * n
    for i in chosen:
        mask[i] = 1
    target = sum(w * m for w, m in zip(weights, mask))
    return KnapsackInstance(
        vec_idx=vec_idx,
        task_idx=task_idx,
        weights=weights,
        target=target,
        known_mask=mask,
    )


def generate_dataset() -> list[KnapsackInstance]:
    """Генерирует полный набор задач по параметрам из config."""
    tasks: list[KnapsackInstance] = []
    for vi in range(config.NUM_VECTORS):
        wv = make_weight_vector(config.N, config.AMAX)
        for ti in range(config.TASKS_PER_VECTOR):
            tasks.append(make_task(wv, vi, ti))
    return tasks
