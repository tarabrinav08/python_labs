import csv
import json

from src.lab08.models import STUDENT_FIELDS, student_from_dict, student_to_dict


def students_to_json(students: list[dict], path) -> None:
    """Сохраняет студентов в JSON-файл."""
    # Проверяем все записи до открытия файла на запись
    data = []
    for student in students:
        data.append(student_to_dict(student))
    with open(path, "w", encoding="utf-8") as file:
        # Сохраняем кириллицу в читаемом виде и добавляем отступы
        json.dump(data, file, ensure_ascii=False, indent=2)


def students_from_json(path) -> list[dict]:
    """Читает JSON и останавливается на первой неверной записи."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    # Корень JSON должен быть массивом, который Python читает как список
    if not isinstance(data, list):
        raise ValueError("В JSON должен быть массив записей студентов")

    students = []
    # Номер в сообщении об ошибке считаем с единицы
    for number, row in enumerate(data, start=1):
        try:
            # Проверяем тип и поля каждой записи перед добавлением
            students.append(student_from_dict(row))
        except ValueError as error:
            # В строгом режиме сообщаем номер записи и причину ошибки
            raise ValueError(f"Запись №{number}: {error}") from error
    return students


def students_from_csv(path) -> list[dict]:
    """Читает записи студентов из CSV-файла."""
    students = []
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("Заголовок CSV должен быть fio,birthdate,group,gpa")

        for number, row in enumerate(reader, start=1):
            if None in row:
                raise ValueError(f"Запись №{number}: лишние значения в CSV")

            # DictReader читает GPA как текст, поэтому преобразуем его в число
            try:
                row["gpa"] = float(row["gpa"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Запись №{number}: поле gpa должно быть числом") from error

            try:
                students.append(student_from_dict(row))
            except ValueError as error:
                raise ValueError(f"Запись №{number}: {error}") from error
    return students


if __name__ == "__main__":
    students = students_from_json("data/lab08/students_input.json")
    path = "data/lab08/students_output.json"
    students_to_json(students, path)
    loaded = students_from_json(path)
    print("Студентов после чтения:", len(loaded))
    print("Запись и чтение:", students == loaded)
