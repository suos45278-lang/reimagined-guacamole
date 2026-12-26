#!/usr/bin/env python3
"""
SQL Injection Simulator
- Runs locally on 127.0.0.1 only.
- /vuln demonstrates an intentionally vulnerable SQL query.
- /safe demonstrates a parameterized SQL query.
For educational use only. Do not expose this application to the public Internet.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import html
import sqlite3

HOST = "127.0.0.1"
PORT = 8080

db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

db.executemany(
    "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
    [
        ("alice", "alice123", "User"),
        ("bob", "bob123", "User"),
        ("admin", "admin123", "Administrator"),
        ("guest", "guest123", "Guest"),
        ("root", "root123", "Root"),
        ("developer", "dev123", "Developer"),
    ],
)
db.commit()


def page(title, body):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | SQL Injection Simulator</title>
<style>
:root {{ color-scheme: dark; }}
body {{ margin:0; background:#0b1020; color:#e8edf8;
       font:16px system-ui, sans-serif; }}
header {{ padding:18px 5%; background:#111a30; border-bottom:1px solid #293653; }}
main {{ max-width:850px; margin:32px auto; padding:0 18px; }}
nav a {{ color:#9fc5ff; margin-right:16px; text-decoration:none; }}
.card {{ background:#131e35; border:1px solid #293653; border-radius:12px;
         padding:20px; margin:16px 0; }}
input {{ display:block; box-sizing:border-box; width:100%; max-width:420px;
         padding:12px; margin:8px 0 14px; border:1px solid #405274;
         border-radius:8px; background:#0b1020; color:white; }}
button {{ padding:11px 18px; border:0; border-radius:8px;
          background:#3978d6; color:white; font-weight:600; cursor:pointer; }}
code, pre {{ background:#09101e; padding:3px 6px; border-radius:5px; }}
.notice {{ color:#ffcf80; }}
table {{ border-collapse:collapse; width:100%; }}
td, th {{ text-align:left; padding:9px; border-bottom:1px solid #293653; }}
a {{ color:#9fc5ff; }}
</style>
</head>
<body>
<header>
  <strong>SQL Injection Simulator</strong>
  <nav style="margin-top:12px">
    <a href="/">Home</a>
    <a href="/vuln">Vulnerable</a>
    <a href="/safe">Secure</a>
    <a href="/database">Database</a>
  </nav>
</header>
<main><h1>{html.escape(title)}</h1>{body}</main>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def send_html(self, content, status=200):
        data = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            body = """
            <section class="card">
              <p>Welcome to the SQL Injection Simulator running on your own device.</p>
              <p class="notice">Local educational environment only. Do not expose this server to the public Internet.</p>
              <p><a href="/vuln">Open Vulnerable Mode</a></p>
              <p><a href="/safe">Open Secure Mode</a></p>
              <p><a href="/database">View Sample Database</a></p>
            </section>
            <section class="card">
              <h2>Sample Accounts</h2>
              <p><code>alice / alice123</code></p>
              <p><code>bob / bob123</code></p>
              <p><code>admin / admin123</code></p>
              <p><code>guest / guest123</code></p>
              <p><code>root / root123</code></p>
              <p><code>developer / dev123</code></p>
            </section>
            """
            self.send_html(page("Home", body))
            return

        if path in ("/vuln", "/safe"):
            mode = "vuln" if path == "/vuln" else "safe"
            label = "Vulnerable" if mode == "vuln" else "Secure"
            body = f"""
            <section class="card">
              <p>Mode: <strong>{label}</strong></p>
              <form method="post" action="/login/{mode}">
                <label for="username">Username</label>
                <input id="username" name="username" autocomplete="off" required>
                <label for="password">Password</label>
                <input id="password" name="password" type="password" required>
                <button type="submit">Log In</button>
              </form>
            </section>
            """
            self.send_html(page(f"{label} Login", body))
            return

        if path == "/database":
            rows = db.execute(
                "SELECT id, username, role FROM users ORDER BY id"
            ).fetchall()
            table_rows = "".join(
                f"<tr><td>{row[0]}</td><td>{html.escape(row[1])}</td>"
                f"<td>{html.escape(row[2])}</td></tr>"
                for row in rows
            )
            body = (
                '<section class="card"><table><tr><th>ID</th>'
                '<th>Username</th><th>Role</th></tr>'
                f"{table_rows}</table></section>"
            )
            self.send_html(page("Database", body))
            return

        self.send_html(page("Page Not Found", "<p>404 - Page Not Found</p>"), 404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path not in ("/login/vuln", "/login/safe"):
            self.send_html(page("Page Not Found", "<p>404 - Page Not Found</p>"), 404)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0

        if length <= 0 or length > 4096:
            self.send_html(
                page("Invalid Request", "<p>The submitted data is invalid.</p>"),
                400,
            )
            return

        form = parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
        username = form.get("username", [""])[0]
        password = form.get("password", [""])[0]

        try:
            if path.endswith("/vuln"):
                # Intentionally unsafe: demonstrates SQL injection locally.
                query = (
                    "SELECT id, username, role FROM users "
                    f"WHERE username = '{username}' AND password = '{password}'"
                )
                rows = db.execute(query).fetchall()
                mode = "Vulnerable"
            else:
                # Secure example: user input is passed as SQL parameters.
                query = (
                    "SELECT id, username, role FROM users "
                    "WHERE username = ? AND password = ?"
                )
                rows = db.execute(query, (username, password)).fetchall()
                mode = "Secure"

            if rows:
                user = rows[0]
                result = (
                    f"<section class='card'><h2>Welcome back, "
                    f"{html.escape(user[1])}!</h2>"
                    f"<p>Role: <strong>{html.escape(user[2])}</strong></p>"
                    f"<p>Mode: {mode}</p></section>"
                )
            else:
                result = (
                    "<section class='card'><p>Login failed. "
                    "Please check your credentials.</p></section>"
                )

            self.send_html(page(f"{mode} Result", result))

        except sqlite3.Error as exc:
            # SQL errors are displayed only for this local educational lab.
            self.send_html(
                page(
                    "SQL Error",
                    f"<section class='card'><pre>{html.escape(str(exc))}</pre></section>",
                ),
                400,
            )

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"SQL Injection Simulator is running at http://{HOST}:{PORT}")
    print("Access it from this device only. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down the server...")
    finally:
        server.server_close()
        db.close()

