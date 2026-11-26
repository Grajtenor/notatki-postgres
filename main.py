import os, secrets
import psycopg
from flask import Flask, render_template, request, redirect, session, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ['SECRET_KEY']
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SECURE=bool(os.getenv('K_SERVICE')), SESSION_COOKIE_SAMESITE='Lax', MAX_CONTENT_LENGTH=32768)

def db():
    return psycopg.connect(host=os.getenv('DB_HOST','localhost'), dbname=os.getenv('DB_NAME','notatki'), user=os.getenv('DB_USER','notatki'), password=os.environ['DB_PASSWORD'], connect_timeout=10)

def init_db():
    with db() as conn:
        conn.execute('SELECT pg_advisory_xact_lock(17423)')
        conn.execute('CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, email VARCHAR(254) UNIQUE NOT NULL, password_hash TEXT NOT NULL)')
        conn.execute('CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, content VARCHAR(1000) NOT NULL)')
        conn.execute('CREATE INDEX IF NOT EXISTS notes_user_idx ON notes(user_id)')

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(32)
    error = ''
    if request.method == 'POST':
        if not secrets.compare_digest(session['csrf'], request.form.get('csrf', '')):
            abort(403)
        action = request.form.get('action')
        if action in ('register', 'login'):
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            if not email or '@' not in email or len(email) > 254 or not 8 <= len(password) <= 128:
                error = 'Podaj e-mail i hasło (8–128 znaków).'
            else:
                with db() as conn:
                    if action == 'register':
                        row = conn.execute('INSERT INTO users (email,password_hash) VALUES (%s,%s) ON CONFLICT (email) DO NOTHING RETURNING id', (email,generate_password_hash(password))).fetchone()
                        if not row:
                            error = 'Nie można utworzyć konta.'
                    else:
                        row = conn.execute('SELECT id,password_hash FROM users WHERE email=%s', (email,)).fetchone()
                        if not row or not check_password_hash(row[1], password):
                            error = 'Nieprawidłowe dane logowania.'
                if not error:
                    session.clear()
                    session['uid'] = row[0]
                    return redirect('/')
        elif action == 'logout':
            session.clear()
            return redirect('/')
        elif action in ('create','update','delete'):
            if 'uid' not in session:
                abort(403)
            uid = session['uid']
            content = request.form.get('content','').strip()
            if action != 'delete' and not 1 <= len(content) <= 1000:
                abort(400)
            with db() as conn:
                if action == 'create':
                    conn.execute('INSERT INTO notes (user_id,content) VALUES (%s,%s)', (uid,content))
                else:
                    note_id = request.form.get('id', type=int)
                    if note_id is None or not 1 <= note_id <= 2147483647:
                        abort(400)
                    if action == 'update':
                        result = conn.execute('UPDATE notes SET content=%s WHERE id=%s AND user_id=%s',(content,note_id,uid))
                    else:
                        result = conn.execute('DELETE FROM notes WHERE id=%s AND user_id=%s',(note_id,uid))
                    if result.rowcount != 1:
                        abort(404)
            return redirect('/')
        else:
            abort(400)
    notes = []
    if 'uid' in session:
        with db() as conn:
            notes = conn.execute('SELECT id,content FROM notes WHERE user_id=%s ORDER BY id DESC',(session['uid'],)).fetchall()
    return render_template('index.html', notes=notes, error=error)

@app.after_request
def headers(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Content-Security-Policy'] = "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    return response

init_db()
