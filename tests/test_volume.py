import math
import unittest

from volume import SharedVolume

SETTINGS = dict(ratio=20, rest=40, rest_after_s=1.0, fall_s=1.0, return_s=1.0, reversal_s=0)


def drive(vol, start, end, moving, x=lambda t: 0.5, speed=1.0, fresh=True, step=0.05):
    out = {}
    t = start
    while t <= end + 1e-9:
        out[round(t, 2)] = vol.update(t, x(t), speed, moving, fresh)
        t += step
    return out


class SharedVolumeTests(unittest.TestCase):
    def test_full_level_after_return_ramp(self):
        vol = SharedVolume(SETTINGS)
        out = drive(vol, 0, 3, True)
        self.assertAlmostEqual(out[0.0][0], 0.4, places=2)          # starts from rest
        self.assertAlmostEqual(out[0.5][0], 0.7, places=2)          # linear return ramp
        self.assertAlmostEqual(out[2.0][0], 1.0, places=3)
        self.assertEqual(out[2.0][1], 'moving')
        self.assertEqual(out[0.5][1], 'ramping')

    def test_generated_level_follows_ratio(self):
        vol = SharedVolume({**SETTINGS, 'return_s': 0})
        level, _ = vol.update(0, .5, 0.0, True, True)
        self.assertAlmostEqual(level, 0.4 * 19 / 20, places=3)      # no rolling speed: rest gate is closed
        level, _ = vol.update(0.1, .5, 0.5, True, True)
        self.assertAlmostEqual(level, 19.5 / 20, places=3)

    def test_holds_for_rest_after_then_s_curve_fall(self):
        vol = SharedVolume(SETTINGS)
        drive(vol, 0, 3, True)
        out = drive(vol, 3.05, 6, False)
        self.assertAlmostEqual(out[3.9][0], 1.0, places=3)          # still inside "rest after"
        self.assertAlmostEqual(out[4.55][0], 0.7, delta=0.03)       # about halfway down the 1 s fall
        self.assertEqual(out[4.55][1], 'falling')
        self.assertAlmostEqual(out[5.5][0], 0.4, places=3)
        self.assertEqual(out[5.5][1], 'resting')

    def test_zero_fall_drops_immediately_and_return_starts_where_fall_reached(self):
        vol = SharedVolume({**SETTINGS, 'fall_s': 0, 'rest_after_s': 0})
        drive(vol, 0, 3, True)
        self.assertAlmostEqual(vol.update(3.1, .5, 1, False, True)[0], 0.4, places=3)
        vol = SharedVolume({**SETTINGS, 'rest_after_s': 0})
        drive(vol, 0, 3, True)
        drive(vol, 3.05, 3.5, False)                                  # half a fall: factor 0.7
        out = drive(vol, 3.55, 5, True)
        half = 0.4 + 0.6 * (0.5 + 0.5 * math.cos(math.pi * 0.45))  # fall reached at 3.5 s
        self.assertAlmostEqual(out[3.55][0], half, delta=0.01)
        self.assertAlmostEqual(out[5.0][0], 1.0, places=3)

    def test_reversal_window_rests_on_one_way_motion(self):
        vol = SharedVolume({**SETTINGS, 'reversal_s': 1.0, 'fall_s': 0, 'return_s': 0})
        # Strokes reversing every 0.5 s stay up.
        out = drive(vol, 0, 4, True, x=lambda t: 0.2 if int(t * 2) % 2 == 0 else 0.8)
        self.assertAlmostEqual(out[4.0][0], 1.0, places=3)
        # Then a slow drift one way: no reversal for over a second -> rest.
        out = drive(vol, 4.05, 7, True, x=lambda t: min(1, 0.2 + (t - 4) * 0.2))
        self.assertAlmostEqual(out[7.0][0], 0.4, places=3)

    def test_no_input_is_zero_and_resets(self):
        vol = SharedVolume(SETTINGS)
        drive(vol, 0, 3, True)
        self.assertEqual(vol.update(3.1, .5, 1, True, False), (0.0, 'no input'))
        self.assertAlmostEqual(vol.update(3.2, .5, 1, True, True)[0], 0.4, places=2)


if __name__ == '__main__':
    unittest.main()
