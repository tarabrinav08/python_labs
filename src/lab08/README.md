## Лабораторная работа 8

### Задание А

```python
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
```

**Структура записи `Student`**

| Поле | Тип | Что хранится |
| --- | --- | --- |
| `fio` | `str` | ФИО студента, непустая строка |
| `birthdate` | `str` | Существующая дата рождения в формате `YYYY-MM-DD` |
| `group` | `str` | Название группы, непустая строка |
| `gpa` | `float` | Средний балл от 0 до 5. При создании записи целое число переводится в `float` |

**Как работают функции модели**

- `make_student()` собирает словарь и передаёт его в `validate_student()`. Если всё в порядке, переводит GPA в `float`.
- `validate_student()` сравнивает ключи с `STUDENT_FIELDS`, проверяет строки и диапазон балла. Для даты использует `date.fromisoformat()` и проверяет, что дата уже наступила. Значения `True` и `False` отклоняются отдельно.
- `student_age()` считает полные годы на указанную дату. `format_student()` собирает строку с фамилией, инициалами, группой, возрастом и GPA.
- `student_to_dict()` проверяет запись и возвращает копию. `student_from_dict()` берёт четыре обязательных поля и заново создаёт запись с проверкой.
- `update_student()` создаёт копию записи и применяет к ней изменения.

### Задание Б

```python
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
```

**Как работают функции загрузки и записи**

- `students_to_json()` проверяет записи и сохраняет их в файл с отступами и читаемой кириллицей. `students_from_json()` загружает массив и проверяет каждую запись.
- `students_from_csv()` читает таблицу через `DictReader` и преобразует GPA в число.

**Обработка ошибок**

В режиме `strict` загрузка заканчивается на первой неверной записи. Программа сообщает её номер, начиная с 1, и причину.

## Запуск

```bash
python3 -m src.lab08.models
```

### Вывод в консоль

#### models

Скриншот вывода модели — `models.png`.

![Вывод модели](../../images/lab08/models.png)

`18 19` показывает возраст за день до дня рождения и в сам день.

#### serialize

**До преобразования (`students_input.json`)**

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-11-02",
    "group": "БИВТ-26-6-2",
    "gpa": 3.75
  },
  {
    "fio": "Сидоров Пётр Олегович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 5
  }
]
```

```bash
python3 -m src.lab08.serialize
```


![Чтение и запись JSON](../../images/lab08/serialize.png)

**После преобразования (`students_output.json`)**

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-11-02",
    "group": "БИВТ-26-6-2",
    "gpa": 3.75
  },
  {
    "fio": "Сидоров Пётр Олегович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 5.0
  }
]
```

### Файл с неверной датой (`students_bad.json`)
```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2003-02-30",
    "group": "БИВТ-26-6-1",
    "gpa": 4.0
  }
]
```

Ошибки для неверной даты и GPA 7 выводятся при запуске `models.py`.
