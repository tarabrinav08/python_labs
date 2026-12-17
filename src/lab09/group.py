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
    """
        Загружает студентов из файла. GPA из CSV сначала переводит в число.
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
    """
    Загружает список и при необходимости сортирует его.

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
    """
    Ищет введённый текст внутри ФИО. Заглавные и строчные буквы считаются одинаковыми.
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
    """
    Убирает из CSV всех студентов с этим ФИО.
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
    """
    Находит первое совпадение по ФИО и меняет только переданные поля.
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
    """
    Собирает число студентов и разбивку по группам.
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
