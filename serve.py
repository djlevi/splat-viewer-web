#!/usr/bin/env python3
"""Local folder server for Splat Viewer. Listens on 127.0.0.1 only.

Usage:  python3 serve.py [root_folder] [--puerto 8765] [--no-abrir] [--log]
Opens http://127.0.0.1:8765 in the browser. Default root: current directory.
"""
import http.server
import json
import os
import sys
import threading
import urllib.parse
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = os.path.realpath(os.path.expanduser(args[0] if args else '.'))
PORT = int(sys.argv[sys.argv.index('--puerto') + 1]) if '--puerto' in sys.argv else 8765


def safe(rel):
    p = os.path.realpath(os.path.join(ROOT, rel.lstrip('/')))
    if p != ROOT and not p.startswith(ROOT + os.sep):
        raise PermissionError(rel)
    return p


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *a):
        if '--log' in sys.argv:
            sys.stderr.write('%s %s\n' % (self.address_string(), fmt % a))
            sys.stderr.flush()

    def send_json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(u.query)
        try:
            if u.path in ('/', '/index.html'):
                return self.send_file(os.path.join(HERE, 'index.html'), 'text/html; charset=utf-8')
            if u.path == '/api/ls':
                rel = qs.get('path', [''])[0]
                p = safe(rel)
                dirs, plys = [], []
                for e in sorted(os.scandir(p), key=lambda e: e.name.lower()):
                    if e.name.startswith('.'):
                        continue
                    if e.is_dir():
                        n = sum(1 for x in os.scandir(e.path) if x.name.lower().endswith('.ply'))
                        dirs.append({'name': e.name, 'plys': n})
                    elif e.name.lower().endswith('.ply'):
                        plys.append({'name': e.name, 'size': e.stat().st_size})
                return self.send_json({'root': ROOT, 'path': '' if p == ROOT else os.path.relpath(p, ROOT),
                                       'dirs': dirs, 'plys': plys})
            if u.path.startswith('/files/'):
                p = safe(urllib.parse.unquote(u.path[len('/files/'):]))
                return self.send_file(p, 'application/octet-stream')
            self.send_error(404)
        except PermissionError:
            self.send_error(403)
        except FileNotFoundError:
            self.send_error(404)

    def do_HEAD(self):
        u = urllib.parse.urlparse(self.path)
        try:
            if u.path.startswith('/files/'):
                p = safe(urllib.parse.unquote(u.path[len('/files/'):]))
                self.send_response(200)
                self.send_header('Content-Type', 'application/octet-stream')
                self.send_header('Content-Length', str(os.path.getsize(p)))
                self.end_headers()
                return
            self.send_error(404)
        except (PermissionError, FileNotFoundError):
            self.send_error(404)

    def send_file(self, p, ctype):
        size = os.path.getsize(p)
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(size))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        with open(p, 'rb') as f:
            while chunk := f.read(1 << 20):
                self.wfile.write(chunk)


if __name__ == '__main__':
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H)
    url = f'http://127.0.0.1:{PORT}/'
    print(f'Splat Viewer at {url}  (root: {ROOT})  - Ctrl+C to stop')
    if '--no-abrir' not in sys.argv:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
