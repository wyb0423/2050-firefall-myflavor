"""Check ordinary frame compensation independently of the external art archive."""
import json
import unittest

from script_support import ROOT, definitions, fields, one
from ffpa_png_to_dds import EVENT, EVENT_VARIANTS, load_crops


class EventCropTests(unittest.TestCase):
    def test_all_ordinary_scenes_match_their_frame(self):
        entries = json.loads((ROOT / 'tools/ffpa_art_crops.json').read_text())['scenes']
        crops, errors = load_crops(entries, entries)
        self.assertFalse(errors)
        self.assertEqual(EVENT, (1700, 1200))
        self.assertEqual(sum('event' in c for c in crops.values()), 38)
        self.assertEqual(sum('wide' in c for c in crops.values()), 10)
        self.assertEqual(sum('long_event' in c for c in crops.values()), 8)
        self.assertEqual(sum('balanced_event' in c for c in crops.values()), 1)
        for name, crop in crops.items():
            for suffix in ('event', *EVENT_VARIANTS):
                if suffix not in crop:
                    continue
                _, _, w, h = crop[suffix]
                self.assertGreaterEqual(w, EVENT[0])
                self.assertGreaterEqual(h, EVENT[1])
                self.assertAlmostEqual(w / h, entries[name][suffix]['frame_ratio'], delta=.001)
                if suffix in EVENT_VARIANTS:
                    self.assertLess(w / h, entries[name]['event']['frame_ratio'])
            if 'wide' in crop:
                _, _, w, h = crop['wide']
                self.assertEqual(h, round(w * 756 / 1920))

    def test_only_selected_events_use_alternate_crops(self):
        expected = {
            'archive_registry_long': {'ffpa_tur_flavor.1'},
            'caucasus_pipeline_long': {'ffpa_tur_flavor.178'},
            'na_continental_rail_long': {'ffpa_na_flavor.4', 'ffpa_usa_flavor.112'},
            'na_federal_hall_long': {'ffpa_usa_flavor.111', 'ffpa_usa_flavor.114', 'ffpa_usa_flavor.150'},
            'na_main_street_long': {'ffpa_na_flavor.1'},
            'port_and_trade_long': {'ffpa_tur_flavor.52'},
            'university_records_long': {'ffpa_usa_flavor.113'},
            'village_school_balanced': {'ffpa_tur_flavor.21'},
            'waterworks_long': {'ffpa_tur_flavor.51'},
        }
        actual = {}
        for path in (ROOT / 'events').glob('ffpa_*.txt'):
            for key, event in definitions(path).items():
                for image in fields(event, 'event_image'):
                    for value in fields(image, 'texture'):
                        texture = value.strip('"')
                        if not texture.endswith(('_long_event.dds', '_balanced_event.dds')):
                            continue
                        self.assertIn(fields(event, 'gui_window'), ([], ['event_window']))
                        self.assertEqual(one(event, 'event_image'), image)
                        self.assertEqual(one(image, 'texture'), value)
                        self.assertTrue((ROOT / texture).is_file(), texture)
                        scene = texture.removeprefix('gfx/event_pictures/ffpa/ffpa_scene_').removesuffix('_event.dds')
                        actual.setdefault(scene, set()).add(key)
        self.assertEqual(actual, expected)

    def test_legacy_crop_and_invalid_compensation(self):
        crops, errors = load_crops({'a': {}}, ['a'])
        self.assertFalse(errors)
        self.assertEqual(crops['a']['event'], (260, 0, 2040, 1440))
        for entry in [{'wide': {'frame_ratio': 1.78}},
                      {'event': False, 'long_event': {'frame_ratio': 1.54}},
                      {'long_event': {}},
                      {'balanced_event': {'frame_ratio': 1.6, 'w': 1800}},
                      {'event': {'frame_ratio': 1.42}},
                      {'event': {'frame_ratio': 1.78, 'w': 2040}},
                      {'event': {'frame_ratio': 1.78, 'w': 2560, 'x': 1}}]:
            with self.subTest(entry=entry):
                self.assertTrue(load_crops({'a': entry}, ['a'])[1])


if __name__ == '__main__':
    unittest.main()
