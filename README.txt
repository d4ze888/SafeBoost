# SafeBoost // Ultra-Light OS, Steam & Engine Optimizer (< 15 MB RAM)

<img src="preview.png" alt="SafeBoost Interface" width="760">

**SafeBoost** is a lightweight, open-source Windows utility and game launcher built in Python. Designed to eliminate micro-stutters, protect GPU longevity, and optimize game engines (Unreal Engine 4/5 & Source 2) **without modifying protected game files or triggering anti-cheat bans (100% VAC / FACEIT Safe)**.

---

### Key Features

* **Ultra-Light Footprint (~10–15 MB RAM):** Uses native Windows APIs (`ctypes`, `psapi.dll`, `ntdll.dll`) and self-trims its own working set so it never steals resources from games.
* **0.5ms Kernel Timer & SMT Core Isolation:** Sets Windows timer resolution to `0.5ms` (`NtSetTimerResolution`), unlocks *Ultimate Performance* power plan, and pins game processes to physical CPU cores (`cpu_affinity`) to eliminate frame-time spikes.
* **Deep Safe Junk Cleaner:** Purges crash dumps, old logs, Steam `htmlcache`, and `DXCache` shader remnants on launch without touching game binaries.
* **VAC-Safe Engine Configurator:** Automatically detects Steam `userdata` and Unreal Engine `Engine.ini` files to apply hardware-tailored rendering presets based on your GPU's VRAM.
* **Real-Time Hardware X-Ray & Thermal Guard:** Monitors GPU/CPU temps, clocks, power draw, and VRAM allocation via `NVML`.

---

### Quick Start

**Option 1: Standalone Executable (No Python required)**
1. Go to the **Releases** section on the right.
2. Download `SafeBoost.exe` and run it (recommended: *Run as Administrator* for full CPU affinity & priority control).

**Option 2: Run from Source**
```bash
pip install -r requirements.txt
python safeboost.py
```

---

### Disclaimer
SafeBoost operates strictly via official NVIDIA Management Library (`NVML`) and standard Windows API calls. Zero DLL injection or binary patching.
