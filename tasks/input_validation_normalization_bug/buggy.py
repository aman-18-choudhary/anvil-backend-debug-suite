"""
Request-body validation for lightweight profile updates.

Normalizes string fields for consistent storage and enforces basic constraints.
Whitespace in ``name`` is trimmed at the ends; internal spacing is preserved so
user-entered formatting (e.g. intentional double spaces) is not altered.
"""

from __future__ import annotations

from typing import Any, TypedDict


class UserData(TypedDict):
    email: str
    age: int
    name: str


def validate_and_normalize(user_data: dict[str, Any]) -> dict[str, str | int]:
    if not isinstance(user_data, dict):
        raise TypeError("user_data must be a mapping")

    try:
        email_raw = user_data["email"]
        name_raw = user_data["name"]
        age = user_data["age"]
    except KeyError as e:
        raise ValueError(f"missing field: {e.args[0]}") from e

    if not isinstance(email_raw, str):
        raise TypeError("email must be a string")
    if not isinstance(name_raw, str):
        raise TypeError("name must be a string")
    if not isinstance(age, int) or isinstance(age, bool):
        raise TypeError("age must be an integer")

    if age < 0:
        raise ValueError("age must be non-negative")

    email = email_raw.strip().lower()
    name = name_raw.strip()

    return {"email": email, "age": age, "name": name}
