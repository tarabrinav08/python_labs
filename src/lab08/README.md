# Лабораторная работа №8

**Модель данных без классов. Запись Student, валидация и сериализация**

## Цель работы

Описать студента словарём, научиться проверять его поля и сохранять список студентов в JSON.

Все команды выполняются из корневой папки `python_labs`.

---

## Задание A. Модель студента (`models.py`)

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
```

У записи `Student` четыре поля. Их имена хранятся в кортеже `STUDENT_FIELDS`.

| Поле | Что хранится |
| --- | --- |
| `fio` | ФИО, непустая строка |
| `birthdate` | Существующая дата рождения в формате `YYYY-MM-DD`. Дата не может быть в будущем |
| `group` | Название группы, непустая строка |
| `gpa` | Средний балл от 0 до 5 включительно |

Функции из `models.py`:

- `make_student(fio, birthdate, group, gpa)` собирает словарь, проверяет его и переводит GPA в `float`.
- `validate_student(rec)` проверяет тип записи, набор ключей и значения. Для ФИО и группы `strip()` помогает обнаружить строки из одних пробелов. `date.fromisoformat()` проверяет, существует ли дата, а сравнение с `isoformat()` проверяет точный формат. GPA может быть целым или дробным числом. `bool` проверяется отдельно, потому что в Python он считается подтипом `int`. При ошибке вызывается `ValueError`.
- `student_age(rec, today=None)` считает полные годы. Если день рождения в указанном году ещё впереди, из разницы лет вычитается единица. По умолчанию берётся сегодняшняя дата.
- `format_student(rec)` выводит фамилию, инициалы, группу, возраст и GPA с двумя знаками после точки.
- `student_to_dict(rec)` проверяет запись и возвращает её копию для сохранения.
- `student_from_dict(d)` берёт четыре нужных поля из загруженного словаря и вызывает `make_student()`. Если обязательного поля нет, сообщает об ошибке.

---

## Задание B. Запись и чтение JSON (`serialize.py`)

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
```

`students_to_json(students, path)` проверяет записи перед записью файла и сохраняет их через `json.dump()`. Параметр `ensure_ascii=False` сохраняет кириллицу в читаемом виде, а `indent=2` добавляет отступы.

`students_from_json(path)` читает файл через `json.load()`. Внутри ожидается JSON-массив. Каждая запись проходит через `student_from_dict()`.

**Политика обработки ошибок** — `strict`. Загрузка останавливается на первой неверной записи и выводит её номер и причину.

## Запуск

### Модель студента

```bash
python3 -B - <<'PY'
from datetime import date
from src.lab08.models import make_student, student_age, format_student

student = make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-1", 4)
print(student_age(student, date(2026, 9, 19)))  # 18
print(student_age(student, date(2026, 9, 20)))  # 19
print(format_student(student))  # Возраст зависит от даты запуска
PY
```

Выводятся `18` и `19` для двух дат и строка с ФИО, группой и GPA.

<!-- Вставь свой скриншот вывода модели. -->

### Проверка записи и чтения

### `data/lab08/students_input.json`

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

Запуск:

```bash
python3 -B - <<'PY'
from src.lab08.serialize import students_from_json, students_to_json

students = students_from_json("data/lab08/students_input.json")
students_to_json(students, "data/lab08/students_output.json")
result = students_from_json("data/lab08/students_output.json")
print("Запись и чтение:", result == students)
print("Студентов после чтения:", len(result))
print("GPA после чтения:", result[2]["gpa"])
PY
```

<!-- Вставь свой скриншот: Запись и повторное чтение JSON. -->

### `data/lab08/students_output.json`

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

### Проверка битых записей

Выбрана политика `strict`. При первой ошибке чтение останавливается. Сообщение содержит номер записи, начиная с 1, и причину.

### `data/lab08/students_bad.json`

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

Запуск с несуществующей датой:

```bash
python3 -B - <<'PY'
from src.lab08.serialize import students_from_json

try:
    students_from_json("data/lab08/students_bad.json")
except ValueError as error:
    print(error)
PY
```

<!-- Вставь свой скриншот: Ошибка при чтении даты 2003-02-30. -->

Запуск с GPA 7. Для проверки записываем пример во временный файл.

```bash
python3 -B - <<'PY'
import json
from tempfile import NamedTemporaryFile
from src.lab08.serialize import students_from_json

students = students_from_json("data/lab08/students_input.json")
students[0]["gpa"] = 7
with NamedTemporaryFile(mode="w", encoding="utf-8") as file:
    json.dump(students, file)
    file.flush()
    try:
        students_from_json(file.name)
    except ValueError as error:
        print(error)
PY
```

<!-- Вставь свой скриншот: Ошибка при чтении GPA 7. -->

---

## Дополнительное задание

- `update_student(rec, **fields)` копирует запись, меняет указанные поля и проверяет результат. Исходный словарь сохраняется. Неизвестное поле вызывает `KeyError`, а неверное значение вызывает `ValueError`.
- `students_from_csv(path)` читает CSV через `csv.DictReader`. Заголовок файла должен быть `fio,birthdate,group,gpa`. В CSV средний балл приходит как строка, поэтому преобразование через `float()` выполняется прямо в `students_from_csv()` перед передачей записи в `student_from_dict()`.

---

## Выводы

**Модель студента.** Словарь хранит четыре поля. Проверка ключей и значений помогает сразу увидеть, какое поле заполнено неправильно. Возраст считается в полных годах с учётом дня рождения.

**JSON.** Список студентов после записи и чтения совпал с исходным, а GPA сохранился как `4.0`. Для даты `2003-02-30` и GPA `7` программа вывела номер записи и причину ошибки.
