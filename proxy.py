#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地极简 HTTP/CONNECT 代理：把被投毒的 GitHub 域名钉到可用 IP。

监听 0.0.0.0:8899，手机浏览器代理填 127.0.0.1:8899 即可打开 github.com。
"""
import select, socket, socketserver, sys, threading, time

LISTEN = ("0.0.0.0", 8899)
PIN = {
    "github.com": "20.27.177.113",
    "www.github.com": "20.27.177.113",
    "api.github.com": "20.27.177.113",
    "uploads.github.com": "20.27.177.113",
    "objects.githubusercontent.com": "185.199.108.133",
    "raw.githubusercontent.com": "185.199.108.133",
    "codeload.github.com": "20.27.177.113",
    "github.githubassets.com": "185.199.108.154",
    "avatars.githubusercontent.com": "185.199.108.133",
}


def resolve(host, port):
    if host in PIN:
        return socket.create_connection((PIN[host], port), timeout=15)
    return socket.create_connection((host, port), timeout=15)


def pump(a, b):
    try:
        while True:
            r, _, _ = select.select([a, b], [], [], 300)
            if not r:
                return
            for s in r:
                d = s.recv(65536)
                if not d:
                    return
                (b if s is a else a).sendall(d)
    except Exception:
        pass


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        cli = self.request
        cli.settimeout(30)
        try:
            buf = b""
            while b"\r\n\r\n" not in buf:
                d = cli.recv(4096)
                if not d:
                    return
                buf += d
                if len(buf) > 65536:
                    return
            head, rest = buf.split(b"\r\n\r\n", 1)
            lines = head.split(b"\r\n")
            method, target, _ = lines[0].decode("latin-1").split(" ", 2)

            print(f"{time.strftime('%H:%M:%S')} {method} {target}", flush=True)
            if method.upper() == "CONNECT":
                host, _, port = target.partition(":")
                up = resolve(host, int(port or 443))
                cli.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
                if rest:
                    up.sendall(rest)
                pump(cli, up)
                return

            # plain HTTP：改写目标
            from urllib.parse import urlsplit
            u = urlsplit(target)
            host, port = u.hostname, u.port or 80
            path = (u.path or "/") + (("?" + u.query) if u.query else "")
            up = resolve(host, port)
            newhead = b"\r\n".join([f"{method} {path} HTTP/1.1".encode()] + lines[1:])
            up.sendall(newhead + b"\r\n\r\n" + rest)
            pump(cli, up)
        except Exception:
            try:
                cli.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            except Exception:
                pass
        finally:
            try: cli.close()
            except Exception: pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    srv = Server(LISTEN, Handler)
    print(f"proxy on {LISTEN[0]}:{LISTEN[1]}", flush=True)
    srv.serve_forever()
