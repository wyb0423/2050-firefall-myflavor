"""Check ordinary frame compensation independently of the external art archive."""
import json
import unittest

from script_support import ROOT
from ffpa_png_to_dds import EVENT, load_crops


class EventCropTests(unittest.TestCase):
    def test_all_ordinary_scenes_match_their_frame(self):
        entries = json.loads((ROOT / 'tools/ffpa_art_crops.json').read_text())['scenes']
        crops, errors = load_crops(entries, entries)
        self.assertFalse(errors)
        self.assertEqual(EVENT, (1700, 1200))
        self.assertEqual(sum('event' in c for c in crops.values()), 38)
        self.assertEqual(sum('wide' in c for c in crops.values()), 10)
        for name, crop in crops.items():
            if 'event' in crop:
                _, _, w, h = crop['event']
                self.assertGreaterEqual(h, EVENT[1])
                self.assertAlmostEqual(w / h, entries[name]['event']['frame_ratio'], delta=.001)
            if 'wide' in crop:
                _, _, w, h = crop['wide']
                self.assertEqual(h, round(w * 756 / 1920))

    def test_legacy_crop_and_invalid_compensation(self):
        crops, errors = load_crops({'a': {}}, ['a'])
        self.assertFalse(errors)
        self.assertEqual(crops['a']['event'], (260, 0, 2040, 1440))
        for entry in [{'wide': {'frame_ratio': 1.78}},
                      {'event': {'frame_ratio': 1.42}},
                      {'event': {'frame_ratio': 1.78, 'w': 2040}},
                      {'event': {'frame_ratio': 1.78, 'w': 2560, 'x': 1}}]:
            with self.subTest(entry=entry):
                self.assertTrue(load_crops({'a': entry}, ['a'])[1])


if __name__ == '__main__':
    unittest.main()
