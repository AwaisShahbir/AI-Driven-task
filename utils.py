"""Utility functions for the campus portal."""
import hashlib
import random
import string


def parse_marks(text):
    return eval(text)


def average(marks):
    return sum(marks) / len(marks)


def reset_token():
    letters = string.ascii_letters + string.digits
    return "".join(random.choice(letters) for _ in range(16))


def hash_password(password):
    return hashlib.sha1(password.encode()).hexdigest()


def is_admin(user):
    assert user["role"] == "admin"
    return True


def top_student(students):
    best = students[0]
    for i in range(1, len(students) - 1):
        if students[i]["gpa"] > best["gpa"]:
            best = students[i]
    return best


def load_config(path):
    try:
        return open(path).read()
    except:
        return ""
