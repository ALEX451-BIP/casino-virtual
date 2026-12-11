from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / 'casino.sqlite3'
HTML_PATH = Path(r'C:\Users\Admin\Downloads\index (75).html')
HOST = os.environ.get('CASINO_HOST', '127.0.0.1')
PORT = int(os.environ.get('CASINO_PORT', '20130'))
AUTH_TOKEN = os.environ.get('CASINO_DB_TOKEN', '').strip()

_lock = threading.Lock()

def init_db() -> None:
    with sqlite3.connect(DB_PATH, timeout=8) as con:
        con.execute('CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT NOT NULL, updated REAL NOT NULL)')
        con.execute('CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY AUTOINCREMENT, k TEXT NOT NULL, updated REAL NOT NULL)')
        con.commit()

def get_value(k: str) -> str | None:
    with _lock, sqlite3.connect(DB_PATH, timeout=8) as con:
        row = con.execute('SELECT v FROM kv WHERE k=?', (k,)).fetchone()
        return None if row is None else row[0]

def put_value(k: str, v: str) -> None:
    with _lock, sqlite3.connect(DB_PATH, timeout=8) as con:
        con.execute(
            'INSERT INTO kv(k,v,updated) VALUES(?,?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v, updated=excluded.updated',
            (k, v, time.time()),
        )
        con.commit()

class Handler(BaseHTTPRequestHandler):
    server_version = 'CasinoLocalDB/1.0'

    def _cors(self) -> None:
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, PUT, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Cache-Control', 'no-store')

    def _json(self, status: int, obj: object) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(status); self._cors(); self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)

    def _auth(self) -> bool:
        if not AUTH_TOKEN:
            return True
        return self.headers.get('Authorization') == 'Bearer ' + AUTH_TOKEN

    def _key_from_path(self) -> str | None:
        prefix = '/api/state/'
        if not self.path.startswith(prefix): return None
        key = unquote(self.path[len(prefix):].split('?', 1)[0].strip('/'))
        if not key or len(key) > 200: return None
        return key

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204); self._cors(); self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split('?', 1)[0]
        if path in ('/api/ping', '/health'):
            self._json(200, {'ok': True, 'db': str(DB_PATH), 'kilocal': False, 'auth_required': bool(AUTH_TOKEN)}); return
        key = self._key_from_path()
        if key is not None:
            if not self._auth():
                self._json(401, {'error': 'auth requerida'}); return
            value = get_value(key); self._json(200, {'key': key, 'value': value}); return
        if path in ('/', '/index.html'):
            try:
                body = HTML_PATH.read_bytes(); self.send_response(200); self._cors(); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body); return
            except OSError:
                self._json(500, {'error': 'index.html no disponible'}); return
        self._json(404, {'error': 'not found'})

    def _put_or_post(self) -> None:
        key = self._key_from_path()
        if key is None:
            self._json(400, {'error': 'key requerida'}); return
        if not self._auth():
            self._json(401, {'error': 'auth requerida'}); return
        try:
            length = int(self.headers.get('Content-Length') or '0')
            raw = self.rfile.read(max(0, min(length, 5_000_000))); payload = json.loads(raw.decode('utf-8') or '{}')
            if isinstance(payload, dict) and 'value' in payload:
                value = payload['value']
                if not isinstance(value, str): value = json.dumps(value, ensure_ascii=False)
            elif isinstance(payload, dict) and 'json' in payload:
                value = payload['json'] if isinstance(payload['json'], str) else json.dumps(payload['json'], ensure_ascii=False)
            elif isinstance(payload, str): value = payload
            else: value = json.dumps(payload, ensure_ascii=False)
            put_value(key, value); self._json(200, {'ok': True, 'key': key}); return
        except Exception as exc:
            self._json(400, {'error': str(exc)}); return

    def do_PUT(self) -> None:  # noqa: N802
        self._put_or_post()

    def do_POST(self) -> None:  # noqa: N802
        self._put_or_post()

    def log_message(self, fmt: str, *args: object) -> None:
        print('%s - %s' % (self.address_string(), fmt % args), flush=True)

if __name__ == '__main__':
    BASE.mkdir(parents=True, exist_ok=True); init_db(); print(f'Casino DB listening http://{HOST}:{PORT} db={DB_PATH}', flush=True); ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
