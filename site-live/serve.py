#!/usr/bin/env python3
"""Local preview server with clean-URL rewrites matching the live host (/pricing -> pricing.html)."""
import http.server
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8943


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def translate_path(self, path):
        clean = path.split('?', 1)[0].split('#', 1)[0].rstrip('/')
        if clean and '.' not in os.path.basename(clean):
            candidate = os.path.join(ROOT, clean.lstrip('/') + '.html')
            if os.path.isfile(candidate):
                return candidate
        return super().translate_path(path)


if __name__ == '__main__':
    http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
