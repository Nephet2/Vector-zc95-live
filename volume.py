"""Shared Volume: one intensity level from the script, used by every channel.

Adapted from Vector 1A's generated volume response. The channel curves then decide
where that volume goes (the part alpha/beta plays in ReStim), and the ZC95 dials
scale the result.

- Generated level = (ratio - 1 + rolling speed) / ratio.
- While motion keeps going it stays at the generated level. After motion stops it
  holds for `rest_after_s`, then falls to `rest` % along a half-cosine over `fall_s`.
- On return it ramps linearly back to full over `return_s`, starting from wherever
  the fall had reached.
- With `reversal_s` > 0 it only stays up while strokes keep reversing within that
  window; one-way drift rests.
"""
import math

REVERSAL_BAND = 0.01  # ignore position wobble below 1% of travel


class SharedVolume:
    def __init__(self, settings):
        self.settings = settings
        self.reset()

    def reset(self):
        self.factor = None
        self.active = False
        self.active_since = self.rise_from = None
        self.fall_since = self.fall_from = None
        self.last_moving = None
        self.direction = 0
        self.extreme = self.anchor = None
        self.last_reversal = None

    def _track_reversal(self, now, x):
        if self.anchor is None:
            self.anchor = self.extreme = x
            return
        if self.direction == 0:
            if abs(x - self.anchor) > REVERSAL_BAND:
                self.direction = 1 if x > self.anchor else -1
                self.extreme = x
            return
        if self.direction * (x - self.extreme) > 0:
            self.extreme = x
        elif self.direction * (self.extreme - x) > REVERSAL_BAND:
            self.last_reversal = now
            self.direction = -self.direction
            self.extreme = x

    def _fall(self, now, rest):
        fall = self.settings['fall_s']
        if fall <= 0 or self.fall_since is None or self.fall_from is None:
            return rest
        progress = (now - self.fall_since) / fall
        if progress >= 1:
            return rest
        return rest + (self.fall_from - rest) * (0.5 + 0.5 * math.cos(math.pi * max(0., progress)))

    def update(self, now, x, rolling_speed, moving, fresh):
        """Return (level 0..1, state) for this moment."""
        if not fresh:
            self.reset()
            return 0.0, 'no input'
        s = self.settings
        rest = s['rest'] / 100
        if moving:
            self.last_moving = now
        self._track_reversal(now, x)
        recent = self.last_moving is not None and now - self.last_moving <= s['rest_after_s'] + 1e-9
        if s['reversal_s'] > 0:
            recent = recent and self.last_reversal is not None and now - self.last_reversal <= s['reversal_s']
        active = recent and rolling_speed > .005
        generated = (s['ratio'] - 1 + max(0., min(1., rolling_speed))) / s['ratio']
        if not active:
            if self.active:
                self.fall_since, self.fall_from = now, self.factor
            self.active = False
            self.factor = self._fall(now, rest)
            state = 'falling' if self.factor > rest + 1e-6 else 'resting'
            return generated * self.factor, state
        if not self.active:
            self.active, self.active_since = True, now
            self.rise_from = rest if self.factor is None else self.factor
        ramp = s['return_s']
        progress = 1. if ramp <= 0 else min(1., max(0., (now - self.active_since) / ramp))
        self.factor = self.rise_from + (1 - self.rise_from) * progress
        return generated * self.factor, 'moving' if self.factor >= 1 - 1e-6 else 'ramping'
