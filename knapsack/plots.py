"""Визуализация результатов экспериментов."""

import matplotlib.pyplot as plt
import pandas as pd


def plot_results(df: pd.DataFrame, save_path: str = "knapsack_results.png") -> None:
    """
    Строит два графика:
    1) Средние времена (brute force first / all, GA) по векторам.
    2) Доля точных решений ГА по векторам.
    """
    vec = df.groupby("vec_idx").agg(
        bf_first=("bf_time_first", "mean"),
        bf_all=("bf_time_all", "mean"),
        ga_mean=("ga_time", "mean"),
        ga_exact_ratio=("ga_exact", "mean"),
    )

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

    # ── График 1: времена ───────────────────────────────────────────
    xs = vec.index
    ax1.plot(xs, vec["bf_first"], "o-", ms=4,
             label="Перебор (первое решение)")
    ax1.plot(xs, vec["bf_all"], "s-", ms=4,
             label="Перебор (все решения)")
    ax1.plot(xs, vec["ga_mean"], "^-", ms=4,
             label="ГА (среднее)")
    ax1.set_xlabel("Индекс вектора")
    ax1.set_ylabel("Среднее время, с")
    ax1.set_title("Сравнение времён работы по весовым векторам")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # ── График 2: точность ГА ───────────────────────────────────────
    ax2.bar(xs, vec["ga_exact_ratio"] * 100, color="steelblue")
    ax2.set_xlabel("Индекс вектора")
    ax2.set_ylabel("Доля точных решений, %")
    ax2.set_title("Точность генетического алгоритма по векторам")
    ax2.set_ylim(0, 105)
    ax2.grid(True, alpha=0.3, axis="y")

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    print(f"\nГрафик сохранён в {save_path}")
    plt.show()
