"""Check dedicated event-window scenes without requiring the external PNG archive."""
import json

from script_support import ROOT, definitions, fields, one


def main():
    expected = {
        'ffpa_na_flavor.3': 'border_medical_crossing',
        'ffpa_na_flavor.111': 'atlantic_port_radio',
        'ffpa_na_flavor.114': 'plains_mobile_service',
        'ffpa_flavor.15': 'joint_rescue_training',
        'ffpa_usa_flavor.1': 'interstate_broadcast',
        'ffpa_usa_flavor.5': 'emergency_dispatch',
        'ffpa_usa_flavor.105': 'emergency_dispatch',
    }
    crops = json.loads((ROOT / 'tools/ffpa_art_crops.json').read_text(encoding='utf-8'))['scenes']
    events = {}
    for name in ('north_american', 'na_predecessor_v2', 'eastern_mediterranean',
                 'american_political', 'usa_politics_v2'):
        events.update(definitions(ROOT / f'events/ffpa_{name}_events.txt'))
    for key, scene in expected.items():
        event = events[key]
        assert fields(event, 'gui_window') in ([], ['event_window']), key
        picture = one(event, 'event_image')
        stem = f'ffpa_scene_{scene}'
        path = f'gfx/event_pictures/ffpa/{stem}'
        assert one(picture, 'texture').strip('"') == path + '_event.dds', key
        assert not fields(picture, 'video'), key
        assert crops[stem]['wide'] is False and 'skip' not in crops[stem], stem
        assert (ROOT / (path + '_event.dds')).is_file(), stem
        assert not (ROOT / (path + '_wide.dds')).exists(), stem
    print(f'PASS: {len(set(expected.values()))} dedicated scenes bound to {len(expected)} default event windows.')


if __name__ == '__main__':
    main()
