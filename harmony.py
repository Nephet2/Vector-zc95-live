"""Harmony styles: Channels 2-4 derive pulse rate and width from Channel 1.

Pulse rate is real Hz on the ZC95, so rate styles are true ratios. Width styles
offset by a share of Channel 1's width range. A step that would leave Channel 1's
range goes the other way instead (folds), then is clamped, as in Vector1A.
"""

HARMONY_STYLES = {
    'unison':              dict(label='Unison', ratio=1.0, width=0.0, lag_ms=0,
                                hint='Same as Channel 1'),
    'warm_interval':       dict(label='Warm Interval', ratio=1.12, width=-0.06, lag_ms=0,
                                hint='Rate x1.12, a little narrower'),
    'bright_counterpoint': dict(label='Bright Counterpoint', ratio=1.25, width=-0.10, lag_ms=0,
                                hint='Rate x1.25, narrower and crisper'),
    'deep_undertow':       dict(label='Deep Undertow', ratio=0.6, width=0.12, lag_ms=300,
                                hint='Rate x0.6, wider, 300 ms behind'),
    'half_time':           dict(label='Half-time', ratio=0.5, width=0.0, lag_ms=0,
                                hint='Rate x0.5, a slower rhythm'),
    'contrary_motion':     dict(label='Contrary Motion', ratio=None, width=0.0, lag_ms=0,
                                hint='Rate falls as Channel 1 rises'),
    'tidal_swell':         dict(label='Tidal Swell', ratio=0.75, width=0.08, lag_ms=800,
                                hint='Rate x0.75, wider, 800 ms behind'),
    'echo':                dict(label='Echo', ratio=1.0, width=0.0, lag_ms=600,
                                hint='Same as Channel 1, 600 ms behind'),
}


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def harmonize(stem, value, style, lo, hi):
    """Channel 2-4 value for `stem` ('frequency' or 'width') from Channel 1's value and range."""
    s = HARMONY_STYLES[style]
    if s['ratio'] == 1.0 and not s['width']:
        return value   # Unison / Echo: an exact copy, as Follow Channel 1 always was
    if stem == 'frequency':
        if s['ratio'] is None:
            return _clamp(lo + hi - value, lo, hi)
        out = value * s['ratio']
        if not lo <= out <= hi:
            out = value / s['ratio']
        return _clamp(out, lo, hi)
    step = s['width'] * (hi - lo)
    out = value + step
    if not lo <= out <= hi:
        out = value - step
    return _clamp(out, lo, hi)
