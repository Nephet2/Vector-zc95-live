import unittest

from engine import Engine, defaults, validate

LEGACY = {
    'fixed': dict(primary='fixed'),
    'position': dict(primary='position'),
    'speed': dict(primary='speed'),
    'inverse_speed': dict(primary='speed', primary_invert=True),
    'blend': dict(primary='position', secondary='speed', mix=40),
    'inv_position_speed': dict(primary='position', primary_invert=True, secondary='speed', mix=40),
    'vector': dict(primary='vector'),
}


def mixer(stem, primary, primary_invert=False, secondary='speed', secondary_invert=False, mix=0, lag_ms=0):
    return {stem + '_primary': primary, stem + '_primary_invert': primary_invert,
            stem + '_secondary': secondary, stem + '_secondary_invert': secondary_invert,
            stem + '_mix': mix, stem + '_lag_ms': lag_ms}


def run(rows, ticks=120, volume=None):
    now = 0.
    engine = Engine(clock=lambda: now)
    engine.configure(dict(channels=rows, crossover=engine.crossover,
                          volume=volume or dict(enabled=False, delay_s=2, ratio=20)))
    frames = []
    for tick in range(ticks):
        now = tick / 20
        if tick % 10 == 0:
            engine.ingest(f'L0{(tick * 37) % 10000:04d}I500', 'UDP')
        frames.append(engine.snapshot()['channels'])
    return frames


def base_rows():
    rows = defaults()
    for c in rows:
        c.update(enabled=True, power_min=5, power_max=60, power_rest_enabled=False)
    return rows


class MixerTests(unittest.TestCase):
    def test_new_defaults_round_trip_without_legacy_fields(self):
        rows = validate(defaults())
        for c in rows:
            for stem in ('power', 'frequency', 'width'):
                self.assertNotIn(stem + '_mode', c)
                self.assertNotIn(stem + '_speed_mix', c)
                self.assertIn(stem + '_lag_ms', c)
        self.assertEqual(rows[0]['frequency_primary'], 'position')
        self.assertEqual(rows[0]['frequency_secondary'], 'speed')
        self.assertEqual(rows[0]['frequency_mix'], 67)
        self.assertTrue(rows[0]['width_primary_invert'])

    def test_every_legacy_mode_matches_its_mixer_equivalent(self):
        for mode, spec in LEGACY.items():
            for stem in ('power', 'frequency', 'width'):
                legacy = base_rows()
                legacy[0].update({stem + '_mode': mode, stem + '_speed_mix': 40})
                modern = base_rows()
                modern[0].update(mixer(stem, **spec))
                self.assertEqual(run(legacy), run(modern), f'{mode} / {stem}')

    def test_legacy_mode_wins_over_mixer_fields_in_old_files(self):
        row = defaults()[0]
        row.update(power_mode='speed', power_speed_mix=10)
        c = validate([row] + defaults()[1:])[0]
        self.assertEqual((c['power_primary'], c['power_primary_invert'], c['power_mix']), ('speed', False, 0))
        self.assertNotIn('power_mode', c)

    def test_earlier_channel_only(self):
        rows = defaults()
        rows[1].update(mixer('power', 'ch1'))
        validate(rows)
        for bad in (0, 1):
            rows = defaults()
            rows[bad].update(mixer('power', 'ch' + str(bad + 1)))
            with self.assertRaises(ValueError):
                validate(rows)
        rows = defaults()
        rows[2].update(mixer('width', 'ch3'))
        with self.assertRaises(ValueError):
            validate(rows)

    def test_channel_two_follows_channel_one_power(self):
        rows = base_rows()
        rows[0].update(mixer('power', 'position'), power_damping_ms=0)
        rows[1].update(mixer('power', 'ch1'), power_min=0, power_max=100, power_damping_ms=0)
        for c in rows:
            c['curve'] = {'points': [[0, 100], [100, 100]], 'interpolation': 'linear'}
        frames = run(rows)
        for ch in frames[30:]:
            one, two = ch[0], ch[1]
            share = (one['power'] - 5) / 55
            self.assertAlmostEqual(two['power'], max(0, min(1, share)) * 100, delta=0.2)

    def test_lag_delays_the_response(self):
        def rows(lag):
            r = base_rows()
            r[0].update(mixer('power', 'position', lag_ms=lag), power_damping_ms=0)
            r[0]['curve'] = {'points': [[0, 100], [100, 100]], 'interpolation': 'linear'}
            return r
        plain = [ch[0]['power'] for ch in run(rows(0))]
        lagged = [ch[0]['power'] for ch in run(rows(500))]
        # 500 ms = 10 ticks at 20 Hz.
        for t in range(40, 120):
            self.assertAlmostEqual(lagged[t], plain[t - 10], delta=0.05)

    def test_inverted_secondary_and_mix(self):
        rows = base_rows()
        rows[0].update(mixer('frequency', 'fixed', secondary='position', secondary_invert=True, mix=50),
                       frequency_min=0 + 1, frequency_max=201, frequency_damping_ms=0)
        frames = run(rows)
        for ch in frames[5:]:
            x = ch[0]['position']
            expected = 1 + 200 * (0.5 + 0.5 * (1 - x))
            self.assertAlmostEqual(ch[0]['frequency'], expected, delta=1)

    def test_sources_are_one_script_plus_earlier_channels(self):
        rows = defaults()
        rows[0].update(mixer('power', 'axis:R0'))
        with self.assertRaises(ValueError):
            validate(rows)
        for name in ('fixed', 'speed', 'vector', 'position'):
            rows = defaults()
            rows[3].update(mixer('width', name, secondary='ch3'))
            validate(rows)


    def test_power_follows_shared_volume(self):
        rows = base_rows()
        rows[0].update(mixer('power', 'volume'), power_min=0, power_max=80, power_damping_ms=0)
        rows[0]['curve'] = {'points': [[0, 100], [100, 100]], 'interpolation': 'linear'}
        now = 0.
        engine = Engine(clock=lambda: now)
        engine.configure(dict(channels=rows, crossover=engine.crossover,
                              volume=dict(enabled=False, delay_s=2, ratio=20, axis='L0', rest=40,
                                          rest_after_s=0.5, fall_s=0, return_s=0.5, reversal_s=0)))
        seen = []
        for tick in range(200):
            now = tick / 20
            if tick < 120 and tick % 2 == 0:
                engine.ingest(f'L0{(tick * 450) % 10000:04d}I100', 'UDP')
            frame = engine.snapshot()
            level = frame['shared_volume']['level']
            ch = frame['channels'][0]
            if ch['state'] == 'PREVIEW':
                self.assertAlmostEqual(ch['envelope'], 80 * level / 100, delta=0.2)
                seen.append(frame['shared_volume']['state'])
        self.assertIn('moving', seen)
        self.assertIn('resting', seen)


    def test_lookahead_smoothing_applies_when_ramp_is_primary(self):
        def freq(window):
            rows = base_rows()
            rows[0].update(mixer('frequency', 'vector', secondary='speed', mix=60),
                           frequency_min=20, frequency_max=220, frequency_damping_ms=0,
                           frequency_rest_enabled=False, frequency_smoothing_s=window)
            now = 0.
            engine = Engine(clock=lambda: now)
            engine.configure(dict(channels=rows, crossover=engine.crossover,
                                  volume=dict(enabled=True, delay_s=2, ratio=20)))
            out = []
            for tick in range(240):
                now = tick / 20
                if tick % 5 == 0:   # alternating fast and slow strokes: speed steps
                    span = 6000 if (tick // 40) % 2 else 1500
                    engine.ingest(f'L0{(2000 + span * ((tick // 5) % 2)):04d}I250', 'UDP')
                out.append(engine.snapshot()['channels'][0]['frequency'])
            return out[80:]
        raw, smooth = freq(0), freq(2)
        jumps = lambda xs: max(abs(a - b) for a, b in zip(xs, xs[1:]))
        self.assertNotEqual(raw, smooth)
        self.assertLess(jumps(smooth), jumps(raw) / 2)


if __name__ == '__main__':
    unittest.main()
