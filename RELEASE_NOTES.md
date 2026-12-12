# v0.9.7 - Shared Volume, Harmony, Symphony mixes, Primary / Secondary mixer and lag

- **Harmony with Channel 1** replaces the two Follow Channel 1 boxes on Channels 2-4: Unison, Warm Interval, Bright Counterpoint, Deep Undertow, Half-time, Contrary Motion, Tidal Swell and Echo, as true pulse-rate ratios inside Channel 1's range. Old Follow settings load as Unison.
- **Symphony mix** panel: Balanced Classic, Contrary Motion, Call & Response, Anchored Groove, Velvet Drift, Kinetic Pulse, and the new **Travelling Wave**, which chains each channel's power to the one before it 300 ms later.

- A shared **Volume** panel generates one intensity for every channel, like Vector's volume: Ramp / speed ratio, Rest level, Rest after, Fall time (eases down along an S-curve), Return ramp and Reversal window, with a live level meter. Each channel's curve decides where the Volume goes (the part alpha and beta play in ReStim), and the ZC95 dials scale the result.
- Fresh installs start with **100% Volume on every channel** and tested pulse settings; strength is set on the ZC95 dials. README and the page list recommended settings.
- Look-ahead smoothing sliders now run up to twice the look-ahead delay (their real limit) and grey out when the buffer is off. Smoothing also applies when Ramp is the Primary with Speed mixed in (it was skipped).
- **Volume** is a Primary/Secondary source. New installs and the **Use Volume on all channels** button set every channel's power to follow it. Existing settings keep their power settings.

- Each channel's power, pulse repetition and pulse width now follow a **Primary** source mixed with a **Secondary** source, each with **Invert**, plus **Mix %** and **Lag ms** (0-2000). A live summary shows the mix, for example "70% Position / 30% Speed · +60 ms".
- Sources: Fixed, Speed, Ramp (Vector rolling speed) and Position from the MFP script, or an earlier channel's same setting (Channel 2 follows Channel 1, never backwards).
- Channel 2 following Channel 1's power with a lag makes a sensation travel from one electrode pair to the next.
- The Ready to start checklist has a **Settings saved** line; a value that is out of range is outlined in red and named, instead of Start quietly waiting.
- The incoming-axis list keeps a fixed width, so the page no longer jumps as ages count up.
- Replaces the Response dropdown and Speed mix. Existing settings convert automatically with the same output: every old Response mode is a Primary/Secondary pair.

# v0.9.6 - Clearer start flow

- A **Ready to start** checklist in the ZC95 panel shows, live, what is still needed: Hard Neutral off, MFP sending movement, a channel enabled, ZC95 connected and (Bluetooth) Scale mode confirmed.
- Start output stays greyed out until the checklist is complete and its label says what it is waiting for, instead of reporting "Start blocked" after a click.
- A red banner shows while Hard Neutral is on, says whether the Escape key or the button turned it on, and has a **Release Hard Neutral** button. This replaces the old "Resume preview" button.
- A warning shows if any ZC95 dial is above zero before starting. It does not block Start.
- No change to output or safety behaviour: nothing starts automatically, the two-second ramp and every stop condition are unchanged.

# v0.9.5 - Live response markers

- Each response bar shows its undamped target as a full-height black line and its filtered command as a red half-marker. The red marker follows both damping and look-ahead smoothing.
- The Power Envelope bar compares power commands after the channel curve. Its heading still shows the live envelope.

# v0.9.4 - Power Envelope smoothing

- Each channel has an independent 0–10 second Look-ahead smoothing slider for Power Envelope. It smooths motion and rest transitions before applying the channel curve.
- The Power Envelope heading reports the live envelope. The power meter and gold marker still show the final command.
- Existing settings load with envelope smoothing off. A two-second look-ahead supports a centred window up to four seconds.

# v0.9.3 - Pulse look-ahead smoothing

- Independent 0–10 second smoothing sliders for Pulse Repetition and Pulse Width on each channel. Zero keeps the previous response and saved damping.
- Uses a centred window within the configured look-ahead. The full window is limited to twice that delay. Rest reduction and return ramp still apply, and channels set to follow Channel 1 copy its resulting texture.
- The web dashboard and console show the actual MultiFunPlayer endpoints.
- This trial is supplied as a Windows source build. Start it with `START_VECTOR_ZC95.bat` and an installed Python 3.10 or newer.

# v0.9.2 - Windows executable included

Download the Windows ZIP, choose Extract All, and double-click Vector-ZC95.exe. Python is bundled: no separate Python installation or terminal commands. Keep the _internal folder with the executable and leave the console window open while using the app.

Includes four-channel curves, 2D/3D feedback, Bluetooth/Wi-Fi output, MFP UDP/WebSocket/TCP input, the optional Lua pattern player and Steve's starter presets. Existing users can copy settings-zc95-v3.json beside the new executable before starting.

The bundled-runtime self-check and source regression checks pass. Hardware output behaviour is retained. This community build is not digitally signed. Source and batch/Python launchers remain available.

# v0.9.1 - Four-channel curves, Wi-Fi and starter presets

Vector ZC95 Live now supports four independently editable channel curves, with a live 2D overview and rotatable 3D ribbons. MFP-driven output works over Bluetooth or Wi-Fi; MFP input can use UDP, WebSocket or TCP.

- Smooth curves with draggable/editable points and reusable curve shapes.
- Per-channel power envelopes, damped pulse repetition/width, and optional Channel 1 texture following.
- Vector rolling-speed volume with a two-second look-ahead buffer.
- Wi-Fi output with corrected physical-dial scaling; the device Limit screen is expected.
- Stable connection controls and Bluetooth-only Scale confirmation.
- Optional native pattern player when no funscript is available, including device-supplied controls and Lua upload into empty slots.
- Steve's tested four-channel curves and settings included as the fresh-install starter preset.

Download the ZIP, extract it, and run START_VECTOR_ZC95.bat. Python 3.10+ and desktop Chrome/Edge are required; no pip dependencies. Existing users should close the old launcher and copy settings-zc95-v3.json into the new folder to retain their settings. New installs load starter-settings.json automatically.

The starter has all four channels enabled, with Channel 1/2 software maxima of 100%. Review the included background/maximum ranges and begin with physical dials at zero. The application starts stopped and requires an explicit Start or Play.

MFP-driven output, Wi-Fi dial scaling and basic native pattern playback have been tested on hardware by the project owner. Automated regression checks pass. The Lua player remains a basic optional feature; unsupported native audio/display widgets are not reproduced.
