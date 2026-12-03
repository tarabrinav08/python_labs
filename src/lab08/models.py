from datetime import date
STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def validate_student(rec: dict) -> None:
    """Проверяет запись студента."""
    if not isinstance(rec, dict):
        raise ValueError("Запись студента должна быть словарём")

    # Проверяем, что все нужные ключи есть и лишних нет
    if set(rec) != set(STUDENT_FIELDS):
        raise ValueError("Запись должна содержать поля fio, birthdate, group и gpa")

    # Проверяем, что ФИО и группа содержат текст
    for field in ("fio", "group"):
        value = rec[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Поле {field} должно быть непустой строкой")

    birthdate = rec["birthdate"]
    if not isinstance(birthdate, str):
        raise ValueError("Поле birthdate должно быть строкой в формате YYYY-MM-DD")

    # Разбираем дату и проверяем, что она записана именно как YYYY-MM-DD
    try:
        birthday = date.fromisoformat(birthdate)
    except ValueError as error:
        raise ValueError("В поле birthdate указана неверная дата") from error

    # Сверяем исходную строку с форматом YYYY-MM-DD
    if birthday.isoformat() != birthdate:
        raise ValueError("Поле birthdate должно быть в формате YYYY-MM-DD")
    if birthday > date.today():
        raise ValueError("Дата рождения не может быть в будущем")

    gpa = rec["gpa"]
    # Отдельно отклоняем bool, потому что в Python это подтип int
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("Поле gpa должно быть числом")
    if not 0 <= gpa <= 5:
        raise ValueError("Поле gpa должно быть от 0 до 5")


def make_student(fio, birthdate, group, gpa) -> dict:
    """Создаёт и проверяет запись студента."""
    rec = {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    validate_student(rec)
    # Приводим GPA к float после проверки типа и диапазона
    rec["gpa"] = float(rec["gpa"])
    return rec


def student_age(rec: dict, today: date | None = None) -> int:
    """Возвращает возраст студента в полных годах."""
    birthday = date.fromisoformat(rec["birthdate"])
    if today is None:
        today = date.today()

    age = today.year - birthday.year
    # Вычитаем год, если день рождения в этом году ещё впереди
    if (today.month, today.day) < (birthday.month, birthday.day):
        age -= 1
    return age


def format_student(rec: dict) -> str:
    """Возвращает строку с фамилией, инициалами, группой, возрастом и GPA."""
    parts = rec["fio"].split()
    surname = parts[0]
    initials = ""
    # После фамилии берём первую букву каждого слова
    for name in parts[1:]:
        initials += name[0].upper() + "."

    short_name = (surname + " " + initials).strip()
    group = rec["group"]
    age = student_age(rec)
    gpa = rec["gpa"]
    return f"{short_name} ({group}), {age} лет, GPA {gpa:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Проверяет запись и возвращает её копию."""
    validate_student(rec)
    # Возвращаем отдельный словарь для сохранения
    return rec.copy()


def student_from_dict(d: dict) -> dict:
    """Создаёт запись из полей загруженного словаря."""
    if not isinstance(d, dict):
        raise ValueError("Запись студента должна быть словарём")

    # Проверяем обязательные поля перед тем, как взять их из словаря
    for field in STUDENT_FIELDS:
        if field not in d:
            raise ValueError(f"Отсутствует обязательное поле {field}")

    return make_student(d["fio"], d["birthdate"], d["group"], d["gpa"])


def update_student(rec: dict, **fields) -> dict:
    """Возвращает новую запись с изменёнными полями."""
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(field)

    # Меняем поля в копии, чтобы сохранить исходную запись
    updated = rec.copy()
    updated.update(fields)
    validate_student(updated)
    updated["gpa"] = float(updated["gpa"])
    return updated


if __name__ == "__main__":
    student = make_student("Сидоров Пётр Олегович", "2007-09-20", "БИВТ-26-6-1", 5)
    print("Создан студент:", student)
    print("Форматирование:", format_student(student))
    print(student_age(student, date(2026, 9, 19)), student_age(student, date(2026, 9, 20)))

    # Проверяем дату и балл по отдельности, чтобы увидеть обе ошибки
    for birthdate, gpa in [("2003-02-30", 5), ("2007-09-20", 7)]:
        try:
            make_student("Сидоров Пётр Олегович", birthdate, "БИВТ-26-6-1", gpa)
        except ValueError as error:
            print("ValueError:", error)
