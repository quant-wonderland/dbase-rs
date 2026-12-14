import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter_ns

from dbase import DBFFile


@unittest.skipUnless(hasattr(DBFFile, "_take_append_timings_ns"), "needs append-profile")
class AppendProfileTests(unittest.TestCase):
    def test_append_sample(self):
        for encoding, text in [(None, "test"), ("cp936", "测试")]:
            with self.subTest(encoding=encoding), tempfile.TemporaryDirectory() as tmp:
                table = DBFFile(str(Path(tmp) / "sample.dbf"), encoding)
                table.create([("NAME", "C", 20, None)])
                start = perf_counter_ns()
                self.assertIsNone(table.append_records([(text,)]))
                elapsed = perf_counter_ns() - start
                self.assertEqual(table.read_records(), [{"NAME": text}])
                with ThreadPoolExecutor(max_workers=1) as worker:
                    self.assertIsNone(worker.submit(DBFFile._take_append_timings_ns).result())
                timings = DBFFile._take_append_timings_ns()
                self.assertEqual(
                    [name for name, _ in timings],
                    [
                        "prepare_open",
                        "open",
                        "buffers",
                        "read_header",
                        "convert",
                        "seek_end",
                        "write_records",
                        "stream_position",
                        "rewrite_header",
                        "drop_records",
                        "close",
                    ],
                )
                self.assertTrue(all(ns >= 0 for _, ns in timings))
                self.assertLessEqual(sum(ns for _, ns in timings), elapsed)
                self.assertIsNone(DBFFile._take_append_timings_ns())

    def test_failed_append_discards_sample(self):
        with tempfile.TemporaryDirectory() as tmp:
            table = DBFFile(str(Path(tmp) / "sample.dbf"), "cp936")
            table.create([("NAME", "C", 20, None)])
            table.append_records([("test",)])
            with self.assertRaises(TypeError):
                table.append_records([("unused",), "invalid"])
            self.assertIsNone(DBFFile._take_append_timings_ns())
            self.assertEqual(table.read_records(), [{"NAME": "test"}])
