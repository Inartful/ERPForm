import re

EMAIL_REGEX = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
PHONE_REGEX = re.compile(r"^\+?[0-9\s\-\(\)]{7,20}$")


def validate_form_fields(form):
    required_fields = {
        "company": "Название компании",
        "contact": "Контактное лицо",
        "email": "Email",
        "phone": "Телефон",
        "config": "Конфигурация 1С",
        "description": "Описание задачи",
    }

    errors = []

    for field, label in required_fields.items():
        value = form.get(field, "").strip()
        if not value:
            errors.append(f"Поле «{label}» обязательно для заполнения")

    email = form.get("email", "").strip()
    if email and not EMAIL_REGEX.match(email):
        errors.append("Некорректный формат email")

    phone = form.get("phone", "").strip()
    if phone and not PHONE_REGEX.match(phone):
        errors.append("Некорректный формат телефона")

    return errors
