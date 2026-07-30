# Snake Game (Kivy)

A simple Snake game with:
- Keyboard arrow key controls
- On-screen arrow buttons (touch/click) — works great on mobile
- Random-colored food each time it spawns
- Score tracking + Restart button

## Run on your computer (test first)

```bash
pip install kivy
python main.py
```

Use the arrow keys, or click the ▲ ▼ ◀ ▶ buttons on screen.

## Build an Android APK with Buildozer

Buildozer works on **Linux** (native or WSL). It will not build APKs directly on Windows/Mac — use WSL2 or a Linux VM/Docker for those.

1. Install buildozer:
   ```bash
   pip install buildozer cython
   sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
   ```

2. Make sure `main.py` and `buildozer.spec` (already provided in this folder) are in the same directory.

3. Build the debug APK:
   ```bash
   buildozer -v android debug
   ```
   First build downloads the Android SDK/NDK, so it can take a while.

4. Your APK will appear in the `bin/` folder, e.g. `bin/snakegame-1.0-arm64-v8a-debug.apk`.

5. Install on a connected device:
   ```bash
   buildozer android deploy run
   ```

## Notes
- Grid/cell size and snake speed can be tweaked at the top of `main.py`:
  `GRID_SIZE` (pixel size of each cell) and `MOVE_INTERVAL` (seconds per move — lower = faster).
- Food color is randomized on every spawn using `random.uniform(0.3, 1)` per RGB channel, so it's always a bright, visible color on the dark background.
