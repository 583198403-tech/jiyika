# -*- coding: utf-8 -*-
"""记忆卡 本地静态服务器（零依赖，Python 3）"""
import http.server
import os
import socket
import sys
import json as _json

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000

EXT = http.server.SimpleHTTPRequestHandler.extensions_map.copy()
EXT.update({
    '.webmanifest': 'application/manifest+json',
    '.svg': 'image/svg+xml',
})

SYNC_FILE = os.path.join(ROOT, '.sync-data.json')


def _load_sync():
    try:
        with open(SYNC_FILE, 'r', encoding='utf-8') as f:
            return _json.load(f)
    except Exception:
        return None


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = EXT

    def translate_path(self, path_):
        p = super().translate_path(path_)
        root = os.path.abspath(ROOT)
        if os.path.abspath(p).startswith(root):
            return p
        return os.path.join(root, 'index.html')

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, fmt, *args):
        pass

    def handle_sync(self):
        if self.command == 'GET':
            data = _load_sync()
            if data is None:
                self.send_response(404)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(b'{"ok":false,"message":"no data"}')
                return
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(_json.dumps(data).encode('utf-8'))
            return
        if self.command == 'POST':
            try:
                length = int(self.headers.get('Content-Length') or 0)
                if length <= 0 or length > 10 * 1024 * 1024:
                    raise ValueError('bad length')
                body = self.rfile.read(length)
                data = _json.loads(body.decode('utf-8'))
                if not isinstance(data, dict) or not isinstance(data.get('decks'), list):
                    raise ValueError('invalid data')
                try:
                    with open(SYNC_FILE, 'w', encoding='utf-8') as f:
                        f.write(body.decode('utf-8'))
                except OSError:
                    pass
                cards = sum(len(d.get('cards') or []) for d in data['decks'])
                resp = _json.dumps({'ok': True, 'decks': len(data['decks']), 'cards': cards})
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(resp.encode('utf-8'))
            except Exception:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(b'{"ok":false,"message":"bad json"}')
            return
        self.send_response(405)
        self.end_headers()

    def do_GET(self):
        if self.path.split('?')[0] == '/sync':
            self.handle_sync()
            return
        super().do_GET()

    def do_POST(self):
        if self.path.split('?')[0] == '/sync':
            self.handle_sync()
            return
        self.send_response(405)
        self.end_headers()


def lan_ips():
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ips.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            if not ip.startswith('127.'):
                ips.add(ip)
    except OSError:
        pass
    return ips


def run(port):
    if port > PORT + 10:
        print('端口 %d~%d 均被占用，请关闭占用程序后重试。' % (PORT, PORT + 10))
        sys.exit(1)
    try:
        httpd = http.server.ThreadingHTTPServer(('0.0.0.0', port), Handler)
    except OSError:
        print('端口 %d 被占用，尝试端口 %d …' % (port, port + 1))
        run(port + 1)
        return
    print('')
    print('=' * 46)
    print('  记忆卡 本地服务器已启动')
    print('  本机访问:  http://127.0.0.1:%d/' % port)
    for ip in lan_ips():
        print('  手机访问:  http://%s:%d/   (手机需连接同一 Wi-Fi)' % (ip, port))
    print('  按 Ctrl+C 停止服务器')
    print('=' * 46)
    print('')
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('已停止服务器。')


if __name__ == '__main__':
    os.chdir(ROOT)
    run(PORT)
