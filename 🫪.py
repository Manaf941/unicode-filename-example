"""
Toy web app with intentionally insecure data flows, for security-scanner testing.
Not for production use.

Endpoints:
  GET /user?username=<name>   -> looks up a user by username (SQL injection sink)
  GET /ping?host=<host>       -> pings a host (OS command injection sink)
"""

import sqlite3
import subprocess

from flask import Flask, request

app = Flask(__name__)

DB_PATH = "app.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, email TEXT)"
    )
    conn.execute(
        "INSERT OR IGNORE INTO users (id, username, email) VALUES (1, 'alice', 'alice@example.com')"
    )
    conn.commit()
    conn.close()


def find_user_by_username(username: str):
    """Look up a user in the database by username.

    VULNERABLE: builds the SQL query via string concatenation using
    unsanitized, attacker-controlled input from the HTTP request.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    query = "SELECT id, username, email FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return rows


def ping_host(host: str):
    """Ping a host and return the raw output.

    VULNERABLE: passes unsanitized, attacker-controlled input from the
    HTTP request straight into a shell command.
    """
    command = "ping -c 1 " + host
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout + result.stderr


@app.route("/user", methods=["GET"])
def user_lookup():
    username = request.args.get("username", "")
    rows = find_user_by_username(username)
    return {"query": username, "results": rows}


@app.route("/ping", methods=["GET"])
def ping():
    host = request.args.get("host", "")
    output = ping_host(host)
    return {"host": host, "output": output}


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
