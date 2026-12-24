import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import adapters
import benchmark
import router


class Fixtures(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.file = self.root / "dialogues_001.json"

    def test_banking(self):
        self.file.write_text('text,category\n"my, card",card_arrival\n')
        self.assertEqual(adapters.sample("banking77", self.file), [("0", "my, card", "card_arrival")])

    def test_clinc(self):
        self.file.write_text('{"train":[["secret","a"]],"test":[["hi","greet"]],"oos_test":[["q","oos"]]}')
        self.assertEqual({r[2] for r in adapters.sample("clinc150", self.file)}, {"greet", "oos"})

    def test_sgd(self):
        frame = dict(service="Payment_1", state={"active_intent": "SendMoney"})
        turn = dict(speaker="USER", utterance="send", frames=[frame])
        self.file.write_text(json.dumps([dict(dialogue_id="d", turns=[turn, turn])]))
        rows = list(adapters.records("sgd", self.root))
        self.assertEqual(rows[0], ("d/0", [("USER", "send")], frame["state"]))

    def test_bfcl(self):
        answers = self.root / "possible_answer"
        answers.mkdir()
        self.file.write_text('{"id":"b","question":[[]],"function":[]}')
        (answers / self.file.name).write_text('{"id":"a","ground_truth":[1]}\n{"id":"b","ground_truth":[]}')
        self.assertEqual(adapters.sample("bfcl", self.file), [("b", ([[]], []), [])])

    @patch("benchmark.api")
    def test_thinking(self, api):
        api.return_value = dict(message=dict(content="{}", thinking="unexpected"), done_reason="stop")
        with self.assertRaises(RuntimeError):
            benchmark.chat({})
        self.assertIs(api.call_args.args[1]["think"], False)
        api.return_value = dict(message=dict(content="{}"), done_reason="length")
        self.assertEqual(benchmark.chat({}), ("{}", "length"))

    def test_recall(self):
        rows = router.dataset(benchmark.DATA)
        report = router.score(rows, lambda _: "bad")
        self.assertEqual((report["invalid"], report["macro_f1"], report["relevant_recall"]), (50, 0, 0))
        self.assertEqual(router.score(rows, benchmark.rules)["false_tool_triggers"], 0)
