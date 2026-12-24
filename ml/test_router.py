import json
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from jsonschema import ValidationError
import router


class RouterTests(unittest.TestCase):
    rows = router.dataset(router.ROOT / "development.jsonl")

    def test_seed(self):
        self.assertEqual(len(self.rows), 50)
        self.assertEqual(sum(r["expected"]["route"] == "ignore" for r in self.rows), 25)
        gold = iter(self.rows)
        report = router.score(self.rows, lambda _: json.dumps(next(gold)["expected"]))
        self.assertEqual((report["exact"], report["amount_correct"]), (50, 8))

    def test_false_trigger(self):
        report = router.score(self.rows, lambda _: json.dumps(self.rows[-1]["expected"]))
        self.assertEqual(report["false_tool_triggers"], 37)
        self.assertEqual(report["false_trigger_rate"], 1)

    def test_invalid(self):
        for raw in ["no", '{"route":"tool"}', 'null']:
            self.assertEqual(router.score(self.rows[:1], lambda _: raw)["invalid"], 1)

    def test_bad_split(self):
        for patch in [dict(payer="z"), dict(participants=["a","a"]),
                      dict(amount_cents=-20), dict(amount_cents=0.5)]:
            pred = self.rows[25]["expected"]
            with self.assertRaises((ValueError, ValidationError)):
                router.check(dict(pred, arguments=pred["arguments"] | patch), {"a":"","b":"","c":""})

    def test_local_transport(self):
        seen = []
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                seen.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"choices":[{"message":{"content":"ok"}}]}')

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = Thread(target=server.handle_request, daemon=True)
            worker.start()
            ctx = self.rows[0]["input"]
            self.assertEqual(router.predict(ctx, "fixture", server.server_port), "ok")
            worker.join(2)
            path, payload = seen[0]
            self.assertEqual(path, "/v1/chat/completions")
            self.assertEqual(json.loads(payload["messages"][1]["content"]), ctx)
