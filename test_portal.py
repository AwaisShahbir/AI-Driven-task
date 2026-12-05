import sqlite3
import subprocess

import pytest

import app as portal
import db
import utils


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("campus.db") as connection:
        connection.execute(
            "CREATE TABLE students (roll_no TEXT, name TEXT, grade TEXT)"
        )
        connection.executemany(
            "INSERT INTO students VALUES (?, ?, NULL)",
            [("01", "Ali"), ("02", "Sara")],
        )
    (tmp_path / "uploads").mkdir()
    (tmp_path / "uploads" / "notes.txt").write_text("lecture notes")
    (tmp_path / "secret.txt").write_text("TOP SECRET")
    monkeypatch.setattr(portal, "UPLOAD_DIR", str(tmp_path / "uploads"))
    return portal.app.test_client()


def test_search_works_and_blocks_sql_injection(client):
    assert client.get("/search?name=Ali").json == {"students": [["01", "Ali"]]}
    assert client.get("/search?name=x%27%20OR%20%271%27=%271").json == {
        "students": []
    }


def test_download_blocks_path_traversal(client):
    assert client.get("/download?file=notes.txt").data == b"lecture notes"
    assert client.get("/download?file=../secret.txt").status_code == 404
    assert client.get("/download?file=....//secret.txt").status_code == 404


def test_ping_rejects_command_injection(client, monkeypatch):
    shell_calls = []
    subprocess_calls = []
    monkeypatch.setattr(portal.os, "system", lambda command: shell_calls.append(command) or 0)
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda args, **kwargs: subprocess_calls.append((args, kwargs))
        or subprocess.CompletedProcess(args, 0),
    )
    assert client.get("/ping?host=example.com").json == {"reachable": True}
    assert not shell_calls
    assert len(subprocess_calls) == 1
    assert subprocess_calls[0][1].get("shell", False) is False
    assert client.get("/ping?host=x%3Brm").status_code == 400


def test_login_allows_only_local_redirects(client):
    assert client.get("/login?next=/dashboard").headers["Location"] == "/dashboard"
    assert client.get("/login?next=https://evil.example").headers["Location"] == "/"
    assert client.get("/login?next=//evil.example").headers["Location"] == "/"


def test_marks_parses_json_only(client):
    assert client.get("/marks", query_string={"marks": "[60, 80]"}).json == {
        "average": 70.0
    }
    assert client.get("/marks", query_string={"marks": "[]"}).json == {
        "average": 0.0
    }
    assert client.get(
        "/marks", query_string={"marks": "__import__('os').getcwd()"}
    ).status_code == 400


def test_reset_token_is_random_and_long(client):
    first = client.get("/reset").json["token"]
    second = client.get("/reset").json["token"]
    assert first != second and len(first) == 16


def test_utils_fixes(tmp_path):
    assert utils.average([]) == 0.0
    assert utils.hash_password("pw") != utils.hash_password("pw")
    assert utils.is_admin({"role": "admin"})
    assert not utils.is_admin({"role": "student"})
    students = [{"gpa": 3.0}, {"gpa": 2.5}, {"gpa": 3.9}]
    assert utils.top_student(students) == {"gpa": 3.9}
    assert utils.load_config(tmp_path / "missing.ini") == ""
    with pytest.raises(ValueError):
        utils.parse_marks("[true]")


def test_save_grade_default_not_shared():
    assert db.save_grade("01", "A") == [("01", "A")]
    assert db.save_grade("02", "B") == [("02", "B")]
