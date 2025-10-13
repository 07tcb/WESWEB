from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from datetime import datetime
import json
from pathlib import Path

data_file = Path("guestbook.json")

app = Flask(__name__)
app.secret_key = "dev"  # byt i produktion

def read_posts():
    if not data_file.exists():
        return []
    try:
        with open(data_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def write_posts(items):
    with open(data_file, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

@app.route("/", methods=["GET"])
def index():
    posts = read_posts()
    posts.sort(key=lambda p: p.get("time", ""), reverse=True)
    return render_template("index.html", posts=posts)

@app.route("/sign", methods=["POST"])
def sign():
    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip()
    homepage = (request.form.get("homepage") or "").strip()
    comment = (request.form.get("comment") or "").strip()

    if not name or not comment:
        flash("namn och kommentar krävs", "err")
        return redirect(url_for("index"))

    posts = read_posts()
    next_id = max([p.get("id", 0) for p in posts], default=0) + 1
    now = datetime.now().isoformat(timespec="seconds")

    item = {
        "id": next_id,
        "name": name,
        "email": email,
        "homepage": homepage,
        "comment": comment,
        "time": now
    }
    posts.append(item)
    write_posts(posts)
    flash("inlägg sparat", "ok")
    return redirect(url_for("index"))

@app.route("/api/posts")
def api_posts():
    posts = read_posts()
    posts.sort(key=lambda p: p.get("time", ""), reverse=True)
    return jsonify(posts)

if __name__ == "__main__":
    if not data_file.exists():
        write_posts([])
    app.run(debug=True)