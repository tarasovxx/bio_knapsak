# Задача о рюкзаке (0-1 Knapsack Problem)

Лабораторная работа 1 по биоинспирированным алгоритмам.
**Вариант 2:** n = 24, a_max = 2^24 / 1.0 = 16 777 216, без модуля.

![knapsack_results.png](knapsack_results.png)

## Структура проекта

```
bioalg_knapsack/
├── main.py                    # точка входа — пайплайн
├── knapsack/                  # пакет с логикой
│   ├── __init__.py            # публичный API пакета
│   ├── config.py              # параметры варианта и гиперпараметры ГА
│   ├── generate.py            # генерация весовых векторов и задач
│   ├── solvers.py             # полный перебор + генетический алгоритм
│   ├── storage.py             # SQLite — хранение результатов
│   ├── analysis.py            # сборка DataFrame и статистика
│   └── plots.py               # графики matplotlib
├── knapsack_results.db        # SQLite-база (после запуска)
├── knapsack_results.csv       # результаты таблицей (после запуска)
├── knapsack_results.png       # графики (после запуска)
└── README.md
```

## Установка зависимостей

```bash
pip install numpy pandas matplotlib
```

Python >= 3.10.

## Запуск

```bash
python main.py
```

Скрипт последовательно:
1. Создаёт / открывает SQLite-базу `knapsack_results.db`.
2. Генерирует набор задач (по умолчанию 10 векторов × 10 задач).
3. Решает каждую задачу полным перебором и генетическим алгоритмом, сохраняя результаты в БД после каждой задачи.
4. Загружает результаты из БД, выводит сводную статистику в консоль.
5. Сохраняет CSV и строит графики.

### Настройка параметров

Все параметры находятся в `knapsack/config.py`:

| Параметр | Значение | Описание |
|----------|----------|----------|
| `N` | 24 | Длина рюкзачного вектора |
| `AMAX` | 16 777 216 | Максимальный вес предмета |
| `NUM_VECTORS` | 10 | Количество весовых векторов |
| `TASKS_PER_VECTOR` | 10 | Задач на каждый вектор |
| `POP_SIZE` | 300 | Размер популяции ГА |
| `CROSSOVER_RATE` | 0.85 | Вероятность кроссинговера |
| `MUTATION_RATE` | 0.06 | Базовая вероятность мутации |
| `STAGNATION_LIMIT` | 2 | Поколений без улучшения до перезапуска |

## Хранение данных (SQLite)

Результаты сохраняются в `knapsack_results.db` — четыре таблицы:

- **vectors** — весовые векторы (vec_idx, n, a_max, weights JSON).
- **tasks** — экземпляры задач (vec_idx, task_idx, target, known_mask JSON).
- **bf_results** — результаты полного перебора (time_first, time_all, num_solutions).
- **ga_results** — результаты ГА (elapsed, best_fitness, stop_reason, last_generation, solution JSON).

Просмотр результатов:
```bash
sqlite3 knapsack_results.db "SELECT * FROM ga_results LIMIT 5;"
```

```
~/U/MEPhi/bioalg/bioalg_knapsack main !21 ?7 ❯ sqlite3 knapsack_results.db "SELECT * FROM ga_results LIMIT 5;"        IaC_lab 16:35:02
1|0|0|18.5130162919995|6|timeout|5127|[1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0]
2|0|1|8.40009306557477e-08|0|exact|0|[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0]
3|0|2|8.73619383299956|0|exact|2436|[0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1]
4|0|3|18.5919427500012|56|timeout|5142|[0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0]
5|0|4|18.3294742920007|38|timeout|5154|[1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1]
```

Сводный запрос:
```sql
SELECT t.vec_idx, t.task_idx, t.target,
       b.time_all AS bf_time, g.elapsed AS ga_time,
       g.stop_reason, g.best_fitness
FROM tasks t
JOIN bf_results b ON t.vec_idx = b.vec_idx AND t.task_idx = b.task_idx
JOIN ga_results g ON t.vec_idx = g.vec_idx AND t.task_idx = g.task_idx
LIMIT 10;
```

```
/U/MEPhi/bioalg/bioalg_knapsack main !21 ?7 ❯ sqlite3 knapsack_results.db "SELECT t.vec_idx, t.task_idx, t.target,   IaC_lab 16:34:53
       b.time_all AS bf_time, g.elapsed AS ga_time,
       g.stop_reason, g.best_fitness
FROM tasks t
JOIN bf_results b ON t.vec_idx = b.vec_idx AND t.task_idx = b.task_idx
JOIN ga_results g ON t.vec_idx = g.vec_idx AND t.task_idx = g.task_idx
LIMIT 10;"
0|0|87123171|9.25597583300078|18.5130162919995|timeout|6
0|1|17018716|9.17948629199964|8.40009306557477e-08|exact|0
0|2|58677238|9.17889541699878|8.73619383299956|exact|0
0|3|58309749|9.29569445800007|18.5919427500012|timeout|56
0|4|102048914|9.16459616599968|18.3294742920007|timeout|38
0|5|44754684|9.13257799999883|18.2663910419997|timeout|75
0|6|31217344|9.14622908299862|0.020788874999198|exact|0
0|7|26940708|9.23894133300018|0.165185290999943|exact|0
0|8|66209844|9.22506962499938|8.1988941669988|exact|0
0|9|82984085|9.15433733400096|18.309791791|timeout|1
~/U/MEPhi/bioalg/bioalg_knapsack main !21 ?7 ❯          
```

## Алгоритмы

### Полный перебор

Перебирает все 2^n подмножеств через `itertools.combinations`.
Фиксирует время нахождения первого решения, время полного перебора
и общее количество решений.

### Генетический алгоритм (мемотический)

| Компонент | Реализация |
|-----------|------------|
| Представление | Бинарная хромосома длины n |
| Инициализация | Разная плотность единиц вокруг target/sum(weights) |
| Селекция | Турнирная (k = 3) |
| Кроссинговер | Двухточечный |
| Мутация | Побитовая, адаптивная (растёт при стагнации) |
| Элитизм | 6 лучших особей переносятся в новое поколение |
| Локальный поиск | Побитовые перевороты + парные обмены |
| Перезапуск | При стагнации — локальный поиск + новая популяция с лучшей хромосомой |
| Фитнесс | \|сумма_выбранных − целевой_вес\| → min (0 = точное решение) |

**Условия остановки:**
1. Фитнесс достиг нуля (точное решение).
2. Нет улучшения фитнесс-функции на последних 2 итерациях → локальный поиск + перезапуск популяции. Если время исчерпано — остановка.
3. Время работы превысило 2× время полного перебора для этого экземпляра.

## Выходные данные

### Консоль

Для каждой задачи выводится строка:
```
[  1/100] vec= 0 task= 0  bf=7.29s  ga=0.004s [exact    ] OK
```

Результат полного прогона
```
~/U/MEPhi/bioalg/bioalg_knapsack main !3 ?8 ❯ python3 main.py                                                         IaC_lab 11:27:22
======================================================================
ЗАДАЧА О РЮКЗАКЕ — Вариант 2  (n=24, amax=16777216)
======================================================================

БД: /Users/alfa/Universities/MEPhi/bioalg/bioalg_knapsack/knapsack_results.db
Генерация задач...
Сгенерировано 500 задач (50 векторов × 10 задач)

Запуск экспериментов...

[  1/500] vec= 0 task= 0  bf=9.2560s  ga=18.5130s [timeout  ] fit=6
[  2/500] vec= 0 task= 1  bf=9.1795s  ga=0.0000s [exact    ] OK
[  3/500] vec= 0 task= 2  bf=9.1789s  ga=8.7362s [exact    ] OK
[  4/500] vec= 0 task= 3  bf=9.2957s  ga=18.5919s [timeout  ] fit=56
[  5/500] vec= 0 task= 4  bf=9.1646s  ga=18.3295s [timeout  ] fit=38
[  6/500] vec= 0 task= 5  bf=9.1326s  ga=18.2664s [timeout  ] fit=75
[  7/500] vec= 0 task= 6  bf=9.1462s  ga=0.0208s [exact    ] OK
[  8/500] vec= 0 task= 7  bf=9.2389s  ga=0.1652s [exact    ] OK
[  9/500] vec= 0 task= 8  bf=9.2251s  ga=8.1989s [exact    ] OK
[ 10/500] vec= 0 task= 9  bf=9.1543s  ga=18.3098s [timeout  ] fit=1
[ 11/500] vec= 1 task= 0  bf=9.1727s  ga=6.8875s [exact    ] OK
[ 12/500] vec= 1 task= 1  bf=9.1347s  ga=13.7406s [exact    ] OK
[ 13/500] vec= 1 task= 2  bf=9.1437s  ga=8.5326s [exact    ] OK
[ 14/500] vec= 1 task= 3  bf=9.1291s  ga=2.8083s [exact    ] OK
[ 15/500] vec= 1 task= 4  bf=9.1373s  ga=18.2759s [timeout  ] fit=32
[ 16/500] vec= 1 task= 5  bf=9.1456s  ga=0.0211s [exact    ] OK
[ 17/500] vec= 1 task= 6  bf=9.1471s  ga=0.1026s [exact    ] OK
[ 18/500] vec= 1 task= 7  bf=9.1663s  ga=0.1283s [exact    ] OK
[ 19/500] vec= 1 task= 8  bf=9.1698s  ga=0.0028s [exact    ] OK
[ 20/500] vec= 1 task= 9  bf=9.1708s  ga=0.1764s [exact    ] OK
[ 21/500] vec= 2 task= 0  bf=9.1962s  ga=14.1519s [exact    ] OK
[ 22/500] vec= 2 task= 1  bf=9.1306s  ga=6.8615s [exact    ] OK
[ 23/500] vec= 2 task= 2  bf=9.1437s  ga=18.2881s [timeout  ] fit=14
[ 24/500] vec= 2 task= 3  bf=9.1712s  ga=9.4731s [exact    ] OK
[ 25/500] vec= 2 task= 4  bf=9.1235s  ga=18.2481s [timeout  ] fit=6
[ 26/500] vec= 2 task= 5  bf=9.1549s  ga=2.5201s [exact    ] OK
[ 27/500] vec= 2 task= 6  bf=9.1514s  ga=0.0128s [exact    ] OK
[ 28/500] vec= 2 task= 7  bf=9.1517s  ga=0.1979s [exact    ] OK
[ 29/500] vec= 2 task= 8  bf=9.1278s  ga=0.2541s [exact    ] OK
[ 30/500] vec= 2 task= 9  bf=9.1738s  ga=18.3477s [timeout  ] fit=2
[ 31/500] vec= 3 task= 0  bf=9.1420s  ga=18.2847s [timeout  ] fit=117
[ 32/500] vec= 3 task= 1  bf=9.2767s  ga=18.5541s [timeout  ] fit=17
[ 33/500] vec= 3 task= 2  bf=9.2086s  ga=0.0294s [exact    ] OK
[ 34/500] vec= 3 task= 3  bf=9.2235s  ga=18.4471s [timeout  ] fit=47
[ 35/500] vec= 3 task= 4  bf=9.2101s  ga=18.4221s [timeout  ] fit=47
[ 36/500] vec= 3 task= 5  bf=9.2824s  ga=18.5673s [timeout  ] fit=25
[ 37/500] vec= 3 task= 6  bf=9.2617s  ga=18.5257s [timeout  ] fit=92
[ 38/500] vec= 3 task= 7  bf=9.1933s  ga=13.8520s [exact    ] OK
[ 39/500] vec= 3 task= 8  bf=9.1866s  ga=11.5173s [exact    ] OK
[ 40/500] vec= 3 task= 9  bf=9.2637s  ga=3.6073s [exact    ] OK
[ 41/500] vec= 4 task= 0  bf=9.2432s  ga=18.4883s [timeout  ] fit=2
[ 42/500] vec= 4 task= 1  bf=9.1898s  ga=1.0554s [exact    ] OK
[ 43/500] vec= 4 task= 2  bf=9.1458s  ga=18.2942s [timeout  ] fit=18
[ 44/500] vec= 4 task= 3  bf=9.1318s  ga=0.0550s [exact    ] OK
[ 45/500] vec= 4 task= 4  bf=9.1151s  ga=18.2317s [timeout  ] fit=14
[ 46/500] vec= 4 task= 5  bf=9.1311s  ga=18.2647s [timeout  ] fit=13
[ 47/500] vec= 4 task= 6  bf=9.1483s  ga=18.2968s [timeout  ] fit=10
[ 48/500] vec= 4 task= 7  bf=9.1563s  ga=1.6149s [exact    ] OK
[ 49/500] vec= 4 task= 8  bf=9.2673s  ga=18.5355s [timeout  ] fit=14
[ 50/500] vec= 4 task= 9  bf=9.2181s  ga=1.3146s [exact    ] OK
[ 51/500] vec= 5 task= 0  bf=9.1822s  ga=0.0831s [exact    ] OK
[ 52/500] vec= 5 task= 1  bf=9.3099s  ga=0.4563s [exact    ] OK
[ 53/500] vec= 5 task= 2  bf=9.2173s  ga=5.5409s [exact    ] OK
[ 54/500] vec= 5 task= 3  bf=9.2409s  ga=0.0030s [exact    ] OK
[ 55/500] vec= 5 task= 4  bf=9.2087s  ga=10.5197s [exact    ] OK
[ 56/500] vec= 5 task= 5  bf=9.2132s  ga=18.4267s [timeout  ] fit=48
[ 57/500] vec= 5 task= 6  bf=9.2214s  ga=18.4435s [timeout  ] fit=17
[ 58/500] vec= 5 task= 7  bf=9.1294s  ga=1.1174s [exact    ] OK
[ 59/500] vec= 5 task= 8  bf=9.1686s  ga=7.6862s [exact    ] OK
[ 60/500] vec= 5 task= 9  bf=9.1604s  ga=18.3217s [timeout  ] fit=45
[ 61/500] vec= 6 task= 0  bf=9.1493s  ga=0.1461s [exact    ] OK
[ 62/500] vec= 6 task= 1  bf=9.1494s  ga=18.2990s [timeout  ] fit=21
[ 63/500] vec= 6 task= 2  bf=9.1492s  ga=1.1668s [exact    ] OK
[ 64/500] vec= 6 task= 3  bf=9.1618s  ga=18.3249s [timeout  ] fit=9
[ 65/500] vec= 6 task= 4  bf=9.1318s  ga=18.2654s [timeout  ] fit=4
[ 66/500] vec= 6 task= 5  bf=9.2612s  ga=0.0028s [exact    ] OK
[ 67/500] vec= 6 task= 6  bf=9.1716s  ga=3.9769s [exact    ] OK
[ 68/500] vec= 6 task= 7  bf=9.1194s  ga=0.2008s [exact    ] OK
[ 69/500] vec= 6 task= 8  bf=9.1427s  ga=18.2869s [timeout  ] fit=7
[ 70/500] vec= 6 task= 9  bf=9.2965s  ga=18.5931s [timeout  ] fit=74
[ 71/500] vec= 7 task= 0  bf=9.4837s  ga=0.1395s [exact    ] OK
[ 72/500] vec= 7 task= 1  bf=9.1772s  ga=18.3558s [timeout  ] fit=51
[ 73/500] vec= 7 task= 2  bf=9.2337s  ga=2.7095s [exact    ] OK
[ 74/500] vec= 7 task= 3  bf=9.1851s  ga=18.3718s [timeout  ] fit=26
[ 75/500] vec= 7 task= 4  bf=9.2515s  ga=18.5037s [timeout  ] fit=26
[ 76/500] vec= 7 task= 5  bf=9.1779s  ga=1.0115s [exact    ] OK
[ 77/500] vec= 7 task= 6  bf=9.1907s  ga=4.9326s [exact    ] OK
[ 78/500] vec= 7 task= 7  bf=9.1444s  ga=18.2903s [timeout  ] fit=56
[ 79/500] vec= 7 task= 8  bf=9.1370s  ga=0.0339s [exact    ] OK
[ 80/500] vec= 7 task= 9  bf=9.1565s  ga=1.1813s [exact    ] OK
[ 81/500] vec= 8 task= 0  bf=9.1324s  ga=0.5498s [exact    ] OK
[ 82/500] vec= 8 task= 1  bf=9.2325s  ga=18.4650s [timeout  ] fit=10
[ 83/500] vec= 8 task= 2  bf=9.2074s  ga=18.4170s [timeout  ] fit=35
[ 84/500] vec= 8 task= 3  bf=9.1918s  ga=18.3856s [timeout  ] fit=304
[ 85/500] vec= 8 task= 4  bf=9.2052s  ga=5.3437s [exact    ] OK
[ 86/500] vec= 8 task= 5  bf=9.1818s  ga=0.0139s [exact    ] OK
[ 87/500] vec= 8 task= 6  bf=9.1704s  ga=18.3434s [timeout  ] fit=1
[ 88/500] vec= 8 task= 7  bf=9.1821s  ga=18.3655s [timeout  ] fit=20
[ 89/500] vec= 8 task= 8  bf=9.1488s  ga=0.5122s [exact    ] OK
[ 90/500] vec= 8 task= 9  bf=9.1681s  ga=0.0533s [exact    ] OK
[ 91/500] vec= 9 task= 0  bf=9.1573s  ga=18.3145s [timeout  ] fit=14
[ 92/500] vec= 9 task= 1  bf=9.1905s  ga=8.9005s [exact    ] OK
[ 93/500] vec= 9 task= 2  bf=9.1985s  ga=14.6376s [exact    ] OK
[ 94/500] vec= 9 task= 3  bf=9.1286s  ga=0.0056s [exact    ] OK
[ 95/500] vec= 9 task= 4  bf=9.1489s  ga=9.6536s [exact    ] OK
[ 96/500] vec= 9 task= 5  bf=9.1963s  ga=4.2476s [exact    ] OK
[ 97/500] vec= 9 task= 6  bf=9.2900s  ga=14.6716s [exact    ] OK
[ 98/500] vec= 9 task= 7  bf=9.1657s  ga=1.1952s [exact    ] OK
[ 99/500] vec= 9 task= 8  bf=9.2090s  ga=0.3377s [exact    ] OK
[100/500] vec= 9 task= 9  bf=9.1942s  ga=18.3904s [timeout  ] fit=8
[101/500] vec=10 task= 0  bf=9.1941s  ga=0.8637s [exact    ] OK
[102/500] vec=10 task= 1  bf=9.1275s  ga=18.2567s [timeout  ] fit=18
[103/500] vec=10 task= 2  bf=9.1506s  ga=18.3035s [timeout  ] fit=13
[104/500] vec=10 task= 3  bf=9.1953s  ga=0.0300s [exact    ] OK
[105/500] vec=10 task= 4  bf=9.1897s  ga=6.7793s [exact    ] OK
[106/500] vec=10 task= 5  bf=9.1774s  ga=2.2059s [exact    ] OK
[107/500] vec=10 task= 6  bf=9.1297s  ga=18.2595s [timeout  ] fit=42
[108/500] vec=10 task= 7  bf=9.1439s  ga=9.9868s [exact    ] OK
[109/500] vec=10 task= 8  bf=9.1298s  ga=0.0899s [exact    ] OK
[110/500] vec=10 task= 9  bf=9.1315s  ga=5.4213s [exact    ] OK
[111/500] vec=11 task= 0  bf=9.1346s  ga=17.1216s [exact    ] OK
[112/500] vec=11 task= 1  bf=9.1260s  ga=0.5991s [exact    ] OK
[113/500] vec=11 task= 2  bf=9.1305s  ga=18.2622s [timeout  ] fit=29
[114/500] vec=11 task= 3  bf=9.1347s  ga=18.2714s [timeout  ] fit=22
[115/500] vec=11 task= 4  bf=9.1394s  ga=18.2797s [timeout  ] fit=5
[116/500] vec=11 task= 5  bf=9.2457s  ga=18.4921s [timeout  ] fit=22
[117/500] vec=11 task= 6  bf=9.1533s  ga=8.1218s [exact    ] OK
[118/500] vec=11 task= 7  bf=9.1429s  ga=0.3513s [exact    ] OK
[119/500] vec=11 task= 8  bf=9.1465s  ga=2.8614s [exact    ] OK
[120/500] vec=11 task= 9  bf=9.1759s  ga=0.4611s [exact    ] OK
[121/500] vec=12 task= 0  bf=9.2385s  ga=18.4795s [timeout  ] fit=1
[122/500] vec=12 task= 1  bf=9.1333s  ga=0.0296s [exact    ] OK
[123/500] vec=12 task= 2  bf=9.1561s  ga=18.3142s [timeout  ] fit=8
[124/500] vec=12 task= 3  bf=9.1270s  ga=0.0029s [exact    ] OK
[125/500] vec=12 task= 4  bf=9.1465s  ga=18.2951s [timeout  ] fit=20
[126/500] vec=12 task= 5  bf=9.1308s  ga=0.0028s [exact    ] OK
[127/500] vec=12 task= 6  bf=9.1175s  ga=18.2373s [timeout  ] fit=14
[128/500] vec=12 task= 7  bf=9.1610s  ga=0.0211s [exact    ] OK
[129/500] vec=12 task= 8  bf=9.1367s  ga=0.4722s [exact    ] OK
[130/500] vec=12 task= 9  bf=9.1808s  ga=9.7015s [exact    ] OK
[131/500] vec=13 task= 0  bf=9.1953s  ga=0.0963s [exact    ] OK
[132/500] vec=13 task= 1  bf=9.2291s  ga=18.4600s [timeout  ] fit=11
[133/500] vec=13 task= 2  bf=9.1659s  ga=18.3338s [timeout  ] fit=19
[134/500] vec=13 task= 3  bf=9.1281s  ga=0.0154s [exact    ] OK
[135/500] vec=13 task= 4  bf=9.1209s  ga=18.2441s [timeout  ] fit=21
[136/500] vec=13 task= 5  bf=9.2093s  ga=18.4203s [timeout  ] fit=12
[137/500] vec=13 task= 6  bf=9.1216s  ga=3.2639s [exact    ] OK
[138/500] vec=13 task= 7  bf=9.2203s  ga=0.8395s [exact    ] OK
[139/500] vec=13 task= 8  bf=9.1809s  ga=8.7109s [exact    ] OK
[140/500] vec=13 task= 9  bf=9.1833s  ga=2.1020s [exact    ] OK
[141/500] vec=14 task= 0  bf=9.2189s  ga=11.4533s [exact    ] OK
[142/500] vec=14 task= 1  bf=9.1887s  ga=18.3780s [timeout  ] fit=25
[143/500] vec=14 task= 2  bf=9.1935s  ga=0.1495s [exact    ] OK
[144/500] vec=14 task= 3  bf=9.2345s  ga=18.4693s [timeout  ] fit=51
[145/500] vec=14 task= 4  bf=9.2542s  ga=0.1303s [exact    ] OK
[146/500] vec=14 task= 5  bf=9.1976s  ga=2.7580s [exact    ] OK
[147/500] vec=14 task= 6  bf=9.2407s  ga=18.4816s [timeout  ] fit=9
[148/500] vec=14 task= 7  bf=9.1667s  ga=18.3356s [timeout  ] fit=37
[149/500] vec=14 task= 8  bf=9.2973s  ga=10.5444s [exact    ] OK
[150/500] vec=14 task= 9  bf=9.2608s  ga=0.3682s [exact    ] OK
[151/500] vec=15 task= 0  bf=9.2916s  ga=8.0248s [exact    ] OK
[152/500] vec=15 task= 1  bf=9.1432s  ga=0.2470s [exact    ] OK
[153/500] vec=15 task= 2  bf=9.1575s  ga=9.3066s [exact    ] OK
[154/500] vec=15 task= 3  bf=9.1571s  ga=0.0271s [exact    ] OK
[155/500] vec=15 task= 4  bf=9.1605s  ga=18.3236s [timeout  ] fit=11
[156/500] vec=15 task= 5  bf=9.1451s  ga=18.2911s [timeout  ] fit=27
[157/500] vec=15 task= 6  bf=9.1392s  ga=6.9181s [exact    ] OK
[158/500] vec=15 task= 7  bf=9.2920s  ga=0.0000s [exact    ] OK
[159/500] vec=15 task= 8  bf=9.2087s  ga=0.3246s [exact    ] OK
[160/500] vec=15 task= 9  bf=9.4624s  ga=18.9272s [timeout  ] fit=1
[161/500] vec=16 task= 0  bf=9.4497s  ga=0.0059s [exact    ] OK
[162/500] vec=16 task= 1  bf=9.6069s  ga=2.3514s [exact    ] OK
[163/500] vec=16 task= 2  bf=9.4299s  ga=6.2961s [exact    ] OK
[164/500] vec=16 task= 3  bf=9.5866s  ga=3.0195s [exact    ] OK
[165/500] vec=16 task= 4  bf=9.3703s  ga=1.2349s [exact    ] OK
[166/500] vec=16 task= 5  bf=9.4762s  ga=4.7491s [exact    ] OK
[167/500] vec=16 task= 6  bf=9.3840s  ga=0.0308s [exact    ] OK
[168/500] vec=16 task= 7  bf=9.4337s  ga=0.0786s [exact    ] OK
[169/500] vec=16 task= 8  bf=9.2791s  ga=18.5586s [timeout  ] fit=45
[170/500] vec=16 task= 9  bf=9.2984s  ga=4.0657s [exact    ] OK
[171/500] vec=17 task= 0  bf=9.1779s  ga=0.4038s [exact    ] OK
[172/500] vec=17 task= 1  bf=9.1608s  ga=18.3240s [timeout  ] fit=5
[173/500] vec=17 task= 2  bf=9.3123s  ga=18.6245s [timeout  ] fit=36
[174/500] vec=17 task= 3  bf=9.1782s  ga=0.0113s [exact    ] OK
[175/500] vec=17 task= 4  bf=9.1515s  ga=6.2446s [exact    ] OK
[176/500] vec=17 task= 5  bf=9.1798s  ga=0.0479s [exact    ] OK
[177/500] vec=17 task= 6  bf=9.1649s  ga=2.0832s [exact    ] OK
[178/500] vec=17 task= 7  bf=9.1679s  ga=18.3360s [timeout  ] fit=32
[179/500] vec=17 task= 8  bf=9.3519s  ga=18.7045s [timeout  ] fit=10
[180/500] vec=17 task= 9  bf=9.2139s  ga=9.2924s [exact    ] OK
[181/500] vec=18 task= 0  bf=9.1517s  ga=0.0174s [exact    ] OK
[182/500] vec=18 task= 1  bf=9.1565s  ga=15.5938s [exact    ] OK
[183/500] vec=18 task= 2  bf=9.1450s  ga=15.2537s [exact    ] OK
[184/500] vec=18 task= 3  bf=9.1398s  ga=18.2798s [timeout  ] fit=10
[185/500] vec=18 task= 4  bf=9.1842s  ga=0.0952s [exact    ] OK
[186/500] vec=18 task= 5  bf=9.1930s  ga=16.6883s [exact    ] OK
[187/500] vec=18 task= 6  bf=9.1809s  ga=16.4251s [exact    ] OK
[188/500] vec=18 task= 7  bf=9.1520s  ga=4.5774s [exact    ] OK
[189/500] vec=18 task= 8  bf=9.1409s  ga=0.0183s [exact    ] OK
[190/500] vec=18 task= 9  bf=9.1791s  ga=2.6418s [exact    ] OK
[191/500] vec=19 task= 0  bf=9.1392s  ga=0.5375s [exact    ] OK
[192/500] vec=19 task= 1  bf=9.1473s  ga=1.2297s [exact    ] OK
[193/500] vec=19 task= 2  bf=9.1372s  ga=0.0822s [exact    ] OK
[194/500] vec=19 task= 3  bf=9.1606s  ga=18.3217s [timeout  ] fit=26
[195/500] vec=19 task= 4  bf=9.1629s  ga=6.1890s [exact    ] OK
[196/500] vec=19 task= 5  bf=9.1992s  ga=18.3987s [timeout  ] fit=18
[197/500] vec=19 task= 6  bf=9.3115s  ga=16.6289s [exact    ] OK
[198/500] vec=19 task= 7  bf=9.3067s  ga=0.1231s [exact    ] OK
[199/500] vec=19 task= 8  bf=9.2157s  ga=13.2608s [exact    ] OK
[200/500] vec=19 task= 9  bf=9.3325s  ga=18.6660s [timeout  ] fit=16
[201/500] vec=20 task= 0  bf=9.1496s  ga=13.8062s [exact    ] OK
[202/500] vec=20 task= 1  bf=9.2108s  ga=0.0505s [exact    ] OK
[203/500] vec=20 task= 2  bf=9.2695s  ga=18.5400s [timeout  ] fit=18
[204/500] vec=20 task= 3  bf=9.4514s  ga=0.0843s [exact    ] OK
[205/500] vec=20 task= 4  bf=9.2701s  ga=18.5414s [timeout  ] fit=21
[206/500] vec=20 task= 5  bf=9.3798s  ga=4.3007s [exact    ] OK
[207/500] vec=20 task= 6  bf=9.3205s  ga=18.6435s [timeout  ] fit=4
[208/500] vec=20 task= 7  bf=9.1687s  ga=18.3375s [timeout  ] fit=30
[209/500] vec=20 task= 8  bf=9.4770s  ga=12.7347s [exact    ] OK
[210/500] vec=20 task= 9  bf=9.2266s  ga=0.0132s [exact    ] OK
[211/500] vec=21 task= 0  bf=9.1871s  ga=13.7696s [exact    ] OK
[212/500] vec=21 task= 1  bf=9.1445s  ga=0.0386s [exact    ] OK
[213/500] vec=21 task= 2  bf=9.1691s  ga=7.1489s [exact    ] OK
[214/500] vec=21 task= 3  bf=9.2319s  ga=2.4116s [exact    ] OK
[215/500] vec=21 task= 4  bf=9.1400s  ga=18.2809s [timeout  ] fit=7
[216/500] vec=21 task= 5  bf=9.2695s  ga=1.7667s [exact    ] OK
[217/500] vec=21 task= 6  bf=9.3672s  ga=5.8032s [exact    ] OK
[218/500] vec=21 task= 7  bf=9.2322s  ga=18.4670s [timeout  ] fit=2
[219/500] vec=21 task= 8  bf=9.1531s  ga=3.3351s [exact    ] OK
[220/500] vec=21 task= 9  bf=9.3747s  ga=1.0733s [exact    ] OK
[221/500] vec=22 task= 0  bf=9.3981s  ga=11.7197s [exact    ] OK
[222/500] vec=22 task= 1  bf=9.1924s  ga=18.3850s [timeout  ] fit=12
[223/500] vec=22 task= 2  bf=9.4181s  ga=18.8378s [timeout  ] fit=6
[224/500] vec=22 task= 3  bf=9.3543s  ga=0.0276s [exact    ] OK
[225/500] vec=22 task= 4  bf=9.2463s  ga=0.3958s [exact    ] OK
[226/500] vec=22 task= 5  bf=9.2685s  ga=18.5390s [timeout  ] fit=8
[227/500] vec=22 task= 6  bf=9.4315s  ga=0.4962s [exact    ] OK
[228/500] vec=22 task= 7  bf=9.4717s  ga=0.0084s [exact    ] OK
[229/500] vec=22 task= 8  bf=9.3691s  ga=0.0874s [exact    ] OK
[230/500] vec=22 task= 9  bf=9.2847s  ga=0.5134s [exact    ] OK
[231/500] vec=23 task= 0  bf=9.1699s  ga=18.3404s [timeout  ] fit=79
[232/500] vec=23 task= 1  bf=9.2519s  ga=0.0129s [exact    ] OK
[233/500] vec=23 task= 2  bf=9.1471s  ga=17.8723s [exact    ] OK
[234/500] vec=23 task= 3  bf=9.3240s  ga=3.4062s [exact    ] OK
[235/500] vec=23 task= 4  bf=9.2153s  ga=0.2375s [exact    ] OK
[236/500] vec=23 task= 5  bf=9.2161s  ga=18.4330s [timeout  ] fit=12
[237/500] vec=23 task= 6  bf=9.1834s  ga=9.3775s [exact    ] OK
[238/500] vec=23 task= 7  bf=9.1453s  ga=18.2919s [timeout  ] fit=4
[239/500] vec=23 task= 8  bf=9.3932s  ga=0.1958s [exact    ] OK
[240/500] vec=23 task= 9  bf=9.4269s  ga=18.8544s [timeout  ] fit=8
[241/500] vec=24 task= 0  bf=9.2554s  ga=18.5125s [timeout  ] fit=5
[242/500] vec=24 task= 1  bf=9.3141s  ga=0.1676s [exact    ] OK
[243/500] vec=24 task= 2  bf=9.3079s  ga=18.6173s [timeout  ] fit=13
[244/500] vec=24 task= 3  bf=9.3313s  ga=18.6653s [timeout  ] fit=8
[245/500] vec=24 task= 4  bf=9.4524s  ga=0.0834s [exact    ] OK
[246/500] vec=24 task= 5  bf=9.3362s  ga=0.1196s [exact    ] OK
[247/500] vec=24 task= 6  bf=9.3875s  ga=10.4068s [exact    ] OK
[248/500] vec=24 task= 7  bf=9.1921s  ga=18.3844s [timeout  ] fit=16
[249/500] vec=24 task= 8  bf=9.2112s  ga=18.4227s [timeout  ] fit=52
[250/500] vec=24 task= 9  bf=9.1243s  ga=0.5345s [exact    ] OK
[251/500] vec=25 task= 0  bf=9.1335s  ga=0.0029s [exact    ] OK
[252/500] vec=25 task= 1  bf=9.1321s  ga=1.2747s [exact    ] OK
[253/500] vec=25 task= 2  bf=9.1183s  ga=18.2382s [timeout  ] fit=2
[254/500] vec=25 task= 3  bf=9.1480s  ga=18.2971s [timeout  ] fit=14
[255/500] vec=25 task= 4  bf=9.1600s  ga=18.3214s [timeout  ] fit=6
[256/500] vec=25 task= 5  bf=9.1639s  ga=18.3299s [timeout  ] fit=17
[257/500] vec=25 task= 6  bf=9.1431s  ga=0.3416s [exact    ] OK
[258/500] vec=25 task= 7  bf=9.1548s  ga=0.0484s [exact    ] OK
[259/500] vec=25 task= 8  bf=9.1779s  ga=0.2411s [exact    ] OK
[260/500] vec=25 task= 9  bf=9.1451s  ga=0.0155s [exact    ] OK
[261/500] vec=26 task= 0  bf=9.1645s  ga=0.0411s [exact    ] OK
[262/500] vec=26 task= 1  bf=9.1621s  ga=18.3270s [timeout  ] fit=38
[263/500] vec=26 task= 2  bf=9.1563s  ga=1.1061s [exact    ] OK
[264/500] vec=26 task= 3  bf=9.1396s  ga=0.0297s [exact    ] OK
[265/500] vec=26 task= 4  bf=9.1990s  ga=3.8835s [exact    ] OK
[266/500] vec=26 task= 5  bf=9.1437s  ga=18.2886s [timeout  ] fit=3
[267/500] vec=26 task= 6  bf=9.1410s  ga=0.7510s [exact    ] OK
[268/500] vec=26 task= 7  bf=9.1497s  ga=18.3005s [timeout  ] fit=22
[269/500] vec=26 task= 8  bf=9.1250s  ga=0.3036s [exact    ] OK
[270/500] vec=26 task= 9  bf=9.1750s  ga=0.9160s [exact    ] OK
[271/500] vec=27 task= 0  bf=9.1614s  ga=8.2860s [exact    ] OK
[272/500] vec=27 task= 1  bf=9.1473s  ga=0.0815s [exact    ] OK
[273/500] vec=27 task= 2  bf=9.1166s  ga=18.2347s [timeout  ] fit=22
[274/500] vec=27 task= 3  bf=9.1497s  ga=11.4399s [exact    ] OK
[275/500] vec=27 task= 4  bf=9.0991s  ga=18.2003s [timeout  ] fit=22
[276/500] vec=27 task= 5  bf=9.1582s  ga=0.6489s [exact    ] OK
[277/500] vec=27 task= 6  bf=9.1143s  ga=18.2288s [timeout  ] fit=11
[278/500] vec=27 task= 7  bf=7.4610s  ga=14.9227s [timeout  ] fit=20
[279/500] vec=27 task= 8  bf=7.0345s  ga=14.0694s [timeout  ] fit=7
[280/500] vec=27 task= 9  bf=6.8357s  ga=13.6724s [timeout  ] fit=2
[281/500] vec=28 task= 0  bf=6.9577s  ga=0.0418s [exact    ] OK
[282/500] vec=28 task= 1  bf=6.9618s  ga=13.9240s [timeout  ] fit=4
[283/500] vec=28 task= 2  bf=7.4640s  ga=11.0617s [exact    ] OK
[284/500] vec=28 task= 3  bf=7.2784s  ga=12.9470s [exact    ] OK
[285/500] vec=28 task= 4  bf=7.1825s  ga=0.3392s [exact    ] OK
[286/500] vec=28 task= 5  bf=7.1339s  ga=14.2680s [timeout  ] fit=24
[287/500] vec=28 task= 6  bf=7.0777s  ga=13.3067s [exact    ] OK
[288/500] vec=28 task= 7  bf=7.1109s  ga=0.0043s [exact    ] OK
[289/500] vec=28 task= 8  bf=7.0310s  ga=14.0626s [timeout  ] fit=7
[290/500] vec=28 task= 9  bf=7.2487s  ga=0.0072s [exact    ] OK
[291/500] vec=29 task= 0  bf=7.2601s  ga=14.5215s [timeout  ] fit=20
[292/500] vec=29 task= 1  bf=7.2195s  ga=7.2675s [exact    ] OK
[293/500] vec=29 task= 2  bf=7.1785s  ga=14.3586s [timeout  ] fit=6
[294/500] vec=29 task= 3  bf=7.2367s  ga=0.0107s [exact    ] OK
[295/500] vec=29 task= 4  bf=7.1074s  ga=1.7752s [exact    ] OK
[296/500] vec=29 task= 5  bf=7.3479s  ga=0.8570s [exact    ] OK
[297/500] vec=29 task= 6  bf=7.3001s  ga=2.2671s [exact    ] OK
[298/500] vec=29 task= 7  bf=7.2481s  ga=0.2940s [exact    ] OK
[299/500] vec=29 task= 8  bf=7.3533s  ga=14.7067s [timeout  ] fit=29
[300/500] vec=29 task= 9  bf=7.0920s  ga=0.2059s [exact    ] OK
[301/500] vec=30 task= 0  bf=7.2465s  ga=1.7405s [exact    ] OK
[302/500] vec=30 task= 1  bf=7.0880s  ga=0.1728s [exact    ] OK
[303/500] vec=30 task= 2  bf=7.1514s  ga=0.0198s [exact    ] OK
[304/500] vec=30 task= 3  bf=7.0889s  ga=0.0099s [exact    ] OK
[305/500] vec=30 task= 4  bf=7.0592s  ga=8.4059s [exact    ] OK
[306/500] vec=30 task= 5  bf=7.0773s  ga=0.0289s [exact    ] OK
[307/500] vec=30 task= 6  bf=7.0834s  ga=14.1677s [timeout  ] fit=19
[308/500] vec=30 task= 7  bf=7.0577s  ga=14.1165s [timeout  ] fit=6
[309/500] vec=30 task= 8  bf=7.0534s  ga=14.1075s [timeout  ] fit=4
[310/500] vec=30 task= 9  bf=7.0920s  ga=14.1844s [timeout  ] fit=2
[311/500] vec=31 task= 0  bf=7.2254s  ga=14.4521s [timeout  ] fit=65
[312/500] vec=31 task= 1  bf=7.0787s  ga=0.9523s [exact    ] OK
[313/500] vec=31 task= 2  bf=7.2268s  ga=0.0309s [exact    ] OK
[314/500] vec=31 task= 3  bf=6.9940s  ga=13.9889s [timeout  ] fit=1
[315/500] vec=31 task= 4  bf=7.0915s  ga=14.1833s [timeout  ] fit=25
[316/500] vec=31 task= 5  bf=7.4275s  ga=1.9134s [exact    ] OK
[317/500] vec=31 task= 6  bf=7.3346s  ga=0.1817s [exact    ] OK
[318/500] vec=31 task= 7  bf=8.3283s  ga=0.2169s [exact    ] OK
[319/500] vec=31 task= 8  bf=8.5334s  ga=0.4942s [exact    ] OK
[320/500] vec=31 task= 9  bf=8.1192s  ga=0.0188s [exact    ] OK
[321/500] vec=32 task= 0  bf=7.7633s  ga=12.0795s [exact    ] OK
[322/500] vec=32 task= 1  bf=7.7478s  ga=15.4985s [timeout  ] fit=12
[323/500] vec=32 task= 2  bf=7.7763s  ga=0.0386s [exact    ] OK
[324/500] vec=32 task= 3  bf=7.7180s  ga=15.4374s [timeout  ] fit=21
[325/500] vec=32 task= 4  bf=7.7332s  ga=15.4670s [timeout  ] fit=40
[326/500] vec=32 task= 5  bf=7.7123s  ga=2.5695s [exact    ] OK
[327/500] vec=32 task= 6  bf=7.7423s  ga=2.6909s [exact    ] OK
[328/500] vec=32 task= 7  bf=7.7478s  ga=0.2084s [exact    ] OK
[329/500] vec=32 task= 8  bf=7.7137s  ga=0.5207s [exact    ] OK
[330/500] vec=32 task= 9  bf=7.6824s  ga=15.3669s [timeout  ] fit=31
[331/500] vec=33 task= 0  bf=7.7036s  ga=1.4912s [exact    ] OK
[332/500] vec=33 task= 1  bf=7.9407s  ga=15.8816s [timeout  ] fit=18
[333/500] vec=33 task= 2  bf=7.8464s  ga=15.6928s [timeout  ] fit=48
[334/500] vec=33 task= 3  bf=7.6831s  ga=15.3673s [timeout  ] fit=4
[335/500] vec=33 task= 4  bf=7.9032s  ga=1.1804s [exact    ] OK
[336/500] vec=33 task= 5  bf=7.7224s  ga=0.1545s [exact    ] OK
[337/500] vec=33 task= 6  bf=7.7528s  ga=0.0707s [exact    ] OK
[338/500] vec=33 task= 7  bf=7.7034s  ga=15.4089s [timeout  ] fit=12
[339/500] vec=33 task= 8  bf=8.0379s  ga=4.0709s [exact    ] OK
[340/500] vec=33 task= 9  bf=7.6706s  ga=4.9368s [exact    ] OK
[341/500] vec=34 task= 0  bf=7.6214s  ga=0.9125s [exact    ] OK
[342/500] vec=34 task= 1  bf=7.7204s  ga=15.4421s [timeout  ] fit=19
[343/500] vec=34 task= 2  bf=7.8845s  ga=10.1041s [exact    ] OK
[344/500] vec=34 task= 3  bf=7.6028s  ga=5.6028s [exact    ] OK
[345/500] vec=34 task= 4  bf=7.7794s  ga=4.2619s [exact    ] OK
[346/500] vec=34 task= 5  bf=7.6015s  ga=15.2036s [timeout  ] fit=52
[347/500] vec=34 task= 6  bf=7.7276s  ga=0.0424s [exact    ] OK
[348/500] vec=34 task= 7  bf=7.5813s  ga=1.7089s [exact    ] OK
[349/500] vec=34 task= 8  bf=7.6571s  ga=15.3165s [timeout  ] fit=3
[350/500] vec=34 task= 9  bf=7.6016s  ga=3.0582s [exact    ] OK
[351/500] vec=35 task= 0  bf=7.8287s  ga=0.2270s [exact    ] OK
[352/500] vec=35 task= 1  bf=8.1620s  ga=16.3256s [timeout  ] fit=5
[353/500] vec=35 task= 2  bf=7.6937s  ga=0.2378s [exact    ] OK
[354/500] vec=35 task= 3  bf=7.5678s  ga=6.1779s [exact    ] OK
[355/500] vec=35 task= 4  bf=7.5491s  ga=0.0210s [exact    ] OK
[356/500] vec=35 task= 5  bf=8.0658s  ga=1.4775s [exact    ] OK
[357/500] vec=35 task= 6  bf=7.6079s  ga=4.5214s [exact    ] OK
[358/500] vec=35 task= 7  bf=7.5458s  ga=0.0839s [exact    ] OK
[359/500] vec=35 task= 8  bf=7.6115s  ga=15.2231s [timeout  ] fit=14
[360/500] vec=35 task= 9  bf=7.6426s  ga=0.6139s [exact    ] OK
[361/500] vec=36 task= 0  bf=7.7211s  ga=10.9680s [exact    ] OK
[362/500] vec=36 task= 1  bf=7.6529s  ga=0.0261s [exact    ] OK
[363/500] vec=36 task= 2  bf=7.5876s  ga=4.9078s [exact    ] OK
[364/500] vec=36 task= 3  bf=7.6881s  ga=2.4447s [exact    ] OK
[365/500] vec=36 task= 4  bf=7.5927s  ga=15.1859s [timeout  ] fit=38
[366/500] vec=36 task= 5  bf=7.6111s  ga=0.0397s [exact    ] OK
[367/500] vec=36 task= 6  bf=7.6407s  ga=8.4483s [exact    ] OK
[368/500] vec=36 task= 7  bf=7.6182s  ga=3.0090s [exact    ] OK
[369/500] vec=36 task= 8  bf=7.7183s  ga=15.4368s [timeout  ] fit=13
[370/500] vec=36 task= 9  bf=7.6366s  ga=0.2439s [exact    ] OK
[371/500] vec=37 task= 0  bf=7.6077s  ga=15.2156s [timeout  ] fit=4
[372/500] vec=37 task= 1  bf=7.6325s  ga=15.2672s [timeout  ] fit=11
[373/500] vec=37 task= 2  bf=7.9721s  ga=2.1074s [exact    ] OK
[374/500] vec=37 task= 3  bf=7.5503s  ga=15.1018s [timeout  ] fit=32
[375/500] vec=37 task= 4  bf=7.6817s  ga=1.0428s [exact    ] OK
[376/500] vec=37 task= 5  bf=7.5629s  ga=2.6735s [exact    ] OK
[377/500] vec=37 task= 6  bf=7.8342s  ga=5.0459s [exact    ] OK
[378/500] vec=37 task= 7  bf=7.6474s  ga=15.2961s [timeout  ] fit=16
[379/500] vec=37 task= 8  bf=7.5825s  ga=15.1652s [timeout  ] fit=27
[380/500] vec=37 task= 9  bf=7.6215s  ga=15.2456s [timeout  ] fit=15
[381/500] vec=38 task= 0  bf=7.6597s  ga=15.3201s [timeout  ] fit=5
[382/500] vec=38 task= 1  bf=7.6122s  ga=15.2255s [timeout  ] fit=6
[383/500] vec=38 task= 2  bf=7.7694s  ga=0.4215s [exact    ] OK
[384/500] vec=38 task= 3  bf=7.6560s  ga=0.3725s [exact    ] OK
[385/500] vec=38 task= 4  bf=7.6477s  ga=5.2215s [exact    ] OK
[386/500] vec=38 task= 5  bf=7.7468s  ga=15.4949s [timeout  ] fit=27
[387/500] vec=38 task= 6  bf=7.6321s  ga=15.2647s [timeout  ] fit=21
[388/500] vec=38 task= 7  bf=7.7340s  ga=0.0286s [exact    ] OK
[389/500] vec=38 task= 8  bf=7.7429s  ga=6.2422s [exact    ] OK
[390/500] vec=38 task= 9  bf=7.6645s  ga=15.3303s [timeout  ] fit=5
[391/500] vec=39 task= 0  bf=8.0977s  ga=3.5263s [exact    ] OK
[392/500] vec=39 task= 1  bf=7.6255s  ga=0.0932s [exact    ] OK
[393/500] vec=39 task= 2  bf=8.7854s  ga=0.0441s [exact    ] OK
[394/500] vec=39 task= 3  bf=8.6328s  ga=17.2666s [timeout  ] fit=7
[395/500] vec=39 task= 4  bf=7.6524s  ga=9.9085s [exact    ] OK
[396/500] vec=39 task= 5  bf=7.6084s  ga=1.0111s [exact    ] OK
[397/500] vec=39 task= 6  bf=7.6360s  ga=0.0259s [exact    ] OK
[398/500] vec=39 task= 7  bf=7.7571s  ga=15.5143s [timeout  ] fit=36
[399/500] vec=39 task= 8  bf=7.7115s  ga=7.5561s [exact    ] OK
[400/500] vec=39 task= 9  bf=7.5924s  ga=9.6078s [exact    ] OK
[401/500] vec=40 task= 0  bf=7.6246s  ga=15.2506s [timeout  ] fit=11
[402/500] vec=40 task= 1  bf=7.6044s  ga=6.5493s [exact    ] OK
[403/500] vec=40 task= 2  bf=7.7440s  ga=15.4883s [timeout  ] fit=31
[404/500] vec=40 task= 3  bf=7.6334s  ga=0.6335s [exact    ] OK
[405/500] vec=40 task= 4  bf=7.5991s  ga=15.2003s [timeout  ] fit=32
[406/500] vec=40 task= 5  bf=7.5883s  ga=15.1772s [timeout  ] fit=25
[407/500] vec=40 task= 6  bf=7.5773s  ga=0.0024s [exact    ] OK
[408/500] vec=40 task= 7  bf=7.5760s  ga=0.0927s [exact    ] OK
[409/500] vec=40 task= 8  bf=7.5952s  ga=10.4380s [exact    ] OK
[410/500] vec=40 task= 9  bf=7.5748s  ga=0.8905s [exact    ] OK
[411/500] vec=41 task= 0  bf=7.6616s  ga=0.0286s [exact    ] OK
[412/500] vec=41 task= 1  bf=7.6040s  ga=12.7782s [exact    ] OK
[413/500] vec=41 task= 2  bf=7.5923s  ga=15.1847s [timeout  ] fit=14
[414/500] vec=41 task= 3  bf=7.6056s  ga=6.7400s [exact    ] OK
[415/500] vec=41 task= 4  bf=7.6473s  ga=15.2972s [timeout  ] fit=18
[416/500] vec=41 task= 5  bf=7.6473s  ga=0.0024s [exact    ] OK
[417/500] vec=41 task= 6  bf=7.5266s  ga=0.0158s [exact    ] OK
[418/500] vec=41 task= 7  bf=7.6046s  ga=0.9036s [exact    ] OK
[419/500] vec=41 task= 8  bf=7.5310s  ga=3.4771s [exact    ] OK
[420/500] vec=41 task= 9  bf=7.7539s  ga=6.4724s [exact    ] OK
[421/500] vec=42 task= 0  bf=7.5287s  ga=2.4849s [exact    ] OK
[422/500] vec=42 task= 1  bf=7.5876s  ga=5.4143s [exact    ] OK
[423/500] vec=42 task= 2  bf=7.5562s  ga=15.1136s [timeout  ] fit=32
[424/500] vec=42 task= 3  bf=7.7522s  ga=0.0048s [exact    ] OK
[425/500] vec=42 task= 4  bf=7.5868s  ga=0.4477s [exact    ] OK
[426/500] vec=42 task= 5  bf=7.6115s  ga=7.3855s [exact    ] OK
[427/500] vec=42 task= 6  bf=7.6308s  ga=15.2637s [timeout  ] fit=11
[428/500] vec=42 task= 7  bf=7.6869s  ga=5.6866s [exact    ] OK
[429/500] vec=42 task= 8  bf=7.5997s  ga=15.1994s [timeout  ] fit=7
[430/500] vec=42 task= 9  bf=7.6139s  ga=15.2281s [timeout  ] fit=33
[431/500] vec=43 task= 0  bf=7.6481s  ga=15.2971s [timeout  ] fit=15
[432/500] vec=43 task= 1  bf=7.6282s  ga=15.2584s [timeout  ] fit=37
[433/500] vec=43 task= 2  bf=7.5827s  ga=0.9366s [exact    ] OK
[434/500] vec=43 task= 3  bf=7.6018s  ga=6.1457s [exact    ] OK
[435/500] vec=43 task= 4  bf=7.8643s  ga=7.6548s [exact    ] OK
[436/500] vec=43 task= 5  bf=7.6009s  ga=15.2030s [timeout  ] fit=28
[437/500] vec=43 task= 6  bf=7.6472s  ga=6.2056s [exact    ] OK
[438/500] vec=43 task= 7  bf=7.6520s  ga=15.3047s [timeout  ] fit=1
[439/500] vec=43 task= 8  bf=7.5866s  ga=0.2167s [exact    ] OK
[440/500] vec=43 task= 9  bf=7.6046s  ga=15.2103s [timeout  ] fit=15
[441/500] vec=44 task= 0  bf=7.7523s  ga=15.5046s [timeout  ] fit=22
[442/500] vec=44 task= 1  bf=7.5663s  ga=8.7656s [exact    ] OK
[443/500] vec=44 task= 2  bf=7.6431s  ga=15.2865s [timeout  ] fit=30
[444/500] vec=44 task= 3  bf=7.6200s  ga=8.2437s [exact    ] OK
[445/500] vec=44 task= 4  bf=7.5748s  ga=15.1506s [timeout  ] fit=6
[446/500] vec=44 task= 5  bf=7.5453s  ga=12.1766s [exact    ] OK
[447/500] vec=44 task= 6  bf=7.5259s  ga=2.7036s [exact    ] OK
[448/500] vec=44 task= 7  bf=7.6744s  ga=12.1133s [exact    ] OK
[449/500] vec=44 task= 8  bf=7.6009s  ga=7.1987s [exact    ] OK
[450/500] vec=44 task= 9  bf=7.5596s  ga=0.0450s [exact    ] OK
[451/500] vec=45 task= 0  bf=7.5913s  ga=15.1851s [timeout  ] fit=29
[452/500] vec=45 task= 1  bf=7.5989s  ga=15.1983s [timeout  ] fit=37
[453/500] vec=45 task= 2  bf=7.5416s  ga=0.0316s [exact    ] OK
[454/500] vec=45 task= 3  bf=7.5426s  ga=6.2007s [exact    ] OK
[455/500] vec=45 task= 4  bf=7.6318s  ga=15.2647s [timeout  ] fit=8
[456/500] vec=45 task= 5  bf=7.5791s  ga=15.1583s [timeout  ] fit=13
[457/500] vec=45 task= 6  bf=7.5898s  ga=15.1802s [timeout  ] fit=19
[458/500] vec=45 task= 7  bf=7.7113s  ga=6.7570s [exact    ] OK
[459/500] vec=45 task= 8  bf=7.6193s  ga=4.2047s [exact    ] OK
[460/500] vec=45 task= 9  bf=7.5920s  ga=4.5585s [exact    ] OK
[461/500] vec=46 task= 0  bf=7.6459s  ga=1.0520s [exact    ] OK
[462/500] vec=46 task= 1  bf=7.5268s  ga=4.4111s [exact    ] OK
[463/500] vec=46 task= 2  bf=7.5738s  ga=1.0066s [exact    ] OK
[464/500] vec=46 task= 3  bf=7.6568s  ga=0.0053s [exact    ] OK
[465/500] vec=46 task= 4  bf=7.6339s  ga=15.2688s [timeout  ] fit=46
[466/500] vec=46 task= 5  bf=7.6490s  ga=0.8899s [exact    ] OK
[467/500] vec=46 task= 6  bf=7.5575s  ga=0.0651s [exact    ] OK
[468/500] vec=46 task= 7  bf=7.6101s  ga=1.1603s [exact    ] OK
[469/500] vec=46 task= 8  bf=7.7069s  ga=0.0000s [exact    ] OK
[470/500] vec=46 task= 9  bf=7.6156s  ga=8.7222s [exact    ] OK
[471/500] vec=47 task= 0  bf=7.6227s  ga=1.2489s [exact    ] OK
[472/500] vec=47 task= 1  bf=7.4842s  ga=0.1042s [exact    ] OK
[473/500] vec=47 task= 2  bf=7.5426s  ga=7.4626s [exact    ] OK
[474/500] vec=47 task= 3  bf=7.7612s  ga=15.5248s [timeout  ] fit=12
[475/500] vec=47 task= 4  bf=7.5583s  ga=0.0540s [exact    ] OK
[476/500] vec=47 task= 5  bf=7.6067s  ga=0.0414s [exact    ] OK
[477/500] vec=47 task= 6  bf=7.6156s  ga=9.4070s [exact    ] OK
[478/500] vec=47 task= 7  bf=7.5220s  ga=0.0301s [exact    ] OK
[479/500] vec=47 task= 8  bf=7.6429s  ga=15.2879s [timeout  ] fit=31
[480/500] vec=47 task= 9  bf=7.5441s  ga=0.2658s [exact    ] OK
[481/500] vec=48 task= 0  bf=7.6753s  ga=0.0099s [exact    ] OK
[482/500] vec=48 task= 1  bf=7.5956s  ga=1.7002s [exact    ] OK
[483/500] vec=48 task= 2  bf=7.6200s  ga=15.0830s [exact    ] OK
[484/500] vec=48 task= 3  bf=7.5592s  ga=1.4542s [exact    ] OK
[485/500] vec=48 task= 4  bf=7.5746s  ga=15.1499s [timeout  ] fit=14
[486/500] vec=48 task= 5  bf=7.5757s  ga=0.3059s [exact    ] OK
[487/500] vec=48 task= 6  bf=7.7082s  ga=0.0000s [exact    ] OK
[488/500] vec=48 task= 7  bf=7.8149s  ga=15.6313s [timeout  ] fit=8
[489/500] vec=48 task= 8  bf=7.5453s  ga=15.0906s [stagnation] fit=45
[490/500] vec=48 task= 9  bf=7.6726s  ga=11.4111s [exact    ] OK
[491/500] vec=49 task= 0  bf=7.7703s  ga=15.5412s [timeout  ] fit=9
[492/500] vec=49 task= 1  bf=7.5925s  ga=0.4219s [exact    ] OK
[493/500] vec=49 task= 2  bf=7.6041s  ga=15.2089s [timeout  ] fit=23
[494/500] vec=49 task= 3  bf=7.6121s  ga=0.0142s [exact    ] OK
[495/500] vec=49 task= 4  bf=7.7835s  ga=0.0287s [exact    ] OK
[496/500] vec=49 task= 5  bf=7.5319s  ga=15.0659s [timeout  ] fit=4
[497/500] vec=49 task= 6  bf=7.6198s  ga=0.1892s [exact    ] OK
[498/500] vec=49 task= 7  bf=7.5520s  ga=4.8555s [exact    ] OK
[499/500] vec=49 task= 8  bf=7.7490s  ga=15.4994s [timeout  ] fit=1
[500/500] vec=49 task= 9  bf=7.6876s  ga=9.4672s [exact    ] OK

Общее время: 8342.3 с
Результаты сохранены в knapsack_results.csv и knapsack_results.db

======================================================================
СВОДНАЯ СТАТИСТИКА
======================================================================

Всего задач: 500
Точно решённых ГА: 324 (64.8%)

--- Полный перебор ---
  Время первого решения, с:
    среднее = 0.480813
    дисперсия = 0.555969
    СКО = 0.745634
  Время полного перебора, с:
    среднее = 8.484651
    дисперсия = 0.685477
    СКО = 0.827936
  Кол-во решений:
    среднее = 1.122000
    дисперсия = 0.135387
    СКО = 0.367949

--- ГА (только точные решения) ---
  Время работы, с:
    среднее = 3.432981
    дисперсия = 19.787109
    СКО = 4.448270
  Число поколений:
    среднее = 1011.712963
    дисперсия = 1693839.189800
    СКО = 1301.475774

--- ГА (все задачи) ---
  Время работы, с:
    среднее = 8.196529
    дисперсия = 55.646890
    СКО = 7.459684

Количество хромосом в поколении: 300

--- Причины остановки ГА ---
  exact: 324 (64.8%)
  timeout: 175 (35.0%)
  stagnation: 1 (0.2%)
======================================================================

График сохранён в knapsack_results.png
```

В конце — сводная статистика: среднее, дисперсия и СКО для времён
обоих алгоритмов, числа поколений и причин остановки ГА.

### Графики

`knapsack_results.png` содержит:
1. **Средние времена** полного перебора (первое / все решения) и ГА по весовым векторам.
2. **Доля точных решений** ГА по весовым векторам (в процентах).

