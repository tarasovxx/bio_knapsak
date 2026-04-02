import pandas as pd

from .generate import KnapsackInstance
from .solvers import BruteForceResult, GAResult


def build_dataframe(
    tasks: list[KnapsackInstance],
    bf_results: list[BruteForceResult],
    ga_results: list[GAResult],
) -> pd.DataFrame:
    """Объединяет задачи и результаты обоих алгоритмов."""
    rows = []
    for t, bf, ga in zip(tasks, bf_results, ga_results):
        rows.append(
            {
                "vec_idx": t.vec_idx,
                "task_idx": t.task_idx,
                "target": t.target,
                "bf_time_first": bf.time_first,
                "bf_time_all": bf.time_all,
                "bf_num_solutions": bf.num_solutions,
                "ga_time": ga.elapsed,
                "ga_fitness": ga.best_fitness,
                "ga_stop": ga.stop_reason,
                "ga_generations": ga.last_generation,
                "ga_exact": ga.best_fitness == 0,
            }
        )
    return pd.DataFrame(rows)


def dataframe_from_db(rows: list[dict]) -> pd.DataFrame:
    """Строит DataFrame из строк, загруженных через storage.load_all_results."""
    df = pd.DataFrame(rows)
    df["ga_exact"] = df["ga_fitness"] == 0
    return df


def _print_moments(series: pd.Series, label: str) -> None:
    """Печатает среднее, дисперсию и СКО для серии."""
    print(f"  {label}:")
    print(f"    среднее = {series.mean():.6f}")
    print(f"    дисперсия = {series.var():.6f}")
    print(f"    СКО = {series.std():.6f}")


def print_statistics(df: pd.DataFrame) -> None:
    """Выводит сводную статистику по экспериментам."""
    sep = "=" * 70
    print(f"\n{sep}")
    print("СВОДНАЯ СТАТИСТИКА")
    print(sep)

    n_exact = int(df["ga_exact"].sum())
    print(f"\nВсего задач: {len(df)}")
    print(f"Точно решённых ГА: {n_exact} "
          f"({df['ga_exact'].mean() * 100:.1f}%)")

    # Полный перебор
    print("\n--- Полный перебор ---")
    _print_moments(df["bf_time_first"], "Время первого решения, с")
    _print_moments(df["bf_time_all"], "Время полного перебора, с")
    _print_moments(df["bf_num_solutions"], "Кол-во решений")

    # ГА — только точные
    exact = df[df["ga_exact"]]
    print("\n--- ГА (только точные решения) ---")
    if len(exact) > 0:
        _print_moments(exact["ga_time"], "Время работы, с")
        _print_moments(exact["ga_generations"], "Число поколений")
    else:
        print("  Нет точных решений!")

    # ГА — все задачи
    print("\n--- ГА (все задачи) ---")
    _print_moments(df["ga_time"], "Время работы, с")

    # Количество хромосом в поколении (из config)
    from . import config
    print(f"\nКоличество хромосом в поколении: {config.POP_SIZE}")

    # Причины остановки
    print("\n--- Причины остановки ГА ---")
    for reason, cnt in df["ga_stop"].value_counts().items():
        print(f"  {reason}: {cnt} ({cnt / len(df) * 100:.1f}%)")

    print(sep)
