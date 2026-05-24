"""AI Pro tab — voice + whisper + smart logcat + diagnose + APK explain.

NOTE: The tab's local `_ai_call` helper from the source file conflicts with
MegaADB's own `_ai_call`. Renamed here to `_aip_call` to avoid the clash.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.request
import wave
import zipfile
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    ADB_PATH,
    BG, BG3, ENTRY_BG, BLUE, GREEN, RED, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class AiProTabMixin(TabMixinBase):
    """Adds the '🧠 AI Pro' tab to MegaADB."""

    def _tab_ai_pro(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🧠 AI Pro")

        tk.Label(frame, text="🧠 AI Pro — Voice / Smart Logcat / Diagnose / APK Explain",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Uses K3 AI key from Settings. Voice needs 'whisper' + 'pyaudio' (optional).",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        vc = tk.Frame(frame, bg=BG3, pady=4); vc.pack(fill="x", padx=10, pady=4)
        tk.Label(vc, text="🎤 Voice Control:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(vc, "🎙 Record & Transcribe",
                  lambda: self._ai_voice_record(), "G.TButton").pack(side="left", padx=2)
        self._btn(vc, "🔊 Speak Last Reply (TTS)",
                  lambda: self._ai_tts_last(), "P.TButton").pack(side="left", padx=2)
        self._btn(vc, "📦 Install Voice Deps",
                  lambda: self._ai_voice_install(), "Y.TButton").pack(side="left", padx=2)

        sl = tk.Frame(frame, bg=BG3, pady=4); sl.pack(fill="x", padx=10, pady=4)
        tk.Label(sl, text="📜 Smart Logcat:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(sl, "📜 Capture 200 lines",
                  lambda: self._ai_logcat_capture(), "B.TButton").pack(side="left", padx=2)
        self._btn(sl, "🧠 AI Summarize",
                  lambda: self._ai_logcat_summarize(), "G.TButton").pack(side="left", padx=2)
        self._btn(sl, "🔎 AI Find Errors",
                  lambda: self._ai_logcat_find_errors(), "R.TButton").pack(side="left", padx=2)

        sd = tk.Frame(frame, bg=BG3, pady=4); sd.pack(fill="x", padx=10, pady=4)
        tk.Label(sd, text="🩺 Diagnose:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self.ai_symptom = tk.StringVar(value="Phone heating up and battery draining fast")
        tk.Entry(sd, textvariable=self.ai_symptom, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50).pack(side="left", padx=4, fill="x", expand=True)
        self._btn(sd, "🩺 AI Diagnose",
                  lambda: self._ai_diagnose(), "G.TButton").pack(side="left", padx=2)

        ax = tk.Frame(frame, bg=BG3, pady=4); ax.pack(fill="x", padx=10, pady=4)
        tk.Label(ax, text="📦 APK Explain:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ax, "📦 Pick APK & Explain",
                  lambda: self._ai_apk_explain(), "G.TButton").pack(side="left", padx=2)
        self._btn(ax, "📱 Explain Installed Pkg",
                  lambda: self._ai_pkg_explain(), "B.TButton").pack(side="left", padx=2)

        lf, self.ai_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _aip_call(self, system, user, max_tokens=800):
        """Call K3 AI (Claude). Returns text or error string.

        Renamed from `_ai_call` to avoid collision with MegaADB's existing
        multi-provider _ai_call which has a different signature.
        """
        api_key = None
        for attr in ("k3_api_key","ai_api_key","_api_key","k3_key"):
            if hasattr(self, attr):
                v = getattr(self, attr)
                if isinstance(v, tk.StringVar): v = v.get()
                if v: api_key = v; break
        if not api_key:
            try:
                pf = os.path.join(_project_root(), ".megaadb_prefs")
                if os.path.exists(pf):
                    with open(pf, encoding="utf-8") as f: p = json.load(f)
                    api_key = p.get("k3_api_key") or p.get("api_key")
            except Exception: pass
        if not api_key:
            return "❌ No AI API key found. Set it in Settings or K3 AI tab."
        try:
            req = urllib.request.Request("https://api.anthropic.com/v1/messages",
                data=json.dumps({
                    "model":"claude-3-5-sonnet-20241022",
                    "max_tokens":max_tokens,
                    "system":system,
                    "messages":[{"role":"user","content":user}],
                }).encode("utf-8"),
                headers={
                    "x-api-key":api_key,
                    "anthropic-version":"2023-06-01",
                    "content-type":"application/json",
                })
            with urllib.request.urlopen(req, timeout=60) as r:
                resp = json.loads(r.read().decode("utf-8"))
            blocks = resp.get("content",[])
            return "".join(b.get("text","") for b in blocks if b.get("type")=="text")
        except Exception as e:
            return f"❌ AI error: {e}"

    def _ai_voice_record(self):
        def _do():
            self._start_prog()
            try:
                import pyaudio  # noqa
            except ImportError:
                self._log(self.ai_log, "❌ pyaudio not installed. Click 'Install Voice Deps'.\n", RED)
                self._stop_prog(); return
            try:
                import pyaudio
                self._log(self.ai_log, "🎙 Recording 5s... speak now!\n", BLUE)
                p = pyaudio.PyAudio()
                stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000,
                                input=True, frames_per_buffer=1024)
                frames = []
                for _ in range(0, int(16000/1024*5)):
                    frames.append(stream.read(1024))
                stream.stop_stream(); stream.close(); p.terminate()
                tmp = os.path.join(_project_root(), "_voice.wav")
                wf = wave.open(tmp,"wb"); wf.setnchannels(1); wf.setsampwidth(2)
                wf.setframerate(16000); wf.writeframes(b"".join(frames)); wf.close()
                self._log(self.ai_log, "🧠 Transcribing with whisper...\n", BLUE)
                try:
                    import whisper
                    m = whisper.load_model("base")
                    r = m.transcribe(tmp)
                    text = r["text"].strip()
                    self._log(self.ai_log, f"📝 You said: {text}\n", GREEN)
                    self._ai_last_user = text
                    reply = self._aip_call("You convert voice commands to ADB commands. Return ONLY the adb command, no explanation.", text, 200)
                    self._log(self.ai_log, f"🤖 Suggested: {reply}\n", BLUE)
                    self._ai_last_reply = reply
                except ImportError:
                    self._log(self.ai_log, "❌ whisper not installed. Click 'Install Voice Deps'.\n", RED)
            except Exception as e:
                self._log(self.ai_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_tts_last(self):
        text = getattr(self, "_ai_last_reply", "") or "Nothing to speak yet."
        def _do():
            try:
                if sys.platform == "win32":
                    import pyttsx3
                    e = pyttsx3.init(); e.say(text); e.runAndWait()
                elif sys.platform == "darwin":
                    subprocess.Popen(["say", text])
                else:
                    subprocess.Popen(["espeak", text])
            except Exception as ex:
                self._log(self.ai_log, f"❌ TTS: {ex}\n  (install: pip install pyttsx3, or apt install espeak)\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _ai_voice_install(self):
        guide = """📦 Voice Dependencies Install
═════════════════════════════════

For 🎙 voice recording + transcription:

  pip install openai-whisper pyaudio pyttsx3

If pyaudio fails on Linux:
  sudo apt install portaudio19-dev python3-pyaudio

For TTS (text-to-speech):
  Linux:    sudo apt install espeak
  macOS:    built-in 'say'
  Windows:  pip install pyttsx3 (uses SAPI5)

For Whisper GPU acceleration:
  pip install openai-whisper torch torchaudio

Models auto-downloaded on first use (~150MB for 'base').
"""
        self._show_popup("📦 Voice Install Guide", guide)

    def _ai_logcat_capture(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_LOGS"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._start_prog()
            self._log(self.ai_log, "📜 Capturing 200 lines...\n", BLUE)
            self._adb(["logcat","-c"], timeout=5)
            time.sleep(2)
            out, _, _ = self._adb(["logcat","-d","-t","200"], timeout=15)
            self._ai_last_logcat = out
            self._log(self.ai_log, f"✅ Captured {len(out.splitlines())} lines\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_logcat_summarize(self):
        log = getattr(self, "_ai_last_logcat", "")
        if not log:
            messagebox.showinfo("📜","Click 'Capture 200 lines' first."); return
        def _do():
            self._start_prog()
            self._log(self.ai_log, "🧠 Asking AI to summarize...\n", BLUE)
            reply = self._aip_call(
                "You are an Android log analyst. Summarize this logcat in 5 bullets, highlighting issues.",
                log[:8000], 600)
            self._log(self.ai_log, f"\n━━━ AI Summary ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_logcat_find_errors(self):
        log = getattr(self, "_ai_last_logcat", "")
        if not log:
            messagebox.showinfo("📜","Click 'Capture 200 lines' first."); return
        def _do():
            self._start_prog()
            self._log(self.ai_log, "🔎 AI hunting for errors...\n", BLUE)
            reply = self._aip_call(
                "You are an Android crash analyst. Find errors/warnings, group them, and suggest fixes.",
                log[:8000], 800)
            self._log(self.ai_log, f"\n━━━ Errors ━━━\n{reply}\n", RED)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_diagnose(self):
        sym = self.ai_symptom.get().strip()
        if not sym: return
        def _do():
            self._start_prog()
            facts = []
            for label, args in (("model",["shell","getprop","ro.product.model"]),
                                 ("android",["shell","getprop","ro.build.version.release"]),
                                 ("battery",["shell","dumpsys","battery"])):
                o,_,_ = self._adb(args, timeout=10)
                facts.append(f"--- {label} ---\n{o[:500]}")
            self._log(self.ai_log, f"🩺 Diagnosing: {sym}\n", BLUE)
            reply = self._aip_call(
                "You are an Android phone repair expert. Given device facts + symptoms, suggest top 3 causes and fixes.",
                f"Symptom: {sym}\n\nDevice info:\n" + "\n".join(facts), 800)
            self._log(self.ai_log, f"\n━━━ Diagnosis ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_apk_explain(self):
        f = filedialog.askopenfilename(filetypes=[("APK","*.apk")])
        if not f: return
        def _do():
            self._start_prog()
            self._log(self.ai_log, f"📦 Analyzing {os.path.basename(f)}...\n", BLUE)
            info = []
            try:
                r = subprocess.run([ADB_PATH,"shell","aapt","dump","badging",f], capture_output=True, text=True, timeout=20)
                info.append(r.stdout[:2000])
            except Exception: pass
            try:
                with zipfile.ZipFile(f) as z:
                    names = z.namelist()
                    info.append("Files: " + ", ".join(names[:30]) + ("..." if len(names)>30 else ""))
            except Exception: pass
            reply = self._aip_call(
                "You are an APK reverse-engineer. Summarize what this app does, risk level, suspicious permissions.",
                f"APK: {os.path.basename(f)}\n\nMetadata:\n" + "\n".join(info), 800)
            self._log(self.ai_log, f"\n━━━ APK Explain ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ai_pkg_explain(self):
        pkg = simpledialog.askstring("Package","Package name on device:", parent=self.root,
                                      initialvalue="com.android.calculator2")
        if not pkg: return
        def _do():
            self._start_prog()
            o1,_,_ = self._adb(["shell","dumpsys","package",pkg], timeout=30)
            self._log(self.ai_log, f"📱 Analyzing {pkg}...\n", BLUE)
            reply = self._aip_call(
                "Summarize this Android app: purpose, permissions risk, components.",
                o1[:6000], 600)
            self._log(self.ai_log, f"\n━━━ {pkg} ━━━\n{reply}\n", GREEN)
            self._ai_last_reply = reply
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
