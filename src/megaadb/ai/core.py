"""Shared AI infrastructure mixin used by every AI-driven MegaADB tab.

Provides:
  • AI_PROVIDERS class attr (~10 providers: Claude / OpenAI / Gemini /
    Groq / DeepSeek / Mistral / Cohere / OpenRouter / Ollama-Custom)
  • Key persistence (_ai_key_file_for / _load_ai_key / _save_ai_key /
    _mask_key)
  • Multi-provider streaming call (_ai_call)
  • Auto error fixer (ai_auto_fix_error / _show_ai_fix_popup /
    _adb_with_ai)
  • Agent Mode tools (AI_TOOLS, AI_DANGEROUS_TOOLS, _ai_execute_tool,
    _ai_agent_run)
  • Extended tool access (AI_TOOLS_EXTENDED, _ai_execute_extended_tool)
  • Device context for prompts (_ai_device_context)
  • Connectivity check (_check_ai_connectivity)

Pulled out of main MegaADB in Phase 2C.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
import urllib.parse
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_PATH,
    BG, BG2, BG3, PANEL,
    BLUE, GREEN, ORANGE, PURPLE, RED, SUBTEXT, SUCCESS, TEXT, WARNING, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class AiCoreMixin:
    """Mixin providing the multi-provider AI infrastructure."""

    AI_PROVIDERS = {
        "Claude (Anthropic)": {
            "url":        "https://api.anthropic.com/v1/messages",
            "key_prefix": "sk-ant-",
            "key_hint":   "sk-ant-api03-...",
            "key_url":    "https://console.anthropic.com",
            "model":      "claude-sonnet-4-20250514",
            "format":     "anthropic",
        },
        "GPT-4o (OpenAI)": {
            "url":        "https://api.openai.com/v1/chat/completions",
            "key_prefix": "sk-",
            "key_hint":   "sk-proj-...",
            "key_url":    "https://platform.openai.com/api-keys",
            "model":      "gpt-4o",
            "format":     "openai",
        },
        "GPT-4o Mini (OpenAI)": {
            "url":        "https://api.openai.com/v1/chat/completions",
            "key_prefix": "sk-",
            "key_hint":   "sk-proj-...",
            "key_url":    "https://platform.openai.com/api-keys",
            "model":      "gpt-4o-mini",
            "format":     "openai",
        },
        "Gemini 2.0 Flash (Google)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-2.0-flash",
            "format":     "gemini",
        },
        "Gemini 1.5 Pro (Google)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-1.5-pro",
            "format":     "gemini",
        },
        "Gemini 1.5 Flash (Google)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-1.5-flash",
            "format":     "gemini",
        },
        "Gemini Pro (OpenAI-compat)": {
            "url":        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
            "key_prefix": "AIza",
            "key_hint":   "AIzaSy...",
            "key_url":    "https://aistudio.google.com/apikey",
            "model":      "gemini-1.5-flash",
            "format":     "openai",
        },
        "Llama3 70B (Groq - FREE)": {
            "url":        "https://api.groq.com/openai/v1/chat/completions",
            "key_prefix": "gsk_",
            "key_hint":   "gsk_...",
            "key_url":    "https://console.groq.com/keys",
            "model":      "llama3-70b-8192",
            "format":     "openai",
        },
        "Llama3.3 70B (Groq - FREE)": {
            "url":        "https://api.groq.com/openai/v1/chat/completions",
            "key_prefix": "gsk_",
            "key_hint":   "gsk_...",
            "key_url":    "https://console.groq.com/keys",
            "model":      "llama-3.3-70b-versatile",
            "format":     "openai",
        },
        "Mixtral (Groq - FREE)": {
            "url":        "https://api.groq.com/openai/v1/chat/completions",
            "key_prefix": "gsk_",
            "key_hint":   "gsk_...",
            "key_url":    "https://console.groq.com/keys",
            "model":      "mixtral-8x7b-32768",
            "format":     "openai",
        },
        "DeepSeek Chat": {
            "url":        "https://api.deepseek.com/v1/chat/completions",
            "key_prefix": "sk-",
            "key_hint":   "sk-...",
            "key_url":    "https://platform.deepseek.com/api_keys",
            "model":      "deepseek-chat",
            "format":     "openai",
        },
        "Mistral Large": {
            "url":        "https://api.mistral.ai/v1/chat/completions",
            "key_prefix": "",
            "key_hint":   "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
            "key_url":    "https://console.mistral.ai/api-keys",
            "model":      "mistral-large-latest",
            "format":     "openai",
        },
        "Cohere Command": {
            "url":        "https://api.cohere.ai/v1/chat",
            "key_prefix": "",
            "key_hint":   "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
            "key_url":    "https://dashboard.cohere.com/api-keys",
            "model":      "command-r-plus",
            "format":     "cohere",
        },
        "Together AI": {
            "url":        "https://api.together.xyz/v1/chat/completions",
            "key_prefix": "",
            "key_hint":   "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
            "key_url":    "https://api.together.ai/settings/api-keys",
            "model":      "meta-llama/Llama-3-70b-chat-hf",
            "format":     "openai",
        },
        "OpenRouter (Any Model)": {
            "url":        "https://openrouter.ai/api/v1/chat/completions",
            "key_prefix": "sk-or-",
            "key_hint":   "sk-or-v1-...",
            "key_url":    "https://openrouter.ai/keys",
            "model":      "openai/gpt-4o",
            "format":     "openai",
        },
        "Custom / Local (Ollama etc.)": {
            "url":        "http://localhost:11434/v1/chat/completions",
            "key_prefix": "",
            "key_hint":   "ollama  (or any string)",
            "key_url":    "https://ollama.ai",
            "model":      "llama3",
            "format":     "openai",
        },
    }

    # ═══════════════════════════════════════════
    #  AI KEY MANAGEMENT  (per-provider)
    # ═══════════════════════════════════════════
    def _ai_key_file_for(self, provider):
        safe = provider.replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            f".megaadb_key_{safe}")

    def _load_ai_key(self, provider=None):
        p = provider or getattr(self, "ai_provider", "Claude (Anthropic)")
        f = self._ai_key_file_for(p)
        try:
            if os.path.exists(f):
                with open(f, encoding="utf-8") as fh:
                    return fh.read().strip()
        except Exception:
            pass
        return ""

    def _save_ai_key(self, key, provider=None):
        p = provider or self.ai_provider
        f = self._ai_key_file_for(p)
        try:
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(key.strip())
            self.ai_api_key = key.strip()
            return True
        except Exception:
            return False

    def _mask_key(self, key):
        if not key or len(key) < 8:
            return "Not set"
        return key[:6] + "•" * max(4, len(key) - 10) + key[-4:]

    # ═══════════════════════════════════════════
    #  AI API CALL  (multi-provider router)
    # ═══════════════════════════════════════════
    def _ai_call(self, messages, system_prompt=None, on_chunk=None, on_done=None, on_error=None):
        """Universal AI API caller supporting Anthropic, OpenAI-compat, Gemini formats."""

        def _do():
            if not self.ai_api_key:
                if on_error:
                    self.root.after(0, lambda: on_error(
                        "❌ API key not set!\nGo to 🤖 AI Assistant → provider select karein → key enter karein → Save Key."))
                return

            prov  = self.AI_PROVIDERS.get(self.ai_provider, self.AI_PROVIDERS["Claude (Anthropic)"])
            url   = self.ai_custom_url if self.ai_provider == "Custom / Local (Ollama etc.)" and self.ai_custom_url else prov["url"]
            model = self.ai_custom_model if self.ai_custom_model else prov["model"]
            fmt   = prov["format"]

            try:
                # ── Build payload per format ──────────────────
                if fmt == "anthropic":
                    payload = {"model": model, "max_tokens": 2048, "stream": False, "messages": messages}
                    if system_prompt:
                        payload["system"] = system_prompt
                    headers = {
                        "x-api-key": self.ai_api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    }

                elif fmt == "gemini":
                    # Gemini uses a completely different format
                    parts = []
                    if system_prompt:
                        parts.append({"text": f"[System]: {system_prompt}\n\n"})
                    for m in messages:
                        parts.append({"text": f"[{m['role'].title()}]: {m['content']}"})
                    payload = {"contents": [{"parts": parts}],
                               "generationConfig": {"maxOutputTokens": 2048}}
                    # Gemini key goes in URL query param
                    url = url + f"?key={self.ai_api_key}"
                    headers = {"content-type": "application/json"}

                elif fmt == "cohere":
                    # Cohere format
                    chat_history = []
                    for m in messages[:-1]:
                        role = "USER" if m["role"] == "user" else "CHATBOT"
                        chat_history.append({"role": role, "message": m["content"]})
                    last_msg = messages[-1]["content"] if messages else ""
                    payload = {
                        "model": model,
                        "message": last_msg,
                        "chat_history": chat_history,
                        "max_tokens": 2048,
                    }
                    if system_prompt:
                        payload["preamble"] = system_prompt
                    headers = {
                        "Authorization": f"Bearer {self.ai_api_key}",
                        "content-type": "application/json",
                    }
                else:
                    # OpenAI-compatible (OpenAI, Groq, DeepSeek, Mistral, OpenRouter, Together, Ollama)
                    oai_msgs = []
                    if system_prompt:
                        oai_msgs.append({"role": "system", "content": system_prompt})
                    oai_msgs.extend(messages)
                    payload = {"model": model, "max_tokens": 2048, "stream": False, "messages": oai_msgs}
                    headers = {
                        "Authorization": f"Bearer {self.ai_api_key}",
                        "content-type": "application/json",
                    }
                    # OpenRouter extra headers
                    if "openrouter.ai" in url:
                        headers["HTTP-Referer"] = "https://github.com/UGGAMER/MegaADB"
                        headers["X-Title"] = "MegaADB Explorer"

                # ── HTTP call ──────────────────────────────────
                data = json.dumps(payload).encode("utf-8")
                req  = urllib.request.Request(url, data=data, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=90) as resp:
                    body = json.loads(resp.read().decode("utf-8"))

                # ── Parse response per format ──────────────────
                if fmt == "anthropic":
                    full_text = body["content"][0]["text"]
                elif fmt == "gemini":
                    try:
                        full_text = body["candidates"][0]["content"]["parts"][0]["text"]
                    except (KeyError, IndexError):
                        # Try alternate Gemini response format
                        full_text = str(body.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "No response"))
                elif fmt == "cohere":
                    full_text = body.get("text", body.get("message", "No response"))
                else:
                    full_text = body["choices"][0]["message"]["content"]

                # ── Deliver result (with simulated typing) ──────
                if on_chunk:
                    words = full_text.split(" ")
                    for idx, word in enumerate(words):
                        chunk = word + (" " if idx < len(words) - 1 else "")
                        self.root.after(idx * 16, lambda c=chunk: on_chunk(c))
                    self.root.after(len(words) * 16 + 50,
                                    lambda: on_done(full_text) if on_done else None)
                else:
                    if on_done:
                        self.root.after(0, lambda: on_done(full_text))

            except urllib.error.HTTPError as e:
                raw = e.read().decode("utf-8")
                try:
                    msg = json.loads(raw).get("error", {})
                    msg = msg.get("message", raw) if isinstance(msg, dict) else str(msg)
                except Exception:
                    msg = raw[:300]
                code = e.code
                if on_error:
                    self.root.after(0, lambda m=msg, c=code: on_error(f"❌ API Error {c}: {m}"))
            except Exception as ex:
                if on_error:
                    self.root.after(0, lambda m=str(ex): on_error(f"❌ Error: {m}"))

        threading.Thread(target=_do, daemon=True).start()

    # ═══════════════════════════════════════════
    #  AUTO ERROR FIXER
    # ═══════════════════════════════════════════
    def ai_auto_fix_error(self, error_text, context="", callback=None):
        """Called when any ADB command fails — AI analyzes and suggests fix."""
        if not self.ai_api_key or not self.ai_auto_fix:
            return
        system = (
            "You are an expert Android ADB troubleshooter. "
            "When given an ADB error, respond with:\n"
            "1. 🔍 DIAGNOSIS: What went wrong (1 sentence)\n"
            "2. ✅ FIX: Exact command or step to fix it\n"
            "3. 💡 TIP: Prevention tip\n"
            "Be concise. Format clearly. Use emoji labels."
        )
        msg = f"ADB Error:\n{error_text}\n\nContext: {context or 'General ADB operation'}"
        def _done(text):
            if callback:
                callback(text)
            else:
                self._show_ai_fix_popup(error_text, text)
        self._ai_call([{"role": "user", "content": msg}],
                      system_prompt=system, on_done=_done,
                      on_error=lambda e: None)

    def _show_ai_fix_popup(self, error, fix):
        d = tk.Toplevel(self.root)
        d.title("🤖 AI Auto-Fix Suggestion")
        d.geometry("620x380")
        d.configure(bg=BG)
        d.attributes("-topmost", True)
        tk.Label(d, text="🤖 AI Auto-Fix", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,4))
        tk.Label(d, text="Error:", bg=BG, fg=RED, font=FONT_B).pack(anchor="w", padx=15)
        err_box = tk.Text(d, bg="#1a0a0a", fg=RED, font=("Consolas",8), height=3, relief="flat")
        err_box.pack(fill="x", padx=15, pady=(0,6))
        err_box.insert("1.0", error)
        err_box.configure(state="disabled")
        tk.Label(d, text="💡 AI Suggestion:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w", padx=15)
        fix_box = scrolledtext.ScrolledText(d, bg="#071a07", fg=SUCCESS, font=("Consolas",9), height=8, relief="flat")
        fix_box.pack(fill="both", expand=True, padx=15, pady=(0,8))
        fix_box.insert("1.0", fix)
        fix_box.configure(state="disabled")
        btn_row = tk.Frame(d, bg=BG)
        btn_row.pack(pady=(0,10))
        self._btn(btn_row, "📋 Copy Fix",
                  lambda: (self.root.clipboard_clear(), self.root.clipboard_append(fix)),
                  "G.TButton").pack(side="left", padx=5)
        self._btn(btn_row, "❌ Close", d.destroy, "R.TButton").pack(side="left", padx=5)

    # ═══════════════════════════════════════════
    #  _adb WITH AI AUTO-FIX WRAPPER
    # ═══════════════════════════════════════════
    def _adb_with_ai(self, args, timeout=60, device=None, context=""):
        out, err, rc = self._adb(args, timeout=timeout, device=device)
        if rc != 0 and err and self.ai_auto_fix and self.ai_api_key:
            bad = ["error", "failed", "exception", "denied", "not found", "offline", "unauthorized"]
            if any(k in err.lower() for k in bad):
                cmd_str = " ".join(str(a) for a in args)
                self.root.after(500, lambda: self.ai_auto_fix_error(
                    err.strip(), context=context or f"adb {cmd_str}"))
        return out, err, rc



    # ═══════════════════════════════════════════════════════
    #  AI AGENT MODE — AI khud ADB commands run kar sakta hai
    # ═══════════════════════════════════════════════════════

    AI_TOOLS = [
        {"name":"adb_command","description":"Run any ADB shell command on connected Android device.",
         "input_schema":{"type":"object","properties":{
             "command":{"type":"string","description":"adb shell command, e.g. getprop ro.product.model"},
             "description":{"type":"string","description":"What this command does"}},"required":["command","description"]}},
        {"name":"get_device_info","description":"Get full device info: model, Android, battery, storage, RAM.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"list_apps","description":"List installed apps. type: all/system/user",
         "input_schema":{"type":"object","properties":{"type":{"type":"string","enum":["all","system","user"]}},"required":["type"]}},
        {"name":"list_files","description":"List files at a device path.",
         "input_schema":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}},
        {"name":"get_battery_info","description":"Get battery level, health, temperature.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_network_info","description":"Get WiFi SSID, IP address, interfaces.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_logcat","description":"Get last N device log lines.",
         "input_schema":{"type":"object","properties":{
             "lines":{"type":"integer","description":"Max 100"},
             "filter":{"type":"string","description":"Optional tag filter"}},"required":["lines"]}},
        {"name":"take_screenshot","description":"Capture screenshot and save to Desktop.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"check_root","description":"Check if device is rooted, detect Magisk/SuperSU.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"wifi_adb_enable","description":"Enable ADB over WiFi (TCP/IP mode) on device.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_running_apps","description":"List currently running apps/processes.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"clear_app_cache","description":"Clear cache for a specific app.",
         "input_schema":{"type":"object","properties":{"package":{"type":"string"}},"required":["package"]}},
        {"name":"get_storage_info","description":"Get storage usage breakdown.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"set_brightness","description":"Set screen brightness 0-255.",
         "input_schema":{"type":"object","properties":{"value":{"type":"integer"}},"required":["value"]}},
        {"name":"reboot_device","description":"Reboot device. REQUIRES user confirmation.",
         "input_schema":{"type":"object","properties":{"mode":{"type":"string","enum":["normal","recovery","bootloader"]}},"required":["mode"]}},
        {"name":"install_apk","description":"Install APK. User selects file. REQUIRES confirmation.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"uninstall_app","description":"Uninstall app by package. REQUIRES confirmation.",
         "input_schema":{"type":"object","properties":{"package":{"type":"string"}},"required":["package"]}},
        {"name":"pull_file","description":"Download file from device to PC.",
         "input_schema":{"type":"object","properties":{"device_path":{"type":"string"}},"required":["device_path"]}},
    ]

    AI_DANGEROUS_TOOLS = {"reboot_device", "uninstall_app", "install_apk"}

    def _ai_execute_tool(self, tool_name, tool_input):
        """Execute AI agent tool call. Returns result string."""
        dev = self._dev()
        if not dev and tool_name not in {"get_device_info"}:
            return "❌ No device connected. Connect phone and click Scan first."

        if tool_name == "adb_command":
            cmd  = tool_input.get("command","")
            desc = tool_input.get("description", cmd)
            BLOCKED = ["rm -rf /","format","dd if=/dev/zero","mkfs","fdisk"]
            if any(b in cmd.lower() for b in BLOCKED):
                return f"❌ BLOCKED — dangerous command: {cmd}"
            if self.safe_mode.get():
                return f"🛡 Safe Mode ON — blocked: {cmd}"
            out, err, rc = self._adb(["shell", cmd], timeout=30)
            return f"✅ {desc}\n$ adb shell {cmd}\n{out or err or '(no output)'}"

        elif tool_name == "get_device_info":
            if not dev: return "❌ No device."
            props = [
                ("Model",    "getprop ro.product.model"),
                ("Brand",    "getprop ro.product.brand"),
                ("Android",  "getprop ro.build.version.release"),
                ("SDK",      "getprop ro.build.version.sdk"),
                ("CPU ABI",  "getprop ro.product.cpu.abi"),
                ("Build",    "getprop ro.build.display.id"),
                ("Storage",  "df /sdcard 2>/dev/null | tail -1"),
                ("RAM",      "cat /proc/meminfo | grep MemTotal"),
                ("Battery",  "dumpsys battery | grep -E 'level|health|temperature'"),
            ]
            lines = []
            for label, cmd in props:
                out, _, _ = self._adb(["shell", cmd], timeout=10)
                lines.append(f"  {label}: {out.strip()}")
            return "📱 Device Info:\n" + "\n".join(lines)

        elif tool_name == "list_apps":
            t    = tool_input.get("type","user")
            flag = {"all":"","system":"-s","user":"-3"}.get(t,"-3")
            out, _, _ = self._adb(["shell", f"pm list packages {flag}"], timeout=20)
            pkgs  = [l.replace("package:","").strip() for l in out.strip().split("\n") if l.strip()]
            count = len(pkgs)
            sample = "\n".join(pkgs[:25])
            extra  = f"\n  ...and {count-25} more" if count > 25 else ""
            return f"📦 {t.title()} Apps ({count}):\n{sample}{extra}"

        elif tool_name == "list_files":
            path = tool_input.get("path","/sdcard/")
            out, err, _ = self._adb(["shell", f"ls -la \'{path}\'"], timeout=15)
            return f"📁 {path}:\n{out or err}"

        elif tool_name == "get_battery_info":
            out, _, _ = self._adb(["shell","dumpsys battery"], timeout=10)
            return f"🔋 Battery:\n{out}"

        elif tool_name == "get_network_info":
            out1, _, _ = self._adb(["shell","dumpsys wifi | grep -E \'mWifiInfo|SSID|ipaddr\'"], timeout=10)
            out2, _, _ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"], timeout=8)
            out3, _, _ = self._adb(["shell","ip route"], timeout=8)
            return f"🌐 Network:\nSSID/Info: {out1.strip()}\nIP: {out2.strip()}\nRoutes: {out3.strip()}"

        elif tool_name == "get_logcat":
            n    = min(int(tool_input.get("lines",50)), 100)
            filt = tool_input.get("filter","")
            cmd  = f"logcat -d -t {n}" + (f" {filt}:V *:S" if filt else "")
            out, _, _ = self._adb(["shell", cmd], timeout=20)
            return f"📜 Logcat (last {n}):\n{out}"

        elif tool_name == "take_screenshot":
            remote = "/sdcard/_megaadb_ss.png"
            dest   = os.path.join(os.path.expanduser("~"), "Desktop", "ai_screenshot.png")
            self._adb(["shell", f"screencap -p {remote}"], timeout=15)
            _, err, rc = self._adb(["pull", remote, dest], timeout=30)
            self._adb(["shell", f"rm {remote}"], timeout=5)
            return f"📸 Screenshot saved: {dest}" if rc==0 else f"❌ Failed: {err}"

        elif tool_name == "check_root":
            checks = [
                ("su binary",  ["shell","which su"]),
                ("Magisk",     ["shell","which magisk"]),
                ("Magisk ver", ["shell","magisk --version"]),
                ("su id test", ["shell","su -c id 2>/dev/null"]),
                ("SuperSU",    ["shell","ls /system/xbin/su 2>/dev/null"]),
            ]
            res = []
            for name, args in checks:
                out, _, rc = self._adb(args, timeout=8)
                sym = "✅" if out.strip() and rc==0 else "❌"
                res.append(f"  {sym} {name}: {out.strip() or 'Not found'}")
            return "🔓 Root Check:\n" + "\n".join(res)

        elif tool_name == "wifi_adb_enable":
            out1, _, _ = self._adb(["tcpip","5555"], timeout=10)
            out2, _, _ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"], timeout=8)
            ip = out2.strip() or "unknown"
            return f"📡 WiFi ADB ON! IP={ip} Port=5555\nConnect: adb connect {ip}:5555\n{out1}"

        elif tool_name == "get_running_apps":
            out, _, _ = self._adb(["shell","ps -A | grep -v root | grep -v system | head -40"], timeout=15)
            return f"⚙️ Running Processes:\n{out}"

        elif tool_name == "clear_app_cache":
            pkg = tool_input.get("package","")
            out, err, _ = self._adb(["shell", f"pm clear {pkg}"], timeout=15)
            return f"🧹 Cache cleared ({pkg}): {out or err}"

        elif tool_name == "get_storage_info":
            out, _, _ = self._adb(["shell","df -h"], timeout=10)
            return f"💾 Storage:\n{out}"

        elif tool_name == "set_brightness":
            val = max(0, min(255, int(tool_input.get("value",128))))
            self._adb(["shell","settings put system screen_brightness_mode 0"], timeout=5)
            self._adb(["shell", f"settings put system screen_brightness {val}"], timeout=5)
            return f"☀️ Brightness set to {val}/255"

        elif tool_name == "reboot_device":
            mode = tool_input.get("mode","normal")
            if self.safe_mode.get(): return "🛡 Safe Mode ON — reboot blocked."
            ok = messagebox.askyesno("🤖 AI Agent — Reboot",
                f"AI wants to reboot device\nMode: {mode}\n\nAllow?")
            if not ok: return "🚫 User cancelled reboot."
            args = ["reboot"] if mode=="normal" else ["reboot", mode]
            self._adb(args, timeout=10)
            return f"🔄 Reboot sent ({mode})."

        elif tool_name == "install_apk":
            if self.safe_mode.get(): return "🛡 Safe Mode ON — install blocked."
            apk = filedialog.askopenfilename(title="🤖 AI: Select APK to install",
                                              filetypes=[("APK","*.apk")])
            if not apk: return "🚫 User cancelled."
            ok = messagebox.askyesno("🤖 AI Agent — Install",
                f"Install: {os.path.basename(apk)}?")
            if not ok: return "🚫 User cancelled install."
            out, err, _ = self._adb(["install","-r",apk], timeout=120)
            return f"{'✅ Installed!' if 'Success' in out else '❌ Failed'}: {out or err}"

        elif tool_name == "uninstall_app":
            pkg = tool_input.get("package","")
            if self.safe_mode.get(): return f"🛡 Safe Mode — uninstall blocked: {pkg}"
            ok = messagebox.askyesno("🤖 AI Agent — Uninstall",
                f"UNINSTALL: {pkg}\n\nThis cannot be undone. Allow?")
            if not ok: return f"🚫 User cancelled uninstall of {pkg}."
            out, err, _ = self._adb(["uninstall", pkg], timeout=60)
            return f"{'✅ Uninstalled!' if 'Success' in out else '❌ Failed'}: {out or err}"

        elif tool_name == "pull_file":
            dp   = tool_input.get("device_path","")
            dest = filedialog.asksaveasfilename(title=f"🤖 AI saving: {os.path.basename(dp)}",
                                                initialfile=os.path.basename(dp))
            if not dest: return "🚫 User cancelled."
            _, err, rc = self._adb(["pull", dp, dest], timeout=120)
            return f"✅ Saved: {dest}" if rc==0 else f"❌ Failed: {err}"

        return f"❌ Unknown tool: {tool_name}"

    def _ai_agent_run(self, user_message):
        """AI Agent loop: think → tool call → result → repeat until done."""
        if not self.ai_api_key:
            self._ai_append_system("❌ API key required!\n")
            self.ai_input.configure(state="normal")
            return

        prov = self.AI_PROVIDERS.get(self.ai_provider, self.AI_PROVIDERS["Claude (Anthropic)"])
        is_anthropic = prov["format"] == "anthropic"

        if not is_anthropic:
            # Non-Anthropic: Use function-calling simulation via prompt engineering
            self.ai_chat_history.append({"role":"user","content":user_message})
            self._ai_append_stream_start()

            # Build a rich context for non-anthropic models
            dev_info = self._dev() or "No device"
            device_context = ""
            if dev_info != "No device":
                try:
                    out,_,_ = self._adb(["shell","getprop ro.product.model"],timeout=5)
                    model_name = out.strip()
                    out2,_,_ = self._adb(["shell","dumpsys battery | grep level"],timeout=5)
                    batt = out2.strip()
                    device_context = f"\nConnected device: {model_name} | {batt}"
                except Exception:
                    device_context = f"\nConnected device: {dev_info}"

            system = (
                "You are an AI agent inside MegaADB Explorer v6.0 PRO by UGGAMER. "
                "You help with Android ADB, rooting, bootloader, ROM flashing, and troubleshooting."
                + device_context +
                "\nWhen user asks to DO something on device, provide exact ADB commands they can run. "
                "Format commands in backticks. Be concise, use emojis."
            )
            self._ai_call(
                messages=self.ai_chat_history[-20:],
                system_prompt=system,
                on_chunk=self._ai_stream_chunk,
                on_done=self._ai_stream_done,
                on_error=lambda e:(self._ai_append_chat("error","❌",e),
                                   self.ai_input.configure(state="normal"))
            )
            return

        self.ai_chat_history.append({"role":"user","content":user_message})

        agent_sys = (
            "You are an AI agent inside MegaADB Explorer v4.0 PRO by UGGAMER. "
            "You have DIRECT ACCESS to the user's Android device via ADB tools.\n"
            "USE TOOLS proactively — don't just explain, actually DO it.\n"
            "For dangerous ops (reboot/uninstall/install): explain first, then use tool.\n"
            "Be concise. Use emojis. Show real device data.\n"
            f"Connected device: {self._dev() or 'None'}\n"
            f"Safe Mode: {'ON' if self.safe_mode.get() else 'OFF'}"
        )

        def _loop():
            messages  = list(self.ai_chat_history[-20:])
            max_steps = 8

            for step in range(max_steps):
                # Show thinking indicator
                self.root.after(0, lambda s=step+1: self._ai_append_system(
                    f"\n🤔 Thinking... (step {s})\n"))

                payload = {
                    "model":      self.ai_custom_model or prov["model"],
                    "max_tokens": 2048,
                    "system":     agent_sys,
                    "messages":   messages,
                    "tools":      self.AI_TOOLS,
                }
                try:
                    data = json.dumps(payload).encode()
                    req  = urllib.request.Request(
                        prov["url"], data=data,
                        headers={"x-api-key":self.ai_api_key,
                                 "anthropic-version":"2023-06-01",
                                 "content-type":"application/json"},
                        method="POST")
                    with urllib.request.urlopen(req, timeout=90) as resp:
                        body = json.loads(resp.read().decode())
                except Exception as ex:
                    self.root.after(0, lambda m=str(ex):(
                        self._ai_append_chat("error","❌ Agent Error:",m),
                        self.ai_input.configure(state="normal")))
                    return

                stop    = body.get("stop_reason","")
                content = body.get("content",[])

                # Show text blocks
                for blk in content:
                    if blk.get("type") == "text" and blk["text"].strip():
                        txt = blk["text"]
                        self.root.after(0, lambda t=txt:(
                            self.ai_chat_box.configure(state="normal"),
                            self.ai_chat_box.insert("end","\n🤖 "+self.ai_provider+":\n","ai_label"),
                            self.ai_chat_box.insert("end",t+"\n","ai_streaming"),
                            self.ai_chat_box.see("end"),
                            self.ai_chat_box.configure(state="disabled")))

                if stop != "tool_use":
                    # Done
                    # response complete
                    self.ai_chat_history.append({"role":"assistant","content":content})
                    self.root.after(0, lambda:(
                        self.ai_chat_box.configure(state="normal"),
                        self.ai_chat_box.insert("end","\n"+"─"*72+"\n","divider"),
                        self.ai_chat_box.see("end"),
                        self.ai_chat_box.configure(state="disabled"),
                        self.ai_input.configure(state="normal")))
                    return

                # Execute tools
                tool_results = []
                for blk in content:
                    if blk.get("type") != "tool_use": continue
                    tname = blk["name"]
                    tinput= blk.get("input",{})
                    tid   = blk["id"]

                    label = (tinput.get("description") or
                             tinput.get("command") or
                             tname.replace("_"," ").title())

                    self.root.after(0, lambda n=tname, l=label:(
                        self.ai_chat_box.configure(state="normal"),
                        self.ai_chat_box.insert("end",
                            f"\n  🔧 Running: {n.replace('_',' ').title()} → {l}\n",
                            "tool_call"),
                        self.ai_chat_box.see("end"),
                        self.ai_chat_box.configure(state="disabled")))

                    # Execute on main thread (required for GUI dialogs)
                    holder = [None]
                    ev     = threading.Event()
                    def _exec(tn=tname, ti=tinput, h=holder, e=ev):
                        h[0] = self._ai_execute_tool(tn, ti)
                        e.set()
                    self.root.after(0, _exec)
                    ev.wait(timeout=180)
                    result = holder[0] or "❌ Timeout"

                    # Show result (first 8 lines)
                    lines  = result.strip().split("\n")
                    preview= "\n".join(lines[:8])
                    if len(lines)>8: preview += f"\n  ...({len(lines)-8} more lines)"

                    self.root.after(0, lambda r=preview:(
                        self.ai_chat_box.configure(state="normal"),
                        self.ai_chat_box.insert("end", f"  📋 Result:\n{r}\n\n", "tool_result"),
                        self.ai_chat_box.see("end"),
                        self.ai_chat_box.configure(state="disabled")))

                    tool_results.append({
                        "type":"tool_result","tool_use_id":tid,"content":result})

                messages.append({"role":"assistant","content":content})
                messages.append({"role":"user","content":tool_results})

            self.root.after(0, lambda:(
                self._ai_append_system("⚠️ Agent max steps reached.\n"),
                self.ai_input.configure(state="normal")))

        threading.Thread(target=_loop, daemon=True).start()

    def _check_ai_connectivity(self):
        """Check internet connectivity to Anthropic API in a background thread."""
        def _do():
            try:
                urllib.request.urlopen("https://api.anthropic.com", timeout=3)
                self.root.after(0, lambda: self.ai_online_var.set("🌐 Online"))
            except Exception:
                self.root.after(0, lambda: self.ai_online_var.set("📵 Offline — No internet"))
        threading.Thread(target=_do, daemon=True).start()

    AI_TOOLS_EXTENDED = [
        {"name":"run_dashboard_scan",
         "description":"Run real-time dashboard scan and get all device metrics.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"run_health_check",
         "description":"Run full health center check - battery, storage, temp.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"scan_malware",
         "description":"Run malware/spyware quick scan on device.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"analyze_crashes",
         "description":"Scan device logcat for app crashes.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"get_full_report",
         "description":"Collect all device data and generate comprehensive report.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"run_macro",
         "description":"Run a saved macro by name.",
         "input_schema":{"type":"object","properties":{
             "name":{"type":"string","description":"Macro name"}},"required":["name"]}},
        {"name":"wifi_connect_device",
         "description":"Enable WiFi ADB and connect wirelessly.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"bulk_photo_transfer",
         "description":"Transfer all photos from device to Desktop.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
        {"name":"auto_backup_now",
         "description":"Run auto-backup of WhatsApp, Photos, Documents.",
         "input_schema":{"type":"object","properties":{},"required":[]}},
    ]

    def _ai_execute_extended_tool(self, tool_name, tool_input):
        """Execute extended AI tools that access V6 features."""
        if tool_name == "run_dashboard_scan":
            out,_,_ = self._adb(["shell","dumpsys battery"],timeout=8)
            batt = {}
            for line in out.splitlines():
                if ":" in line:
                    k,_,v = line.partition(":"); batt[k.strip()] = v.strip()
            out2,_,_ = self._adb(["shell","cat /proc/meminfo | grep -E 'MemTotal|MemAvail'"],timeout=8)
            out3,_,_ = self._adb(["shell","df /data 2>/dev/null | tail -1"],timeout=8)
            s = {"2":"Charging","3":"Discharging","5":"Full"}
            lvl = batt.get("level","?")
            stat = s.get(batt.get("status","?"),"?")
            temp = round(int(batt.get("temperature","0"))/10, 1)
            return f"Dashboard: Battery {lvl}% {stat} {temp}C | RAM: {out2.strip()} | Storage: {out3.strip()}"

        elif tool_name == "run_health_check":
            result = ["Health Check:"]
            for p in ["/sys/class/power_supply/battery/cycle_count"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().isdigit():
                    result.append(f"  Cycle count: {out.strip()}")
            out,_,_ = self._adb(["shell","dumpsys battery | grep health"],timeout=8)
            result.append(f"  {out.strip()}")
            return "\n".join(result)

        elif tool_name == "scan_malware":
            out,_,_ = self._adb(["shell","pm list packages 2>/dev/null"],timeout=20)
            pkgs = [l.replace("package:","").strip() for l in out.splitlines() if l.strip()]
            bad = [p for p in pkgs if any(s in p.lower() for s in ["spy","keylog","stalker","track"])]
            result = f"Malware Scan: {len(pkgs)} apps, {len(bad)} suspicious"
            if bad: result += "\n" + "\n".join(f"  SUSPICIOUS: {p}" for p in bad[:5])
            return result

        elif tool_name == "analyze_crashes":
            out,_,_ = self._adb(["shell","logcat -d -t 50 AndroidRuntime:E *:S 2>/dev/null"],timeout=20)
            crashes = [l for l in out.splitlines() if "FATAL" in l or "Exception" in l]
            result = f"Crash Analysis: {len(crashes)} crashes found"
            if crashes: result += "\n" + "\n".join(crashes[:5])
            return result

        elif tool_name == "wifi_connect_device":
            out1,_,_ = self._adb(["tcpip","5555"],timeout=10)
            out2,_,_ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"],timeout=8)
            ip = out2.strip()
            if ip:
                r = subprocess.run([ADB_PATH,"connect",f"{ip}:5555"],capture_output=True,text=True,timeout=15,
                    creationflags=NO_WINDOW)
                return f"WiFi ADB: {ip}:5555\n{r.stdout.strip()}"
            return "Could not get device IP"

        elif tool_name == "bulk_photo_transfer":
            dest = os.path.join(os.path.expanduser("~"),"Desktop","AI_Photos")
            os.makedirs(dest, exist_ok=True)
            _,_,rc = self._adb(["pull","/sdcard/DCIM",dest],timeout=300)
            return f"Photos {'transferred to: '+dest if rc==0 else 'transfer failed'}"

        elif tool_name == "auto_backup_now":
            dest = os.path.join(os.path.expanduser("~"),"Desktop","AI_Backup")
            os.makedirs(dest, exist_ok=True)
            results = []
            for src_path, label in [("/sdcard/WhatsApp","WhatsApp"),("/sdcard/DCIM","Photos"),("/sdcard/Documents","Docs")]:
                _,_,rc = self._adb(["pull",src_path,os.path.join(dest,label)],timeout=300)
                results.append(f"  {'OK' if rc==0 else 'FAIL'} {label}")
            return f"Backup to {dest}:\n" + "\n".join(results)

        elif tool_name == "run_macro":
            name = tool_input.get("name","")
            macro = self.macros_db.get(name)
            if not macro:
                return f"Macro '{name}' not found. Available: {list(self.macros_db.keys())}"
            results = []
            for step in macro.get("steps",[]):
                parts = step["cmd"].split(" ",1)
                out,err,_ = self._adb(parts,timeout=30)
                results.append(f"  {step['cmd']}: {(out or err or 'ok').strip()[:40]}")
                # delay handled in adb thread; sleeping on main thread would freeze GUI
            return f"Macro '{name}' done:\n" + "\n".join(results)

        elif tool_name == "get_full_report":
            self.root.after(0, self._rpt_collect)
            return "Report collection started! Check PDF Reports tab."

        return f"Unknown extended tool: {tool_name}"





    # ═══════════════════════════════════════════════════════════

    def _ai_device_context(self):
        """Build a device context string to inject into AI system prompt."""
        dev = self._dev()
        if not dev:
            return "No device connected."
        sdk = getattr(self, "device_sdk", 0)
        android_ver = {21:"5",22:"5.1",23:"6",24:"7",25:"7.1",26:"8",27:"8.1",
                       28:"9",29:"10",30:"11",31:"12",32:"12L",33:"13",34:"14",
                       35:"15"}.get(sdk, f"SDK{sdk}") if sdk else "unknown"
        nick = self.device_nicknames.get(dev, "")
        label = f"{nick} ({dev})" if nick else dev
        lines = [f"Connected device: {label}"]
        if sdk:
            lines.append(f"Android {android_ver} (SDK {sdk})")
        # Try to get model from devices list
        for serial, model in self.devices:
            if serial == dev:
                lines.append(f"Model: {model}")
                break
        return "Current device context:\n" + "\n".join(f"  • {l}" for l in lines) + "\n"
