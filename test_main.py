import os
import struct
import unittest

import main


class TestEntryPng(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = main.png_bytes(main.render())

    def test_png_signature(self):
        self.assertEqual(self.data[:8], b"\x89PNG\r\n\x1a\n")

    def test_ihdr_dimensions_1024(self):
        self.assertEqual(self.data[12:16], b"IHDR")
        width, height = struct.unpack(">II", self.data[16:24])
        self.assertEqual((width, height), (1024, 1024))
        self.assertEqual(self.data[24], 8)   # bit depth
        self.assertEqual(self.data[25], 2)   # colour type RGB

    def test_size_within_1mib(self):
        self.assertGreater(len(self.data), 1024)
        self.assertLessEqual(len(self.data), 1024 * 1024)

    def test_main_writes_entry_png(self):
        main.main()
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
        self.assertTrue(os.path.isfile(path))
        with open(path, "rb") as f:
            head = f.read(24)
        self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", head[16:24]), (1024, 1024))


if __name__ == "__main__":
    unittest.main()
