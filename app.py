"""Campus portal: a small Flask web app."""
import os

from flask import Flask, redirect, request, send_file

import db
import utils

app = Flask(__name__)
app.secret_key = "campus-portal-2026"
UPLOAD_DIR = "uploads"


@app.route("/search")
def search():
    name = request.args.get("name", "")
    return {"students": db.find_student(name)}


@app.route("/download")
def download():
    filename = request.args.get("file", "")
    return send_file(os.path.join(UPLOAD_DIR, filename))


@app.route("/ping")
def ping():
    host = request.args.get("host", "")
    status = os.system("ping -c 1 " + host)
    return {"reachable": status == 0}


@app.route("/login")
def login():
    target = request.args.get("next", "/")
    return redirect(target)


@app.route("/marks")
def marks():
    text = request.args.get("marks", "[]")
    return {"average": utils.average(utils.parse_marks(text))}


@app.route("/reset")
def reset():
    return {"token": utils.reset_token()}


if __name__ == "__main__":
    app.run(debug=True)
