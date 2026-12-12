# Vector ZC95 Live

A standalone Windows controller that turns MultiFunPlayer T-code into dynamic ZC95 output over Bluetooth or Wi-Fi. Four numbered channels have independent editable curves, power envelopes, pulse repetition and pulse width. This is a separate application from ReStim Vector; ReStim and FOCSTIM are not required.

## Download and run

Extract the Windows x64 release ZIP and double-click **Vector-ZC95.exe**. Keep its `_internal` folder beside it. Python is bundled. Use desktop Chrome or Edge for the interface.

The interface opens at `http://127.0.0.1:8766`. Keep the console window open while using Vector; closing it shuts down the listener. Close an older launcher before starting a new one.

Settings save automatically in `settings-zc95-v3.json` beside the launcher. When upgrading, copy your existing settings file into the new folder before launching. To run from source, use `START_VECTOR_ZC95.bat` with Python 3.10 or newer.

Power Envelope, Pulse Repetition and Pulse Width have independent Look-ahead smoothing sliders on each channel. With the buffer enabled, their centred window smooths changes inside the configured Min–Max range. A two-second look-ahead supports a window up to four seconds. Zero uses the existing response, as does playback without a look-ahead buffer.

Power smoothing acts before the channel curve and includes rest transitions. The envelope heading shows the smoothed ceiling. The power meter shows how much the curve uses on each stroke.

The black line on each response bar shows the target before its response damping or look-ahead smoothing. The red half-marker shows the resulting command. The Power Envelope bar applies the channel curve to both readings.

## Included starter preset

Fresh installs load Steve's tested configuration from `starter-settings.json`. Existing saved settings take precedence. The starter includes four smooth curves on L0, Vector rolling-speed power, a two-second buffer, and damped frequency/width response.

| Channel | Background command | Maximum command | Pulse repetition | Width per phase |
| --- | ---: | ---: | ---: | ---: |
| 1 | 38.5% | 100% | 40-183 Hz | 80-120 us |
| 2 | 43% | 100% | 40-100 Hz | 80-120 us |
| 3 | 0% | 10% | 40-100 Hz | 80-120 us |
| 4 | 0% | 10% | 40-100 Hz | 80-120 us |

All four channels are enabled in this preset. These are software command percentages before the physical dial multiplier, not measured watts or calibrated sensation. Review the ranges and start with the device dials at zero. The app always starts with hardware output stopped; loading settings never starts output.

## MultiFunPlayer input

Configure one MFP output to Vector, then select the matching input transport in Vector:

| Transport | MFP destination |
| --- | --- |
| UDP | Host `127.0.0.1`, port `12355` |
| WebSocket | `ws://127.0.0.1:12355/ws` |
| TCP | Host `127.0.0.1`, port `12355`, newline-delimited T-code |

UDP works well locally and has no persistent connection to drop. Configure repeated output, including stationary positions, ideally every 100-500 ms. UDP input expires after the current T-code interval plus two seconds of silence. Healthy WebSocket/TCP connections support idle holds. Auto accepts all supported transports; use one MFP output at a time to avoid competing sources. Changing the input selection stops hardware and clears old input.

## Connect over Bluetooth

The **Ready to start** checklist in the ZC95 panel ticks each step off as it happens. Start output stays greyed out, and says what it is waiting for, until every line is ticked.

1. Turn the ZC95 physical dials to zero.
2. If a red **Hard Neutral is ON** banner shows, press **Release Hard Neutral**. Hard Neutral stays on until released, even after reloading the page. The Escape key turns it on.
3. Play a script in MultiFunPlayer so Vector receives movement.
4. Put the ZC95 in BLE remote mode. Select Bluetooth, click **Connect ZC95**, and choose the device.
5. Set Power dial mode to **Scale** on the ZC95 and tick its box in the checklist.
6. Make sure at least one channel is enabled, and review its power range.
7. Press **Start output**. Output ramps up over two seconds; then raise the dials slowly.

## Connect over Wi-Fi

Connect the ZC95 to your Wi-Fi through its Remote Access configuration. Select Wi-Fi in Vector and enter the IP shown on the device. Both PC and ZC95 must be on the same LAN. Close other device clients. Allow local-network access if Chrome asks.

For Vector/MFP output, the first connection installs `vector_wifi.lua` in an empty Lua slot. It never overwrites an existing script. The receiver is named **Vector WiFi v1** and is reused on later connections. If no empty slot is available, installation stops with an explanation.

Click Start output after connecting. Wi-Fi remote mode shows the device's **Limit** screen. Vector follows reported dial levels through remote power and Lua multiplies by the Vector command, providing the intended scaling: 20% Vector command with a 50% dial gives approximately 10% output on the firmware command scale. Feedback can take about 250 ms plus network time; dial reductions retain the firmware's immediate clamp.

Both output transports start with a two-second ramp and use the full configured range, without an extra test cap or timed-test duration. The browser watchdog pauses on a stalled command feed. The Wi-Fi receiver additionally zeros output if no committed frame arrives for 1.5 seconds while its Lua loop is running. A frozen device cannot execute that check.

Unexpected connection/source interruptions can pause and resume Vector output while Run remains requested, with a new ramp. Stop, Disconnect and Hard Neutral cancel that request. After Hard Neutral, press Release Hard Neutral, then Start output. Keep the control tab visible; hiding it pauses output. Connection alone never starts output.

## Volume

The **Volume** panel generates one intensity for every channel from the script, like Vector's volume. It builds with rolling speed (Ramp / speed ratio), holds for **Rest after** seconds once motion stops, eases down to **Rest level** over **Fall time**, and climbs back over **Return ramp** when motion resumes. With **Reversal window** above zero it only stays up while strokes keep changing direction. Each channel's curve decides where the Volume goes, as alpha and beta do in ReStim, and the ZC95 dials scale the result. A channel uses it when its Power envelope Primary is **Volume**; **Use Volume on all channels** sets that for every channel with a two-second look-ahead.

## Harmony and Symphony mixes

Channels 2-4 each have a **Harmony with Channel 1** dropdown. With a style chosen, that channel's pulse rate and width come from Channel 1 and its own pulse controls are greyed out; its power stays its own. Pulse rate on the ZC95 is real Hz, so the rate steps are true ratios:

| Style | Pulse rate | Pulse width |
|---|---|---|
| Unison | same as Channel 1 | same |
| Warm Interval | x1.12 | a little narrower |
| Bright Counterpoint | x1.25 | narrower |
| Deep Undertow | x0.6, 300 ms behind | wider |
| Half-time | x0.5 | same |
| Contrary Motion | falls as Channel 1 rises | same |
| Tidal Swell | x0.75, 800 ms behind | wider |
| Echo | same, 600 ms behind | same, 600 ms behind |

Steps stay inside Channel 1's range: one that would leave it goes the other way instead. **Off** uses the channel's own settings. Settings from earlier versions with Follow Channel 1 ticked load as Unison.

The **Symphony mix** panel sets Channel 1's pulse rate and width and the Harmony of Channels 2-4 in one click: Balanced Classic, Contrary Motion, Call & Response, Anchored Groove, Velvet Drift, Kinetic Pulse and Travelling Wave. Power, ranges and curves are kept, except by **Travelling Wave**, which makes each channel's power repeat the channel before it 300 ms later on a flat curve, so the sensation moves across the electrodes. Everything stays editable after applying a mix.

## Recommended settings

Fresh installs start with these (`starter-settings.json`). **Use Volume on all channels** sets up the power part on an existing install.

- **Power: 100% Volume on every channel.** Power envelope Primary = Volume, Background min 0, Max 100. Set each channel's strength on the ZC95 dials (Scale mode) instead of in the app.
- **Curves decide where.** For two channels, a crossover: Channel 1 high at the bottom of the stroke, Channel 2 high at the top, blending through the middle.
- **Volume:** look-ahead buffer on with a 2-3 s delay, Rest level 40-50%, Rest after 1 s, Fall time 3-5 s, Return ramp 2-4 s.
- **Pulse repetition:** Primary Ramp, Secondary Speed (Invert) at 50-70%, look-ahead smoothing 2-4 s.
- **Pulse width:** Primary Ramp (Invert), Secondary Speed at 30-40%, look-ahead smoothing 2-4 s.
- **Look-ahead smoothing** goes up to twice the look-ahead delay (a 3 s delay allows 6 s). It needs the buffer on.
- **To avoid snapping:** don't combine a Rest level of 0% with a Return ramp of 0 s; leave smoothing on wherever Speed is mixed in; for fast scripts raise Full-speed reference (Source & smoothing) to 200-300 %/s so Speed doesn't sit at its maximum.

## Curves and dynamic response

The curve editor maps source position (X, 0-100%) to response (Y, 0-100%) independently for each channel. Drag points, double-click to add, or edit selected coordinates numerically. Endpoints stay at X=0 and X=100. Up to 24 points are supported. Smooth interpolation passes through points without overshooting neighbouring point values; linear interpolation is also available.

Built-in curve presets include flat, rising, falling, bell, valley and crossover shapes. Two-channel crossover and four-staggered-peak presets provide alternative layouts. These stop hardware before changing mappings. The 2D overview and rotatable 3D ribbons show curve response and live position markers. They represent mappings, not electric fields or measured hardware output.

Each channel can select a source axis, inversion, smoothing and background/maximum power. Each of its settings (power, pulse repetition, pulse width) follows a **Primary** source mixed with a **Secondary** source: **Mix %** is the Secondary share (0% = Primary only, 30% = 70/30), **Invert** flips a source for contrary motion, and **Lag ms** (0-2000) delays that setting. Sources are Volume (the shared Volume below), Fixed (constant), Speed, Ramp (Vector rolling speed), Position, or an earlier channel's same setting: Channel 2 can follow Channel 1, Channel 3 can follow Channels 1-2, and so on, never backwards. Following an earlier channel with a lag makes a sensation travel from one electrode pair to the next. Settings from v0.9.6 and earlier convert automatically: each old Response mode is a Primary/Secondary pair. Global input inversion applies across channels.

Power uses `background + (dynamic envelope - background) * curve response`. The background remains when the curve reaches zero; disabled channels, Hard Neutral and unavailable input override it to zero. Several channels can be high together; curves do not normalise to a fixed total.

**Vector volume** is a preset that selects rolling-speed power, a two-second buffer, ratio 20, 40% rest excursion and a 0.5-second return ramp. Position, power and texture share the buffer delay. Per-channel Power envelope selections remain authoritative after applying the preset. Frequency and width damping smooth their response separately. Pulse repetition is 1-255 Hz; equal positive and negative widths are 1-255 us per phase.

Valid edits apply and save automatically. There is no Apply button. See [CONTROL_GUIDE.md](CONTROL_GUIDE.md) for further mapping details.

## Optional Wi-Fi pattern player

Use this when no funscript is available. It runs native ZC95 patterns independently of MFP and Vector curves:

1. Select Wi-Fi and **Output source: Wi-Fi pattern player**.
2. Connect, then click Refresh patterns.
3. Choose a built-in or uploaded pattern and click Play pattern.
4. Adjust its numeric or choice controls while playing. A pattern button appears if supported.

Physical dials control power, with a two-second startup ramp. Stop pattern, Stop hardware, Hard Neutral/Escape, hiding the tab, or connection loss stops playback. Native patterns never automatically restart; press Play again. Vector curve meters remain previews during native playback.

To upload, stop playback, expand Upload a Lua pattern, choose a `.lua` file and click Upload to empty slot. The device validates the script; upload never starts playback or replaces existing scripts. A failed upload can leave the formerly empty slot invalid/occupied. No delete/overwrite control is included. Files must be nonempty and at most 64 KB.

Switching output modes stops the current output and retains Vector settings. Returning to Vector requires reconnecting Wi-Fi and pressing Start output. Numeric/choice controls and the soft button are supported; native audio/display menu widgets are described but not reproduced. The pattern player is a basic companion to the main MFP workflow.

## Validation and limitations

MFP input, Bluetooth output, Wi-Fi dial scaling and basic pattern playback have been tested by the project owner on a ZC95. Automated tests cover curve interpolation, mapping, saved settings, transport filtering, output cancellation, dial following, pattern controls and empty-slot uploads. They do not measure electrical output or certify every firmware/pattern combination. Browser and device responsiveness still matter.

Run automated checks with `python -m unittest discover -s tests` and the Node scripts in `tests/`. `PREVIEW_3D.html` opens a read-only curve visualisation without connecting hardware.

## Project

[Source and releases](https://github.com/Nephet2/Vector-zc95-live) · [ZC95 hardware/firmware](https://github.com/CrashOverride85/zc95)

This is an independent community controller. See [LICENSE](LICENSE) for licensing and attribution.

## Rebuild the Windows executable

On 64-bit Windows, install pyinstaller==6.22.3 in a Python build environment and run `python build_windows.py`. The portable app is created in windows-dist/Vector-ZC95. Build tools are developer dependencies only. Runtime files and the Python licence are included. Run `Vector-ZC95.exe --self-test` to validate the runtime/assets without a browser, listener or output.
