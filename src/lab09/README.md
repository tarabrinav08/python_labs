# Лабораторная работа №9

**Список студентов в CSV и команды для работы с ним**

## Цель работы

Научиться хранить записи в CSV и выполнять CRUD-операции. Из ЛР8 я беру словарь студента, проверку полей и формат вывода.

---

## Задание А.  (`group.py`)

Каждая функция получает путь к CSV первым аргументом. Когда запись меняется, я читаю файл в список, правлю список и сохраняю его обратно.

### Чтение и запись файла

- `ensure_storage()` создаёт папки и CSV с заголовком при первом обращении.
- `load_students()` проверяет заголовок и количество значений в строке. `DictReader` читает GPA как текст, поэтому я перевожу его в `float` перед вызовом `student_from_dict()`.
- `save_students()` проверяет все записи перед открытием файла на перезапись. `DictWriter` записывает поля в порядке из `STUDENT_FIELDS`.

```python
import csv
from pathlib import Path

from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student
from src.lab08.models import update_student as update_record

HEADER = STUDENT_FIELDS


def ensure_storage(path: str | Path) -> None:
    """Готовит место для базы. При первом запуске записывает в CSV только названия колонок."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Режим x создаёт новый файл и защищает существующий от перезаписи
    try:
        with path.open("x", encoding="utf-8", newline="") as file:
            csv.DictWriter(file, fieldnames=HEADER).writeheader()
    except FileExistsError:
        pass


def load_students(path: str | Path) -> list[dict]:
    """Загружает студентов из файла. GPA из CSV сначала переводит в число.
    Если заголовок или строка заполнены неправильно, сообщает об ошибке через ValueError.
    """
    ensure_storage(path)
    students = []
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames is None:
            raise ValueError(f"В файле {path} нет заголовка")
        if tuple(reader.fieldnames) != HEADER:
            raise ValueError("Заголовок CSV должен быть fio,birthdate,group,gpa")

        # Первая строка занята заголовком. None появляется при пропуске или избытке колонок
        for number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"Строка {number}: лишние значения")
            if None in row.values():
                raise ValueError(f"Строка {number}: не хватает значений")
            # DictReader возвращает GPA строкой, а модель ЛР8 ждёт число
            try:
                row["gpa"] = float(row["gpa"])
            except ValueError as error:
                raise ValueError(f"Строка {number}: GPA должен быть числом") from error
            try:
                student = student_from_dict(row)
            except ValueError as error:
                raise ValueError(f"Строка {number}: {error}") from error
            students.append(student)
    return students


def save_students(path: str | Path, students) -> None:
    """Сначала проверяет студентов, потом сохраняет весь список вместе с заголовком."""
    # Проверяем весь список до перезаписи файла
    rows = list(students)
    for student in rows:
        validate_student(student)

    ensure_storage(path)
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(rows)


def add_student(path: str | Path, student: dict) -> None:
    """Сохраняет студента последней строкой. Если ФИО уже занято, выдаёт ValueError."""
    validate_student(student)
    students = load_students(path)
    for row in students:
        if row["fio"] == student["fio"]:
            raise ValueError(f"Студент с таким ФИО уже есть: {student['fio']}")
    students.append(student)
    save_students(path, students)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Загружает список и при необходимости сортирует его.

    Если sort_by равен None, записи идут как в CSV.
    При sort_by='fio' порядок задаёт ФИО, при 'gpa' — балл от низкого к высокому.
    Если передать другое значение, будет ValueError.
    """
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("Сортировка возможна по fio или gpa")

    students = load_students(path)
    # key указывает, какое значение сравнивать у каждой записи
    if sort_by == "fio":
        return sorted(students, key=lambda student: student["fio"])
    if sort_by == "gpa":
        return sorted(students, key=lambda student: student["gpa"])
    return students


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Ищет введённый текст внутри ФИО. Заглавные и строчные буквы считаются одинаковыми.
    Пустой запрос подходит любой записи.
    """
    # Приводим и запрос, и ФИО к одному регистру
    query = substr.casefold()
    found = []
    for student in load_students(path):
        if query in student["fio"].casefold():
            found.append(student)
    return found


def remove_student(path: str | Path, fio: str) -> int:
    """Убирает из CSV всех студентов с этим ФИО.
    Результат показывает, на сколько строк стало меньше.
    """
    students = load_students(path)
    # Оставляем все записи с другим ФИО. Разница длин даёт число удалённых
    remaining = []
    for student in students:
        if student["fio"] != fio:
            remaining.append(student)
    removed = len(students) - len(remaining)
    if removed:
        save_students(path, remaining)
    return removed


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Находит первое совпадение по ФИО и меняет только переданные поля.
    Возвращает True после сохранения или False, если совпадений нет.
    Незнакомый ключ вызывает KeyError, недопустимое значение — ValueError.
    """
    for field in fields:
        if field not in HEADER:
            raise KeyError(field)

    students = load_students(path)
    for index, student in enumerate(students):
        if student["fio"] == fio:
            # ЛР8 возвращает проверенную копию. Меняем только первую запись
            # **fields передаёт изменения в функцию модели как именованные аргументы
            students[index] = update_record(student, **fields)
            save_students(path, students)
            return True
    return False


def stats(path: str | Path) -> dict:
    """Собирает число студентов и разбивку по группам.
    Для GPA считает минимум, максимум и среднее, а также выбирает до пяти лидеров.
    """
    students = load_students(path)
    grades = []
    groups = {}
    for student in students:
        grades.append(student["gpa"])
        group = student["group"]
        groups[group] = groups.get(group, 0) + 1

    # Сортируем по убыванию GPA и берём максимум пять записей
    ordered = sorted(students, key=lambda student: student["gpa"], reverse=True)
    top = [{"fio": student["fio"], "gpa": student["gpa"]} for student in ordered[:5]]
    return {
        "count": len(students),
        "min_gpa": min(grades, default=None),
        "max_gpa": max(grades, default=None),
        "avg_gpa": sum(grades) / len(grades) if grades else None,
        "groups": groups,
        "top_5_students": top,
    }
```

### Операции со студентами

| Функция | Что делает |
| --- | --- |
| `add_student(path, student)` | Добавляет проверенную запись в конец |
| `list_students(path, sort_by=None)` | Сохраняет порядок файла или сортирует по `fio` либо `gpa`. Другой вариант вызывает `ValueError` |
| `find_students(path, substr)` | Ищет часть ФИО без учёта регистра |
| `update_student(path, fio, **fields)` | Меняет первое совпадение и возвращает `True`. При отсутствии совпадений возвращает `False`, неизвестное поле вызывает `KeyError` |
| `remove_student(path, fio)` | Удаляет все точные совпадения по ФИО и возвращает их количество |

## Задание Б. (`cli_students.py`)

`build_parser()` задаёт команды и параметры, `run_command()` вызывает нужную функцию из `group.py`, а `main()` обрабатывает ошибки. Список и результаты поиска выводятся через `format_student()` из ЛР8.

По умолчанию используется `data/lab09/students.csv`. Путь можно поменять через `--db` до или после названия команды. Ошибки данных выводятся в `stderr`, программа завершает работу с кодом `1`.

## Запуск


Выполняй команды из корня проекта `python_labs`. Первые шесть команд добавляют Козлову, показывают оба списка, ищут её, меняют GPA и удаляют запись. После сценария в CSV остаются исходные три студента.

### Добавление и список

```bash
python3 -m src.lab09.cli_students add --fio 'Козлова Мария Андреевна' --birthdate 2005-02-28 --group 'БИВТ-26-6-3' --gpa 4.0
```

```bash
python3 -m src.lab09.cli_students list
```

```bash
python3 -m src.lab09.cli_students list --sort gpa
```


![Добавление и оба варианта списка](../../images/lab09/lab09-add-list.png)

### Поиск, изменение и удаление

```bash
python3 -m src.lab09.cli_students find --q 'кОзЛоВа'
```

```bash
python3 -m src.lab09.cli_students update --fio 'Козлова Мария Андреевна' --gpa 4.8
```

```bash
python3 -m src.lab09.cli_students remove --fio 'Козлова Мария Андреевна'
```

![Поиск, обновление и удаление](../../images/lab09/lab09-find-update-remove.png)

### Ошибка GPA

```bash
python3 -m src.lab09.cli_students add --fio 'Козлова Мария Андреевна' --birthdate 2005-02-28 --group 'БИВТ-26-6-3' --gpa 7
```


![Сообщение при GPA 7](../../images/lab09/lab09-bad-gpa.png)

Возраст в списке зависит от даты запуска.

### Статистика

```bash
python3 -m src.lab09.cli_students stats
```
![Статистика](../../images/lab09/students_stats.png)

## Задание со звёздочкой

`stats` выводит количество студентов, минимум, максимум и среднее GPA, число студентов по группам и до пяти записей с самыми высокими баллами. При добавлении проверяется, есть ли уже студент с таким же ФИО.

## Итоговый students.csv

После добавления и удаления Козловой в файле остаются три исходные записи.

```csv
fio,birthdate,group,gpa
Иванов Иван Иванович,2007-05-14,БИВТ-26-6-1,4.3
Петрова Анна Сергеевна,2006-11-02,БИВТ-26-6-2,3.75
Сидоров Пётр Олегович,2007-09-20,БИВТ-26-6-1,5.0
```

[Открыть файл students.csv](../../data/lab09/students.csv)


