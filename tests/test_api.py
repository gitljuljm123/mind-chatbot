"""추가 HTTP 클라이언트 패키지 없이 실제 로컬 서버를 검사한다."""

import json
import socket
import time
import unittest
from http.client import HTTPConnection
from threading import Thread

import uvicorn

from backend import config
from backend.main import app


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sock = socket.socket()
        cls.addClassCleanup(sock.close)
        sock.bind(("127.0.0.1", 0))
        cls.port = sock.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False))
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(setattr, server, "should_exit", True)
        deadline = time.monotonic() + 10
        while not server.started:
            if not thread.is_alive() or time.monotonic() > deadline:
                raise RuntimeError("로컬 테스트 서버를 시작하지 못했습니다.")
            time.sleep(0.02)

    def request(self, path, payload=None):
        conn = HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            if payload is None:
                conn.request("GET", path)
            else:
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                conn.request("POST", path, body, {"Content-Type": "application/json"})
            response = conn.getresponse()
            return response.status, response.read()
        finally:
            conn.close()

    def test_health(self):
        status, body = self.request("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})

    def test_public_config(self):
        status, body = self.request("/api/config")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {
            "name": config.APP_NAME,
            "greeting": config.GREETING,
            "message_limit": config.MESSAGE_LIMIT,
        })

    def test_development_chat(self):
        text = "오늘은 산책을 했어요 🌿"
        status, body = self.request("/api/chat", {"message": text})
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(set(data), {"mode", "reply"})
        self.assertEqual(data["mode"], "development")
        self.assertTrue(data["reply"].strip())
        self.assertNotIn(text, data["reply"])

    def test_message_limit(self):
        message = "가" * config.MESSAGE_LIMIT
        self.assertEqual(self.request("/api/chat", {"message": message})[0], 200)
        self.assertEqual(self.request("/api/chat", {"message": message + "나"})[0], 422)

    def test_invalid_chat(self):
        for payload in ({}, {"message": "  \n "}, {"message": 123}, {"message": "안녕", "history": []}):
            with self.subTest(payload=payload):
                self.assertEqual(self.request("/api/chat", payload)[0], 422)

    def test_static_files(self):
        status, body = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(b'id="chat-form"', body)
        for path in ("css/style.css", "js/chat.js", "assets/icons/mark.svg", "assets/images/sprout.svg"):
            with self.subTest(path=path):
                self.assertEqual(self.request(f"/static/{path}")[0], 200)

    def test_private_files(self):
        for path in ("/.env", "/.env.example", "/backend/main.py", "/static/../.env.example",
                     "/static/../backend/main.py", "/data/tests/free_hour.json"):
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 404)
