import argparse
import csv
import json
import sys

from src.lab08.models import format_student, make_student
from src.lab09.group import (
    add_student,
    find_students,
    list_students,
    remove_student,
    stats,
    update_student,
)

DEFAULT_DB = "data/lab09/students.csv"


def build_parser() -> argparse.ArgumentParser:
    """Задаёт команды терминала и их параметры.
    Путь к базе можно указать через --db с любой стороны от названия команды.
    Без этого параметра открывается data/lab09/students.csv.
    """
    parser = argparse.ArgumentParser(description="Список студентов в CSV")
    parser.add_argument("--db", default=DEFAULT_DB, help="Путь к CSV-файлу")
    # argparse сохраняет имя выбранной подкоманды в args.command
    commands = parser.add_subparsers(dest="command", required=True)

    # Общий параметр можно указать и после подкоманды
    db_options = argparse.ArgumentParser(add_help=False)
    db_options.add_argument("--db", default=argparse.SUPPRESS, help="Путь к CSV-файлу")

    add = commands.add_parser("add", parents=[db_options], help="Добавить студента")
    add.add_argument("--fio", required=True, help="ФИО студента")
    add.add_argument("--birthdate", required=True, help="Дата рождения в формате YYYY-MM-DD")
    add.add_argument("--group", required=True, help="Учебная группа")
    add.add_argument("--gpa", required=True, help="Средний балл от 0 до 5")

    listing = commands.add_parser("list", parents=[db_options], help="Показать список")
    listing.add_argument("--sort", choices=("fio", "gpa"))

    find = commands.add_parser("find", parents=[db_options], help="Найти по части ФИО")
    find.add_argument("--q", required=True, help="Часть ФИО для поиска")

    remove = commands.add_parser("remove", parents=[db_options], help="Удалить по ФИО")
    remove.add_argument("--fio", required=True)

    update = commands.add_parser("update", parents=[db_options], help="Изменить данные")
    update.add_argument("--fio", required=True)
    update.add_argument("--gpa")
    update.add_argument("--group")
    update.add_argument("--birthdate")

    commands.add_parser("stats", parents=[db_options], help="Показать статистику")
    return parser


def parse_gpa(value: str) -> float:
    """Читает балл из аргумента команды как дробное число.
    Если преобразование не удалось, выдаёт ValueError.
    """
    # Преобразуем GPA здесь, чтобы ошибка значения получила код 1
    try:
        return float(value)
    except ValueError as error:
        raise ValueError("GPA должен быть числом") from error


def run_command(args: argparse.Namespace) -> None:
    """Выбирает действие по args.command.
    add вносит запись, list показывает список, find выводит совпадения.
    update принимает новые значения полей, remove сообщает число удалений.
    stats печатает сводку в формате JSON.
    """
    if args.command == "add":
        student = make_student(args.fio, args.birthdate, args.group, parse_gpa(args.gpa))
        add_student(args.db, student)
        print("Студент добавлен:", student["fio"])
    elif args.command == "list":
        students = list_students(args.db, args.sort)
        if not students:
            print("Список студентов пуст.")
        for student in students:
            print(format_student(student))
    elif args.command == "find":
        students = find_students(args.db, args.q)
        if not students:
            print("Совпадений нет.")
        for student in students:
            print(format_student(student))
    elif args.command == "remove":
        print("Удалено записей:", remove_student(args.db, args.fio))
    elif args.command == "update":
        # Берём только те поля, которые передали в команде
        fields = {}
        for field in ("gpa", "group", "birthdate"):
            value = getattr(args, field)
            if value is not None:
                fields[field] = value
        if not fields:
            raise ValueError("Укажи новое значение через --gpa, --group или --birthdate")
        if "gpa" in fields:
            fields["gpa"] = parse_gpa(fields["gpa"])
        if update_student(args.db, args.fio, **fields):
            print("Запись обновлена:", args.fio)
        else:
            raise ValueError(f"Студент не найден: {args.fio}")
    elif args.command == "stats":
        print(json.dumps(stats(args.db), ensure_ascii=False, indent=2))


def main() -> int:
    """Принимает команду из терминала и передаёт её на выполнение.
    Успех обозначает кодом 0. Для ошибок данных и файла печатает причину в stderr и возвращает 1.
    """
    args = build_parser().parse_args()

    try:
        run_command(args)
    # Печатаем ошибки отдельно от обычного вывода в stderr
    except (ValueError, KeyError, OSError, csv.Error) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


# Этот блок запускается при python3 -m, а импорт даёт доступ к функциям
if __name__ == "__main__":
    sys.exit(main())
