
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from http.cookies import SimpleCookie
from datetime import datetime
import sqlite3
import html
import secrets
import shutil
import hmac

# ==================================
# CONFIGURATION
# ==================================

HOST = "127.0.0.1"
PORT = 8080

PROJECT_DIR = Path(__file__).resolve().parent

ALLOWED_EXTENSIONS = {
    ".py", ".html", ".htm", ".css", ".js", ".txt"
}

MAX_FILE_SIZE = 256 * 1024

# ==================================
# DATABASE
# ==================================

db = sqlite3.connect(":memory:")

db.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT,
    role TEXT
)
""")

db.executemany(
    "INSERT INTO users VALUES (?, ?, ?, ?)",
    [
        (1, "alice", "alice123", "User"),
        (2, "bob", "bob123", "User"),
        (3, "admin", "admin123", "Administrator"),
        (4, "guest", "guest123", "Guest"),
        (5, "root", "root123", "Root"),
        (6, "developer", "dev123", "Developer")
    ]
)

# ==================================
# SESSIONS
# ==================================

sessions = {}

def create_session(username, role, mode):
    token = secrets.token_urlsafe(32)
    csrf = secrets.token_urlsafe(24)

    sessions[token] = {
        "username": username,
        "role": role,
        "mode": mode,
        "csrf": csrf
    }

    return token


def get_session(handler):
    cookie = SimpleCookie()

    try:
        cookie.load(handler.headers.get("Cookie", ""))
        token = cookie["session"].value
        return sessions.get(token)
    except (KeyError, Exception):
        return None


def require_developer(handler):
    session = get_session(handler)

    if not session or session["role"] != "Developer":
        return None

    return session


# ==================================
# HTML STYLE
# ==================================

STYLE = """
<style>
*{box-sizing:border-box}

body{
 margin:0;
 background:#0b1020;
 color:#e5e7eb;
 font-family:system-ui,Arial;
 padding:20px
}

main{
 max-width:850px;
 margin:30px auto
}

header{
 padding:25px;
 background:#151e33;
 border-radius:16px
}

h1{margin:0;color:#60a5fa}

.card{
 background:#151e33;
 border:1px solid #293650;
 border-radius:14px;
 padding:20px;
 margin-top:18px
}

input,textarea{
 width:100%;
 padding:13px;
 margin:8px 0;
 border-radius:8px;
 border:1px solid #46536d;
 background:#0b1020;
 color:white
}

textarea{
 min-height:350px;
 font-family:monospace;
 resize:vertical
}

button{
 padding:12px 20px;
 border:0;
 border-radius:8px;
 background:#2563eb;
 color:white;
 font-weight:bold;
 width:100%;
 margin-top:10px
}

a{color:#60a5fa;text-decoration:none}

.result{
 padding:14px;
 background:#0b1020;
 border-radius:8px;
 overflow-wrap:anywhere
}

.good{color:#4ade80}
.bad{color:#fb7185}

small{color:#94a3b8}

table{
 width:100%;
 border-collapse:collapse
}

td,th{
 padding:10px;
 border-bottom:1px solid #334155;
 text-align:left
}

nav{
 display:flex;
 gap:20px;
 flex-wrap:wrap;
 margin-top:20px
}

.file{
 padding:13px;
 margin:8px 0;
 background:#0b1020;
 border-radius:8px;
 display:flex;
 justify-content:space-between;
 gap:10px;
 flex-wrap:wrap
}

.role{
 display:inline-block;
 padding:7px 15px;
 border-radius:20px;
 background:#1e3a8a;
 color:#bfdbfe
}

pre{
 white-space:pre-wrap;
 overflow-wrap:anywhere
}
</style>
"""

# ==================================
# PAGE TEMPLATE
# ==================================

def page(content):
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport"
 content="width=device-width,initial-scale=1">
<title>SQLi Lab v4</title>
{STYLE}
</head>
<body>
<main>
<header>
<h1>SQLi Lab v4</h1>
<p>Web Security Training Environment</p>
<small>Localhost only · SQLite · Python</small>

<nav>
<a href="/">Dashboard</a>
<a href="/vuln">Vulnerable</a>
<a href="/safe">Secure</a>
<a href="/database">Database</a>
<a href="/welcome">Profile</a>
<a href="/logout">Logout</a>
</nav>
</header>
{content}
</main>
</body>
</html>"""


# ==================================
# RESPONSE HELPERS
# ==================================

class Handler(BaseHTTPRequestHandler):

    def send_page(self, content, status=200):
        data = page(content).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8"
        )
        self.send_header(
            "Content-Length",
            str(len(data))
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location, token=None):
        self.send_response(303)
        self.send_header("Location", location)

        if token:
            self.send_header(
                "Set-Cookie",
                f"session={token}; HttpOnly; SameSite=Strict; Path=/"
            )

        self.end_headers()

    def message(self, title, text, good=False):
        color = "good" if good else "bad"

        return f"""
        <section class="card">
            <h2>{html.escape(title)}</h2>
            <p class="{color}">{html.escape(text)}</p>
            <a href="/">Return Dashboard</a>
        </section>
        """

# ==================================
# SAFE FILE ACCESS
# ==================================

    def get_project_file(self, filename):
        if not filename or Path(filename).name != filename:
            raise ValueError("Invalid filename")

        target = (PROJECT_DIR / filename).resolve()

        if target.parent != PROJECT_DIR:
            raise ValueError("Access denied")

        if target.suffix.lower() not in ALLOWED_EXTENSIONS:
            raise ValueError("File extension not allowed")

        if not target.is_file():
            raise FileNotFoundError("File not found")

        if target.stat().st_size > MAX_FILE_SIZE:
            raise ValueError("File exceeds size limit")

        return target

# ==================================
# GET REQUEST
# ==================================

    def do_GET(self):

        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        # DASHBOARD

        if path == "/":

            content = """
            <section class="card">
                <h2>Dashboard</h2>
                <p>Welcome to SQLi Lab v4.</p>
                <p class="good">● Server running</p>

                <a href="/vuln">Vulnerable Mode</a>
                <br><br>
                <a href="/safe">Secure Mode</a>
                <br><br>
                <a href="/database">Database Explorer</a>
            </section>
            """

        # LOGIN

        elif path in ("/vuln", "/safe"):

            mode = (
                "Vulnerable"
                if path == "/vuln"
                else "Secure"
            )

            username = params.get("username", [""])[0]
            password = params.get("password", [""])[0]

            result = None
            error = None
            query = ""

            if "username" in params:

                try:

                    if path == "/vuln":

                        query = (
                            "SELECT id, username, role "
                            "FROM users "
                            f"WHERE username = '{username}' "
                            f"AND password = '{password}'"
                        )

                        result = db.execute(query).fetchall()

                    else:

                        query = (
                            "SELECT id, username, role "
                            "FROM users "
                            "WHERE username = ? AND password = ?"
                        )

                        result = db.execute(
                            query,
                            (username, password)
                        ).fetchall()

                except sqlite3.Error as e:
                    error = str(e)

            if result:

                user = result[0]

                token = create_session(
                    user[1],
                    user[2],
                    mode
                )

                self.redirect("/welcome", token)
                return

            output = ""

            if result is not None:
                output = """
                <div class="result bad">
                    <h3>LOGIN FAILED</h3>
                    Invalid username or password.
                </div>
                """

            elif error:
                output = (
                    '<div class="result bad">'
                    + html.escape(error)
                    + '</div>'
                )

            query_display = ""

            if query:
                query_display = (
                    '<section class="card">'
                    '<h3>SQL Query</h3><pre>'
                    + html.escape(query)
                    + '</pre></section>'
                )

            content = f"""
            <section class="card">
                <h2>{mode} Mode</h2>

                <p class="{'bad' if path == '/vuln' else 'good'}">
                    {
                        'Unsafe query construction'
                        if path == '/vuln'
                        else 'Parameterized SQL query'
                    }
                </p>

                <form method="GET" action="{path}">
                    <label>Username</label>
                    <input name="username"
                        value="{html.escape(username, quote=True)}"
                        required>

                    <label>Password</label>
                    <input name="password"
                        type="password"
                        required>

                    <button type="submit">Login</button>
                </form>

                {output}
            </section>

            {query_display}
            """

        # WELCOME

        elif path == "/welcome":

            session = get_session(self)

            if not session:
                self.redirect("/")
                return

            username = html.escape(session["username"])
            role = html.escape(session["role"])
            mode = html.escape(session["mode"])

            developer_link = ""

            if session["role"] == "Developer":
                developer_link = """
                <p>
                    <a href="/developer">
                    Open Developer Panel →
                    </a>
                </p>
                """

            content = f"""
            <section class="card" style="text-align:center">
                <h1>Welcome Back!</h1>
                <h2>{username}</h2>

                <p class="good">LOGIN SUCCESSFUL</p>

                <span class="role">{role}</span>

                <div class="result">
                    <p>Username: {username}</p>
                    <p>Role: {role}</p>
                    <p>Login Mode: {mode}</p>
                </div>

                {developer_link}
            </section>
            """

        # DATABASE

        elif path == "/database":

            rows = db.execute(
                "SELECT id, username, role FROM users"
            ).fetchall()

            table = "".join(
                "<tr>"
                + "".join(
                    "<td>"
                    + html.escape(str(x))
                    + "</td>"
                    for x in row
                )
                + "</tr>"
                for row in rows
            )

            content = f"""
            <section class="card">
                <h2>Database Explorer</h2>

                <table>
                    <tr>
                        <th>ID</th>
                        <th>Username</th>
                        <th>Role</th>
                    </tr>
                    {table}
                </table>
            </section>
            """

        # DEVELOPER PANEL

        elif path == "/developer":

            session = require_developer(self)

            if not session:
                self.send_page(
                    self.message(
                        "403 Forbidden",
                        "Developer permission required."
                    ),
                    403
                )
                return

            files = []

            for item in sorted(PROJECT_DIR.iterdir()):

                if (
                    item.is_file()
                    and item.suffix.lower() in ALLOWED_EXTENSIONS
                ):

                    files.append(
                        f"""
                        <div class="file">
                            <span>{html.escape(item.name)}</span>
                            <a href="/developer/edit?file={
                                html.escape(item.name, quote=True)
                            }">Open / Edit</a>
                        </div>
                        """
                    )

            content = """
            <section class="card">
                <h2>Developer Panel</h2>
                <p class="good">Developer access granted.</p>
                <p>Project directory files:</p>
            """ + "".join(files) + """
            </section>
            """

        # EDIT FILE

        elif path == "/developer/edit":

            session = require_developer(self)

            if not session:
                self.send_page(
                    self.message("403 Forbidden", "Access denied."),
                    403
                )
                return

            filename = params.get("file", [""])[0]

            try:

                target = self.get_project_file(filename)
                source = target.read_text(encoding="utf-8")

                content = f"""
                <section class="card">
                    <h2>Editing: {html.escape(filename)}</h2>

                    <form method="POST" action="/developer/save">

                        <input type="hidden"
                            name="csrf"
                            value="{html.escape(session['csrf'])}">

                        <input type="hidden"
                            name="filename"
                            value="{html.escape(filename, quote=True)}">

                        <textarea name="content"
                            spellcheck="false">{html.escape(source)}</textarea>

                        <button type="submit">
                            Save Changes
                        </button>
                    </form>

                    <p>
                        <a href="/developer">Back to File Manager</a>
                    </p>
                </section>
                """

            except (ValueError, OSError) as e:

                self.send_page(
                    self.message("Cannot open file", str(e)),
                    400
                )
                return

        # LOGOUT

        elif path == "/logout":

            cookie = SimpleCookie()

            try:
                cookie.load(
                    self.headers.get("Cookie", "")
                )

                token = cookie["session"].value
                sessions.pop(token, None)

            except Exception:
                pass

            self.send_response(303)
            self.send_header("Location", "/")
            self.send_header(
                "Set-Cookie",
                "session=; Max-Age=0; HttpOnly; Path=/"
            )
            self.end_headers()
            return

        else:

            self.send_page(
                self.message("404", "Page not found."),
                404
            )
            return

        self.send_page(content)

# ==================================
# POST REQUEST
# ==================================

    def do_POST(self):

        path = urlparse(self.path).path

        session = require_developer(self)

        if path != "/developer/save":
            self.send_page(
                self.message("404", "Page not found."),
                404
            )
            return

        if not session:
            self.send_page(
                self.message("403 Forbidden", "Access denied."),
                403
            )
            return

        try:

            length = int(self.headers.get("Content-Length", "0"))

            if length <= 0 or length > MAX_FILE_SIZE + 8192:
                raise ValueError("Invalid request size")

            body = self.rfile.read(length).decode("utf-8")
            data = parse_qs(body, keep_blank_values=True)

            csrf = data.get("csrf", [""])[0]

            if not hmac.compare_digest(
                csrf,
                session["csrf"]
            ):
                raise ValueError("Invalid CSRF token")

            filename = data.get("filename", [""])[0]
            content = data.get("content", [""])[0]

            encoded = content.encode("utf-8")

            if len(encoded) > MAX_FILE_SIZE:
                raise ValueError("File exceeds size limit")

            target = self.get_project_file(filename)

            backup = PROJECT_DIR / (
                target.name
                + "."
                + datetime.now().strftime("%Y%m%d_%H%M%S")
                + ".bak"
            )

            shutil.copy2(target, backup)

            target.write_text(
                content,
                encoding="utf-8"
            )

            self.send_page(
                self.message(
                    "File saved",
                    f"{filename} saved. Backup: {backup.name}",
                    True
                )
            )

        except (ValueError, OSError, UnicodeError) as e:

            self.send_page(
                self.message("Save failed", str(e)),
                400
            )


# ==================================
# START SERVER
# ==================================

server = HTTPServer(
    (HOST, PORT),
    Handler
)

print("=" * 45)
print("SQLi Lab v4")
print(f"Server: http://{HOST}:{PORT}")
print("Developer account: developer")
print("Role: Developer")
print("=" * 45)

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nServer stopped.")
finally:
    server.server_close()

