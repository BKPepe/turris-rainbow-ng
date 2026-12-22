#!/usr/bin/env python3

# SPDX-License-Identifier: GPL-3.0-or-later

import importlib.util
import pathlib
import shutil
import tempfile
import unittest

BACKEND = """
class Backend:
    def handled(self, ledid):
        return True
"""
FRAMES = "animate\t255\t0\t0\t100\t0\t0\t255\t100"


class Reload(unittest.TestCase):
    def assertFrames(self, expected, *levels):
        """Compare the number of frames of every animated LED after the given levels are loaded."""
        with tempfile.TemporaryDirectory() as tmp:
            # The animator loads the backend from its own directory
            path = pathlib.Path(tmp) / "animator.py"
            shutil.copy(pathlib.Path(__file__).with_name("animator.py"), path)
            path.with_name("animator_backend.py").write_text(BACKEND)
            spec = importlib.util.spec_from_file_location("animator", path)
            animator = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(animator)
            animator.report = lambda *args: None
            animator.rainbowdir = pathlib.Path(tmp) / "state"
            animator.rainbowdir.mkdir()
            for i, level in enumerate(levels):
                (animator.rainbowdir / f"{i:03}-level").write_text(level)
            animator.reload()
        self.assertEqual({led: len(frames) for led, frames in animator.configuration.items()}, expected)

    def test_frames(self):
        self.assertFrames({0: 2}, f"1\t2\t3\t{FRAMES}\n")

    def test_color_only(self):
        self.assertFrames({0: 2}, f"1\t2\t3\t{FRAMES}\n", "4\t5\t6\t-\n")

    def test_other_mode(self):
        self.assertFrames({1: 2}, f"1\t2\t3\t{FRAMES}\n" * 2, "-\t-\t-\tenable\n-\t-\t-\t-\n")

    def test_no_frames(self):
        self.assertFrames({1: 2}, f"1\t2\t3\t{FRAMES}\n" * 2, "-\t-\t-\tanimate\n-\t-\t-\t-\n")


if __name__ == "__main__":
    unittest.main()
