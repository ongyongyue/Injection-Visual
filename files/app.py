from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)

# DataBase setup
def get_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY,
            username TEXT,
            password TEXT,
            email    TEXT
        )
    """)
    conn.executemany(
        "INSERT INTO users VALUES (?,?,?,?)",
        [
            (1, "alice", "secret123",  "alice@example.com"),
            (2, "bob",   "hunter2",    "bob@example.com"),
            (3, "admin", "adm1n!pass", "admin@example.com"),
        ],
    )
    conn.commit()
    return conn

#Routes

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["POST"])
def login():
    data     = request.json
    username = data.get("username", "")
    password = data.get("password", "")
    mode     = data.get("mode", "vulnerable")   # "vulnerable" | "safe"

    conn = get_db()

    if mode == "vulnerable":
        # ❌ VULNERABLE — raw string interpolation
        query = (
            f"SELECT * FROM users "
            f"WHERE username = '{username}' "
            f"AND password = '{password}'"
        )
        try:
            rows   = conn.execute(query).fetchall()
            result = [dict(r) for r in rows]
            error  = None
        except Exception as exc:
            result = []
            error  = str(exc)
        finally:
            conn.close()

        return jsonify({"query": query, "result": result, "error": error, "mode": mode})

    else:
        # ✅ SAFE — parameterized query
        query = (
            "SELECT * FROM users "
            "WHERE username = ? "
            "AND password = ?"
        )
        display_query = (
            f"SELECT * FROM users\n"
            f"WHERE username = ?\n"
            f"  AND password = ?\n\n"
            f"-- Parameters: ['{username}', '{password}']"
        )
        try:
            rows   = conn.execute(query, (username, password)).fetchall()
            result = [dict(r) for r in rows]
            error  = None
        except Exception as exc:
            result = []
            error  = str(exc)
        finally:
            conn.close()

        return jsonify({"query": display_query, "result": result, "error": error, "mode": mode})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
