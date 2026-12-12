import unittest

from harmony import HARMONY_STYLES, harmonize
from engine import Engine, defaults, validate


class HarmonyTests(unittest.TestCase):
    def test_unison_is_an_exact_copy(self):
        for v in (1, 31, 120, 255):
            self.assertEqual(harmonize('frequency', v, 'unison', 31, 200), v)
            self.assertEqual(harmonize('width', v, 'unison', 55, 206), v)

    def test_rate_ratio_is_true_hz(self):
        self.assertAlmostEqual(harmonize('frequency', 100, 'half_time', 31, 200), 50)
        self.assertAlmostEqual(harmonize('frequency', 100, 'bright_counterpoint', 31, 200), 125)

    def test_rate_folds_instead_of_pinning(self):
        # 180 x 1.25 = 225 > 200: goes the other way, 180 / 1.25 = 144.
        self.assertAlmostEqual(harmonize('frequency', 180, 'bright_counterpoint', 31, 200), 144)
        # 40 x 0.5 = 20 < 31: goes the other way, 40 / 0.5 = 80.
        self.assertAlmostEqual(harmonize('frequency', 40, 'half_time', 31, 200), 80)

    def test_contrary_mirrors_inside_channel_one_range(self):
        self.assertAlmostEqual(harmonize('frequency', 31, 'contrary_motion', 31, 200), 200)
        self.assertAlmostEqual(harmonize('frequency', 150, 'contrary_motion', 31, 200), 81)

    def test_width_offset_is_share_of_range_and_folds(self):
        # Deep Undertow: +12% of a 100-wide range.
        self.assertAlmostEqual(harmonize('width', 100, 'deep_undertow', 50, 150), 112)
        self.assertAlmostEqual(harmonize('width', 145, 'deep_undertow', 50, 150), 133)

    def test_results_stay_in_device_limits(self):
        for key in HARMONY_STYLES:
            for v in (1, 128, 255):
                for stem in ('frequency', 'width'):
                    out = harmonize(stem, v, key, 1, 255)
                    self.assertTrue(1 <= out <= 255, (key, stem, v, out))


class EngineHarmonyTests(unittest.TestCase):
    def frames(self, style, ticks=80):
        rows = defaults()
        for c in rows:
            c.update(enabled=True, frequency_damping_ms=0, width_damping_ms=0)
        rows[0].update(frequency_primary='position', frequency_mix=0, frequency_min=40, frequency_max=200,
                       width_primary='position', width_primary_invert=False, width_mix=0, width_min=50, width_max=150)
        rows[1].update(harmony=style, frequency_follow_ab=True, width_follow_ab=True)
        now = 0.
        engine = Engine(clock=lambda: now)
        engine.configure(dict(channels=rows, crossover=engine.crossover, volume=dict(enabled=False, delay_s=2, ratio=20)))
        out = []
        for tick in range(ticks):
            now = tick / 20
            if tick % 4 == 0:
                engine.ingest(f'L0{(tick * 300) % 10000:04d}I200', 'UDP')
            ch = engine.snapshot()['channels']
            if all(c['state'] in ('PREVIEW', 'GATED OFF', 'BACKGROUND') for c in ch[:2]):
                out.append(ch)
        return out

    def test_old_settings_without_harmony_stay_unison(self):
        rows = defaults()
        for c in rows:
            c.pop('harmony', None)
        self.assertEqual([c['harmony'] for c in validate(rows)[1:]], ['unison'] * 3)
        rows[1]['harmony'] = 'nonsense'
        with self.assertRaises(ValueError):
            validate(rows)

    def test_half_time_channel_two(self):
        for ch in self.frames('half_time'):
            f1, f2 = ch[0]['frequency'], ch[1]['frequency']
            expected = f1 * 0.5 if f1 * 0.5 >= 40 else f1 / 0.5
            self.assertAlmostEqual(f2, round(expected), delta=1)
            self.assertEqual(ch[1]['width'], ch[0]['width'])   # half-time leaves width alone

    def test_echo_lags_channel_one(self):
        frames = self.frames('echo', ticks=120)
        f1 = [ch[0]['frequency'] for ch in frames]
        f2 = [ch[1]['frequency'] for ch in frames]
        # 600 ms = 12 ticks at 20 Hz.
        for t in range(20, len(frames)):
            self.assertAlmostEqual(f2[t], f1[t - 12], delta=1)


if __name__ == '__main__':
    unittest.main()
