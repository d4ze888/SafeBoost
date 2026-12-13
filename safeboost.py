import os, time, glob, re, shutil, ctypes, winreg, subprocess, webbrowser, threading
import tkinter as tk
import pynvml, psutil

class SafeBoost:
    def __init__(self, r):
        self.r = r
        self.r.title("SAFEBOOST")
        self.r.geometry("760x460")
        self.r.configure(bg="#000")
        self.r.resizable(False, False)

        pynvml.nvmlInit()
        self.h = pynvml.nvmlDeviceGetHandleByIndex(0)
        self.run, self.bst, self.ct, self.cv = True, set(), "N/A", "N/A"
        self.sp = self.get_steam()
        self.all_g = self.get_games(self.sp)
        self.flt = list(self.all_g)

        self.ui()
        self.upd_list()
        threading.Thread(target=self.loop, daemon=True).start()
        threading.Thread(target=self.cpu_loop, daemon=True).start()

    def ui(self):
        top = tk.Frame(self.r, bg="#000")
        top.pack(fill="x", padx=14, pady=(10, 6))
        tk.Label(top, text="SAFEBOOST // OS, STEAM & ENGINE OPTIMIZER", bg="#000", fg="#fff", font=("Consolas", 11, "bold")).pack(side="left")
        self.ram_l = tk.Label(top, text="RAM: ~10MB", bg="#000", fg="#777", font=("Consolas", 9))
        self.ram_l.pack(side="right")

        box = tk.Frame(self.r, bg="#000")
        box.pack(fill="x", padx=14, pady=4)
        for i in range(4): box.columnconfigure(i, weight=1)

        raw = pynvml.nvmlDeviceGetName(self.h)
        gn = (raw.decode() if isinstance(raw, bytes) else str(raw)).replace("NVIDIA GeForce ", "")
        self.gc = self.card(box, 0, f"GPU // {gn}")
        self.vc = self.card(box, 1, "VRAM")
        self.cc = self.card(box, 2, f"CPU // {psutil.cpu_count(False)}C/{psutil.cpu_count(True)}T")
        self.rc = self.card(box, 3, "SYSTEM RAM")

        bar = tk.Frame(self.r, bg="#000")
        bar.pack(fill="x", padx=14, pady=6)
        tk.Button(bar, text="DEEP CLEAN + OPTIMIZE OS / STEAM / ENGINES", bg="#fff", fg="#000", font=("Consolas", 9, "bold"),
                  relief="flat", cursor="hand2", pady=6, command=self.opt).pack(side="left", fill="x", expand=True, padx=(0, 6))
        tk.Button(bar, text="CLOSE STEAM", bg="#111", fg="#f44", font=("Consolas", 9, "bold"),
                  relief="flat", cursor="hand2", pady=6, padx=12, command=self.close_st).pack(side="right")

        body = tk.Frame(self.r, bg="#000")
        body.pack(fill="both", expand=True, padx=14, pady=2)

        lf = tk.Frame(body, bg="#0a0a0a", padx=6, pady=6, width=320, highlightbackground="#222", highlightthickness=1)
        lf.pack(side="left", fill="both", expand=True, padx=(0, 8))
        lf.pack_propagate(False)

        self.q = tk.StringVar()
        self.q.trace_add("write", lambda *a: self.upd_list())
        tk.Entry(lf, textvariable=self.q, bg="#141414", fg="#fff", insertbackground="#fff", font=("Consolas", 9), relief="flat").pack(fill="x", ipady=4, pady=(0, 6))

        sb = tk.Scrollbar(lf)
        sb.pack(side="right", fill="y")
        self.lb = tk.Listbox(lf, bg="#0a0a0a", fg="#ccc", selectbackground="#fff", selectforeground="#000",
                             font=("Consolas", 9), bd=0, highlightthickness=0, yscrollcommand=sb.set)
        self.lb.pack(side="left", fill="both", expand=True)
        self.lb.bind("<<ListboxSelect>>", self.sel_g)
        self.lb.bind("<Double-Button-1>", lambda e: self.launch())
        sb.config(command=self.lb.yview)

        rf = tk.Frame(body, bg="#0a0a0a", padx=12, pady=12, width=400, highlightbackground="#222", highlightthickness=1)
        rf.pack(side="right", fill="both")
        rf.pack_propagate(False)

        self.gt = tk.Label(rf, text="SELECT TARGET", bg="#0a0a0a", fg="#fff", font=("Consolas", 12, "bold"), wraplength=370, justify="left")
        self.gt.pack(anchor="w")
        self.gm = tk.Label(rf, text="PROFILE: AUTO", bg="#0a0a0a", fg="#22c55e", font=("Consolas", 9))
        self.gm.pack(anchor="w", pady=(4, 12))

        txt = "ON LAUNCH:\n1. Purge dumps, logs & DX/Steam cache\n2. Trim RAM & disable GameDVR\n3. Patch UE4/5 & Source 2 (VAC-Safe)\n4. Set CPU High Priority"
        tk.Label(rf, text=txt, bg="#0a0a0a", fg="#777", font=("Consolas", 9), justify="left").pack(anchor="w")

        tk.Button(rf, text="OPTIMIZE & LAUNCH TARGET", bg="#22c55e", fg="#000", font=("Consolas", 10, "bold"),
                  relief="flat", cursor="hand2", pady=10, command=self.launch).pack(fill="x", side="bottom")

        self.st = tk.Label(self.r, text=f"READY // INDEXED: {len(self.all_g)} GAMES", bg="#000", fg="#666", font=("Consolas", 9))
        self.st.pack(anchor="w", padx=14, pady=(4, 8))

    def card(self, p, col, t):
        f = tk.Frame(p, bg="#0a0a0a", padx=8, pady=6, highlightbackground="#222", highlightthickness=1)
        f.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 3, 0 if col == 3 else 3))
        tk.Label(f, text=t, bg="#0a0a0a", fg="#666", font=("Consolas", 8, "bold")).pack(anchor="w")
        v = tk.Label(f, text="...", bg="#0a0a0a", fg="#fff", font=("Consolas", 10, "bold"))
        v.pack(anchor="w", pady=(2, 0))
        s = tk.Label(f, text="...", bg="#0a0a0a", fg="#777", font=("Consolas", 8))
        s.pack(anchor="w")
        return v, s

    def upd_list(self):
        s = self.q.get().strip().lower()
        self.flt = [g for g in self.all_g if s in g[1].lower()]
        self.lb.delete(0, tk.END)
        for _, n in self.flt: self.lb.insert(tk.END, f" {n}")
        if self.flt:
            self.lb.selection_set(0)
            self.sel_g(None)
    def sel_g(self, e):
        s = self.lb.curselection()
        if not s or not self.flt: return
        aid, gn = self.flt[s[0]]
        self.gt.config(text=gn.upper())
        self.gm.config(text=f"ID: {aid} // {'SOURCE 2 + VAC-SAFE' if aid == '730' else 'SYSTEM + ENGINE BOOST'}")

    def clean_junk(self):
        freed = 0
        dirs = [os.environ.get("TEMP", ""), os.path.join(os.environ.get("LOCALAPPDATA", ""), "CrashDumps"),
                os.path.join(os.environ.get("LOCALAPPDATA", ""), "NVIDIA", "DXCache"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "D3DSCache")]
        if self.sp:
            dirs += [os.path.join(self.sp, x) for x in ("logs", "dumps", r"config\htmlcache", r"appcache\httpcache")]
        for d in dirs:
            if d and os.path.isdir(d):
                for it in os.listdir(d):
                    p = os.path.join(d, it)
                    try:
                        if os.path.isfile(p): sz = os.path.getsize(p); os.remove(p); freed += sz
                        elif os.path.isdir(p): shutil.rmtree(p, ignore_errors=True)
                    except: pass
        return round(freed / 1048576, 1)

    def opt(self):
        subprocess.run(["powercfg", "/setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"], stdout=-3, stderr=-3)
        try:
            k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"System\GameConfigStore")
            winreg.SetValueEx(k, "GameDVR_Enabled", 0, winreg.REG_DWORD, 0); winreg.CloseKey(k)
        except: pass

        d_mb = self.clean_junk()
        tg = {"chrome.exe", "msedge.exe", "opera.exe", "yandex.exe", "discord.exe", "steamwebhelper.exe"}
        ps, k32 = ctypes.WinDLL('psapi.dll'), ctypes.WinDLL('kernel32.dll')
        fr, pid = 0, os.getpid()
        for p in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                if (p.info['name'] or "").lower() in tg or p.info['pid'] == pid:
                    b = p.info['memory_info'].rss // 1048576
                    h = k32.OpenProcess(0x0500, False, p.info['pid'])
                    if h:
                        ps.EmptyWorkingSet(h); k32.CloseHandle(h)
                        fr += max(0, b - p.memory_info().rss // 1048576)
            except: pass

        vr = int(pynvml.nvmlDeviceGetMemoryInfo(self.h).total // 1048576)
        cnt = self.patch(vr)
        self.st.config(text=f"[OK] RAM: -{fr}MB // JUNK: -{d_mb}MB // ENGINES: {cnt} // VAC-SAFE", fg="#22c55e")

    def close_st(self):
        k, fr = 0, 0
        for p in psutil.process_iter(['name', 'memory_info']):
            try:
                if (p.info['name'] or "").lower() in {"steam.exe", "steamwebhelper.exe", "steamservice.exe", "gameoverlayui.exe"}:
                    fr += p.info['memory_info'].rss // 1048576; p.kill(); k += 1
            except: pass
        self.st.config(text=f"[CLOSED] STEAM PROCS: {k} // FREED: ~{fr}MB", fg="#f44")

    def patch(self, vr):
        cnt = 0
        ue = "\n[/Script/Engine.RendererSettings]\nr.MotionBlurQuality=0\nr.DepthOfFieldQuality=0\nr.BloomQuality=0\nr.Fog=0\n"
        if vr <= 4500: ue += "r.Streaming.PoolSize=1500\nr.ScreenPercentage=85\n"
        for ini in glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "*", "Saved", "Config", "Windows*", "Engine.ini")):
            try:
                with open(ini, "r", encoding="utf-8", errors="ignore") as f: d = f.read()
                if "SafeBoost" not in d:
                    with open(ini, "a", encoding="utf-8") as f: f.write("\n; SafeBoost\n" + ue)
                cnt += 1
            except: pass
        if self.sp:
            ud = os.path.join(self.sp, "userdata")
            w, h, s = ("800", "600", "1") if vr <= 2048 else (("1024", "768", "1") if vr <= 4500 else ("1280", "960", "0"))
            cs = f'"video.cfg"\n{{\n\t"setting.defaultres"\t"{w}"\n\t"setting.defaultresheight"\t"{h}"\n\t"setting.fullscreen"\t"1"\n\t"setting.mat_vsync"\t"0"\n\t"setting.msaa_quality"\t"0"\n\t"setting.csm_quality_level"\t"0"\n\t"setting.mat_texture_streaming"\t"{s}"\n\t"setting.shaderquality"\t"0"\n}}\n'
            if os.path.exists(ud):
                for uid in os.listdir(ud):
                    d = os.path.join(ud, uid, "730", "local", "cfg")
                    if os.path.isdir(d):
                        with open(os.path.join(d, "cs2_video_safeboost.cfg"), "w", encoding="utf-8") as f: f.write(cs)
                        cnt += 1
        return cnt

    def launch(self):
        s = self.lb.curselection()
        if not s or not self.flt: return
        self.opt()
        aid, gn = self.flt[s[0]]
        webbrowser.open(f"steam://rungameid/{aid}{'//+exec%20cs2_video_safeboost.cfg' if aid == '730' else ''}")
        self.st.config(text=f"[LAUNCHING] {gn.upper()} // CLEANED + HIGH PRIORITY ARMED", fg="#fff")

    def get_steam(self):
        try:
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            p = os.path.normpath(winreg.QueryValueEx(k, "SteamPath")[0]); winreg.CloseKey(k); return p
        except: return None

    def get_games(self, sp):
        if not sp: return []
        libs = {os.path.normpath(sp).lower(): os.path.normpath(sp)}
        vdf = os.path.join(sp, "steamapps", "libraryfolders.vdf")
        if os.path.exists(vdf):
            with open(vdf, "r", encoding="utf-8", errors="ignore") as f:
                for rp in re.findall(r'"path"\s+"([^"]+)"', f.read()):
                    np = os.path.normpath(rp.replace("\\\\", "\\")); libs[np.lower()] = np
        res, seen = [], set()
        for fld in libs.values():
            for acf in glob.glob(os.path.join(fld, "steamapps", "appmanifest_*.acf")):
                try:
                    with open(acf, "r", encoding="utf-8", errors="ignore") as f: tx = f.read()
                    aid, nm = re.search(r'"appid"\s+"(\d+)"', tx), re.search(r'"name"\s+"([^"]+)"', tx)
                    if aid and nm and aid.group(1) not in seen:
                        gn = nm.group(1)
                        if not any(x in gn for x in ("Proton", "Redist", "Steamworks", "Runtime")):
                            seen.add(aid.group(1)); res.append((aid.group(1), gn))
                except: pass
        return sorted(res, key=lambda x: x[1])

    def cpu_loop(self):
        cmd = 'powershell -NoProfile -Command "$v=(Get-CimInstance Win32_Processor).CurrentVoltage; $t=(Get-CimInstance MSAcpi_ThermalZoneTemperature -Namespace root/wmi -ErrorAction SilentlyContinue | Select -First 1).CurrentTemperature; Write-Output ($v.ToString() + \'|\' + $t)"'
        while self.run:
            try:
                out = subprocess.check_output(cmd, creationflags=0x08000000, stderr=-3, timeout=3).decode().strip().split("|")
                if out[0].isdigit() and int(out[0]) > 0: self.cv = f"{int(out[0])/10:.2f}V"
                if len(out) > 1 and out[1].isdigit() and int(out[1]) > 0: self.ct = f"{int((int(out[1]) - 2732) / 10)}°C"
            except: pass
            time.sleep(5)

    def loop(self):
        me = psutil.Process(os.getpid())
        ign = {"chrome.exe", "msedge.exe", "opera.exe", "yandex.exe", "discord.exe", "code.exe", "explorer.exe", "svchost.exe", "python.exe", "safeboost.exe"}
        while self.run:
            try:
                for p in psutil.process_iter(['pid', 'name', 'memory_info']):
                    try:
                        nm, mb = (p.info['name'] or "").lower(), p.info['memory_info'].rss // 1048576
                        if nm.endswith(".exe") and nm not in ign and mb > 600 and p.info['pid'] not in self.bst:
                            p.nice(psutil.HIGH_PRIORITY_CLASS); self.bst.add(p.info['pid'])
                    except: pass
                t = pynvml.nvmlDeviceGetTemperature(self.h, 0)
                mem = pynvml.nvmlDeviceGetMemoryInfo(self.h)
                vu, vt = int(mem.used // 1048576), int(mem.total // 1048576)
                try: u = pynvml.nvmlDeviceGetUtilizationRates(self.h).gpu
                except: u = 0
                try: c = f"{pynvml.nvmlDeviceGetClockInfo(self.h, 0)}MHz"
                except: c = "N/A"
                try: w = f"{pynvml.nvmlDeviceGetPowerUsage(self.h)/1000:.1f}W"
                except: w = "N/A"
                cp, vm = psutil.cpu_percent(), psutil.virtual_memory()
                cf = int(psutil.cpu_freq().current) if psutil.cpu_freq() else 0
                ru, rt = round(vm.used / 1073741824, 1), round(vm.total / 1073741824, 1)
                mr = me.memory_info().rss // 1048576
                tc = "#f44" if t >= 80 else ("#eb0" if t >= 72 else "#22c55e")
                self.r.after(0, lambda: (
                    self.gc[0].config(text=f"{t}°C | {u}%", fg=tc), self.gc[1].config(text=f"{c} | {w}"),
                    self.vc[0].config(text=f"{vu}/{vt}MB"), self.vc[1].config(text=f"FREE: {vt - vu}MB"),
                    self.cc[0].config(text=f"{cp}% | {self.ct}"), self.cc[1].config(text=f"{cf}MHz | {self.cv}"),
                    self.rc[0].config(text=f"{ru}/{rt}GB"), self.rc[1].config(text=f"FREE: {round(rt - ru, 1)}GB"),
                    self.ram_l.config(text=f"RAM: {mr}MB")
                ))
            except: pass
            time.sleep(1.5)

    def close(self):
        self.run = False
        try: pynvml.nvmlShutdown()
        except: pass
        self.r.destroy()

if __name__ == "__main__":
    r = tk.Tk()
    a = SafeBoost(r)
    r.protocol("WM_DELETE_WINDOW", a.close)
    r.mainloop()
