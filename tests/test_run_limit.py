import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

pysolar = types.ModuleType("pysolar")
pysolar_solar = types.ModuleType("pysolar.solar")
pysolar_solar.get_altitude = lambda *args, **kwargs: 0
sys.modules.setdefault("pysolar", pysolar)
sys.modules.setdefault("pysolar.solar", pysolar_solar)

import sync_artwork


class RunLimitTests(unittest.TestCase):
    def test_keeps_only_newest_runs_and_never_deletes_files(self):
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(sync_artwork, "TOKEN_DIR", tmp), \
                patch.object(sync_artwork, "KEEP_LAST_RUNS", 3):
            local = set()
            kept = None
            for i in range(1, 6):
                local.add(f"r{i}.jpg")
                kept = sync_artwork.apply_run_limit(set(local))
            self.assertEqual(kept, {"r3.jpg", "r4.jpg", "r5.jpg"})
            # an older file stays excluded on later cycles with no new files
            self.assertEqual(sync_artwork.apply_run_limit(set(local)), kept)

    def test_disabled_returns_everything(self):
        with patch.object(sync_artwork, "KEEP_LAST_RUNS", 0):
            self.assertEqual(sync_artwork.apply_run_limit({"a.jpg"}), {"a.jpg"})


if __name__ == "__main__":
    unittest.main()


class ImageLimitTests(unittest.TestCase):
    def test_caps_to_newest_images_across_runs(self):
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(sync_artwork, "TOKEN_DIR", tmp), \
                patch.object(sync_artwork, "ARTWORK_DIR", tmp), \
                patch.object(sync_artwork, "KEEP_LAST_RUNS", 0), \
                patch.object(sync_artwork, "KEEP_LAST_IMAGES", 3):
            local = set()
            kept = None
            for i in range(1, 4):
                for j in (1, 2):
                    local.add(f"r{i}_{j}.jpg")
                kept = sync_artwork.apply_run_limit(set(local))
            self.assertEqual(kept, {"r2_2.jpg", "r3_1.jpg", "r3_2.jpg"})
