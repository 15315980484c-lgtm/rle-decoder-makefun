"""Tests for the run-length decoder. Run: python3 main.test.py"""

import os
import stat
import tempfile
import unittest
from unittest import mock

import main
from main import decode


class DecodeTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(decode(b"a3b1\n"), b"aaab\n")

    def test_single_pair_count_one(self):
        self.assertEqual(decode(b"z1\n"), b"z\n")

    def test_adjacent_same_letter(self):
        self.assertEqual(decode(b"a2a3\n"), b"aaaaa\n")

    def test_multi_digit_counts(self):
        self.assertEqual(decode(b"a10b100c12345\n"),
                         b"a" * 10 + b"b" * 100 + b"c" * 12345 + b"\n")

    def test_no_trailing_newline(self):
        self.assertEqual(decode(b"a2b2"), b"aabb\n")

    def test_empty_input(self):
        self.assertEqual(decode(b"\n"), b"\n")
        self.assertEqual(decode(b""), b"\n")

    def test_whole_alphabet(self):
        data = b"".join(bytes((code,)) + b"1" for code in range(97, 123))
        self.assertEqual(decode(data + b"\n"),
                         b"abcdefghijklmnopqrstuvwxyz\n")

    def test_output_ends_with_single_lf(self):
        out = decode(b"a5\n")
        self.assertTrue(out.endswith(b"\n"))
        self.assertFalse(out.endswith(b"\n\n"))

    def test_large_100k_pairs(self):
        pairs = [(97 + i % 26, i % 19 + 1) for i in range(100000)]
        data = b"".join(bytes((letter,)) + str(count).encode()
                         for letter, count in pairs) + b"\n"
        expected = b"".join(bytes((letter,)) * count
                             for letter, count in pairs) + b"\n"
        self.assertEqual(decode(data), expected)


class MainTest(unittest.TestCase):
    def test_argv_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            in_path = os.path.join(tmp, "case.in")
            out_path = os.path.join(tmp, "nested", "case.out")
            with open(in_path, "wb") as handle:
                handle.write(b"x3y2x1\n")
            self.assertEqual(main.main(["main.py", in_path, out_path]), 0)
            with open(out_path, "rb") as handle:
                self.assertEqual(handle.read(), b"xxxyyx\n")
            mode = stat.S_IMODE(os.stat(out_path).st_mode)
            self.assertEqual(mode & 0o777, 0o644)

    def test_missing_input_dir_is_graceful(self):
        with mock.patch("main.os.listdir", side_effect=OSError):
            self.assertEqual(main.main(["main.py"]), 0)

    def test_no_input_file_is_graceful(self):
        with mock.patch("main.os.listdir", return_value=["readme.txt"]):
            self.assertEqual(main.main(["main.py"]), 0)


if __name__ == "__main__":
    unittest.main()
