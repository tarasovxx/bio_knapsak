"""
Решатели задачи о рюкзаке.

Полный перебор (brute force) и генетический алгоритм с локальным поиском.
"""

import itertools
import random
import time
from dataclasses import dataclass, field

import numpy as np

from . import config


# ── Результаты ──────────────────────────────────────────────────────

@dataclass
class BruteForceResult:
    """Результат полного перебора."""

    time_first: float
    time_all: float
    num_solutions: int


@dataclass
class GAResult:
    """Результат работы генетического алгоритма."""

    elapsed: float
    best_fitness: int
    stop_reason: str   # "exact" | "stagnation" | "timeout"
    last_generation: int
    solution: list[int] = field(default_factory=list)


# ── Полный перебор ──────────────────────────────────────────────────

def brute_force(weights: list[int], target: int) -> BruteForceResult:
    """
    Перебирает все 2^n подмножеств через itertools.combinations.
    Фиксирует время первого решения и время полного перебора.
    """
    n = len(weights)
    found = 0
    time_first = -1.0
    t0 = time.perf_counter()

    for r in range(n + 1):
        for combo in itertools.combinations(range(n), r):
            s = sum(weights[i] for i in combo)
            if s == target:
                found += 1
                if found == 1:
                    time_first = time.perf_counter() - t0

    elapsed = time.perf_counter() - t0
    if found == 0:
        time_first = elapsed
    return BruteForceResult(
        time_first=time_first,
        time_all=elapsed,
        num_solutions=found,
    )


# ── Вспомогательные функции ГА ─────────────────────────────────────

def _fitness(chrom: np.ndarray, weights: np.ndarray, target: int) -> int:
    """Абсолютная разность суммы выбранных весов и целевого веса."""
    return int(abs(int(np.dot(chrom, weights)) - target))


def _init_population(
    size: int, n: int, weights: np.ndarray, target: int,
) -> np.ndarray:
    """
    Начальная популяция с разной плотностью единиц:
    каждая хромосома инициализируется случайной плотностью вокруг
    target / sum(weights), что даёт разнообразные стартовые точки.
    """
    pop = np.zeros((size, n), dtype=np.int8)
    total_w = int(weights.sum())
    base = target / total_w if total_w > 0 else 0.5
    for i in range(size):
        d = float(np.clip(base + np.random.uniform(-0.3, 0.3), 0.05, 0.95))
        pop[i] = (np.random.random(n) < d).astype(np.int8)
    return pop


def _tournament_select(
    pop: np.ndarray, fits: np.ndarray, k: int = 3,
) -> np.ndarray:
    """Турнирная селекция: лучший из k случайных."""
    idx = np.random.randint(0, len(pop), size=k)
    return pop[idx[np.argmin(fits[idx])]].copy()


def _two_point_crossover(
    p1: np.ndarray, p2: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Двухточечный кроссинговер."""
    n = len(p1)
    a, b = sorted(random.sample(range(1, n), 2))
    c1, c2 = p1.copy(), p2.copy()
    c1[a:b], c2[a:b] = p2[a:b].copy(), p1[a:b].copy()
    return c1, c2


def _mutate(chrom: np.ndarray, rate: float) -> np.ndarray:
    """Побитовая мутация с заданной вероятностью на бит."""
    mask = np.random.random(len(chrom)) < rate
    chrom[mask] ^= 1
    return chrom


def _local_search(
    chrom: np.ndarray, weights: np.ndarray, target: int,
) -> tuple[np.ndarray, int]:
    """
    Локальный поиск: одиночные перевороты + парные обмены (swap).
    Для n=24 — C(24,2)=276 пар, выполняется быстро.
    """
    best = chrom.copy()
    cur_sum = int(np.dot(best, weights))
    best_fit = abs(cur_sum - target)

    improved = True
    while improved and best_fit > 0:
        improved = False

        # Одиночные перевороты
        for i in np.random.permutation(len(best)):
            delta = int(weights[i]) * (1 - 2 * int(best[i]))
            new_fit = abs(cur_sum + delta - target)
            if new_fit < best_fit:
                best[i] ^= 1
                cur_sum += delta
                best_fit = new_fit
                improved = True
                if best_fit == 0:
                    return best, 0

        # Парные обмены: включаем i, выключаем j
        ones = np.where(best == 1)[0]
        zeros = np.where(best == 0)[0]
        for i in zeros:
            for j in ones:
                delta = int(weights[i]) - int(weights[j])
                new_fit = abs(cur_sum + delta - target)
                if new_fit < best_fit:
                    best[i] = 1
                    best[j] = 0
                    cur_sum += delta
                    best_fit = new_fit
                    improved = True
                    if best_fit == 0:
                        return best, 0

    return best, best_fit


# ── Генетический алгоритм ──────────────────────────────────────────

def genetic_algorithm(
    weights: list[int],
    target: int,
    time_limit: float,
) -> GAResult:
    """
    ГА для задачи о рюкзаке с перезапуском при стагнации.

    Условия прекращения (соответствуют заданию):
      1) fitness = 0 — точное решение найдено;
      2) нет улучшения fitness на последних STAGNATION_LIMIT=2 итерациях
         → локальный поиск + перезапуск популяции; если после перезапуска
         время исчерпано — остановка с причиной "stagnation";
      3) время работы ≥ time_limit (2× время brute force) — остановка
         с причиной "timeout".
    """
    n = len(weights)
    w_arr = np.array(weights, dtype=np.int64)

    pop = _init_population(config.POP_SIZE, n, w_arr, target)
    fits = np.array([_fitness(ch, w_arr, target) for ch in pop])

    best_fit = int(fits.min())
    best_chrom = pop[fits.argmin()].copy()
    stagnation = 0
    gen = 0
    t0 = time.perf_counter()

    while True:
        # Условие 1: точное решение
        if best_fit == 0:
            return GAResult(
                elapsed=time.perf_counter() - t0,
                best_fitness=0,
                stop_reason="exact",
                last_generation=gen,
                solution=best_chrom.tolist(),
            )

        # Условие 3: таймаут
        if time.perf_counter() - t0 >= time_limit:
            return GAResult(
                elapsed=time.perf_counter() - t0,
                best_fitness=best_fit,
                stop_reason="timeout",
                last_generation=gen,
                solution=best_chrom.tolist(),
            )

        # Условие 2: стагнация → локальный поиск + перезапуск
        if stagnation >= config.STAGNATION_LIMIT:
            ls_chrom, ls_fit = _local_search(best_chrom, w_arr, target)
            if ls_fit < best_fit:
                best_fit = ls_fit
                best_chrom = ls_chrom

            if best_fit == 0:
                return GAResult(
                    elapsed=time.perf_counter() - t0,
                    best_fitness=0,
                    stop_reason="exact",
                    last_generation=gen,
                    solution=best_chrom.tolist(),
                )

            # Время исчерпано после локального поиска — останавливаемся
            if time.perf_counter() - t0 >= time_limit:
                return GAResult(
                    elapsed=time.perf_counter() - t0,
                    best_fitness=best_fit,
                    stop_reason="stagnation",
                    last_generation=gen,
                    solution=best_chrom.tolist(),
                )

            # Перезапуск: новая случайная популяция, лучшая хромосома сохраняется
            pop = _init_population(config.POP_SIZE, n, w_arr, target)
            pop[0] = best_chrom.copy()
            fits = np.array([_fitness(ch, w_arr, target) for ch in pop])
            stagnation = 0
            continue

        # ── Новое поколение ────────────────────────────────────────

        elite_idx = np.argsort(fits)[: config.ELITE_COUNT]
        new_pop = [pop[i].copy() for i in elite_idx]

        while len(new_pop) < config.POP_SIZE:
            p1 = _tournament_select(pop, fits)
            p2 = _tournament_select(pop, fits)
            if random.random() < config.CROSSOVER_RATE:
                c1, c2 = _two_point_crossover(p1, p2)
            else:
                c1, c2 = p1, p2
            new_pop.append(_mutate(c1, config.MUTATION_RATE))
            if len(new_pop) < config.POP_SIZE:
                new_pop.append(_mutate(c2, config.MUTATION_RATE))

        pop = np.array(new_pop, dtype=np.int8)
        fits = np.array([_fitness(ch, w_arr, target) for ch in pop])

        # Обновление лучшего
        gen_best = int(fits.min())
        if gen_best < best_fit:
            best_fit = gen_best
            best_chrom = pop[fits.argmin()].copy()
            stagnation = 0
        else:
            stagnation += 1

        gen += 1
