"""AI Assistant tab — multi-provider AI chat UI (Claude / GPT / Gemini / Groq / etc.).

⚠ The SHARED multi-provider `_ai_call`, `_ai_device_context`, `_ai_execute_tool`,
`_ai_agent_run`, `_adb_with_ai`, `_check_ai_connectivity`, `_mask_key`,
`_load_ai_key`, `_save_ai_key`, `_ai_key_file_for` methods + `AI_PROVIDERS` /
`AI_TOOLS` class attrs all STAY in main MegaADB (used by k3_ai, files_ultra,
ai_pro, app_analyzer, autofix_center and others via MRO).

This mixin only owns the TAB UI + tab-local helpers (provider change handler,
key save/clear, chat append/stream, send, quick-ask).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL,
    BLUE, GREEN, RED, SUBTEXT, SUCCESS, TEXT, WARNING, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AiAssistantTabMixin(TabMixinBase):
    """Adds the '🤖 AI Assistant' tab to MegaADB."""

    def _tab_ai_assistant(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🤖 AI Assistant")

        # ── Header
        hdr = tk.Frame(frame, bg="#070712", pady=8)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🤖 AI Assistant", bg="#070712", fg=GREEN, font=FONT_BIG).pack(side="left", padx=15)
        self.ai_status_var = tk.StringVar(value="🔴 No API Key")
        tk.Label(hdr, textvariable=self.ai_status_var, bg="#070712", fg=WARNING, font=FONT_B).pack(side="right", padx=15)
        # Feature 8: AI Offline Indicator
        tk.Label(hdr, textvariable=self.ai_online_var, bg="#070712", fg=BLUE, font=FONT).pack(side="right", padx=10)
        self._check_ai_connectivity()

        # ── Provider selector row
        prov_frame = tk.Frame(frame, bg=BG2, pady=6, padx=10)
        prov_frame.pack(fill="x", padx=8, pady=(4,0))

        tk.Label(prov_frame, text="🌐 AI Provider:", bg=BG2, fg=GREEN, font=FONT_B).pack(side="left", padx=(0,6))
        provider_names = list(self.AI_PROVIDERS.keys())
        self.ai_provider_var = tk.StringVar(value=self.ai_provider)
        prov_cb = ttk.Combobox(prov_frame, textvariable=self.ai_provider_var,
                                values=provider_names, state="readonly", width=30)
        prov_cb.pack(side="left", padx=4)
        prov_cb.bind("<<ComboboxSelected>>", self._ai_on_provider_change)

        # Model override
        tk.Label(prov_frame, text="🧠 Model:", bg=BG2, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,4))
        self.ai_model_var = tk.StringVar(value=self.ai_custom_model)
        model_entry = tk.Entry(prov_frame, textvariable=self.ai_model_var, bg=PANEL, fg=TEXT,
                               font=("Consolas",8), width=24, relief="flat", insertbackground=GREEN)
        model_entry.pack(side="left", padx=4)
        model_entry.bind("<FocusOut>", lambda e: setattr(self, "ai_custom_model", self.ai_model_var.get().strip()))

        # Get key button
        self._btn(prov_frame, "🔗 Get API Key", self._ai_open_key_url, "B.TButton").pack(side="left", padx=6)

        # ── Key entry row
        key_frame = tk.Frame(frame, bg=PANEL, pady=6, padx=10)
        key_frame.pack(fill="x", padx=8, pady=(2,0))

        self.ai_key_hint_var = tk.StringVar(value="API Key")
        tk.Label(key_frame, textvariable=self.ai_key_hint_var, bg=PANEL, fg=TEXT, font=FONT_B, width=14, anchor="w").pack(side="left")
        self.ai_key_entry = tk.Entry(key_frame, bg=BG2, fg=TEXT, font=("Consolas",9),
                                      insertbackground=GREEN, relief="flat", width=50, show="•")
        self.ai_key_entry.pack(side="left", padx=4, ipady=3)
        if self.ai_api_key:
            self.ai_key_entry.insert(0, self.ai_api_key)
            self.ai_status_var.set(f"🟢 Ready — {self.ai_provider}  ({self._mask_key(self.ai_api_key)})")

        self._btn(key_frame, "👁", self._ai_toggle_key_vis, "TButton").pack(side="left", padx=2)
        self._btn(key_frame, "💾 Save", self._ai_save_key, "G.TButton").pack(side="left", padx=3)
        self._btn(key_frame, "🗑 Clear", self._ai_clear_key, "R.TButton").pack(side="left", padx=3)

        # Custom URL (for local models)
        self.ai_url_frame = tk.Frame(frame, bg=BG3, pady=4, padx=10)
        self.ai_url_frame.pack(fill="x", padx=8)
        tk.Label(self.ai_url_frame, text="🔗 Custom URL:", bg=BG3, fg=SUBTEXT, font=FONT, width=14, anchor="w").pack(side="left")
        self.ai_custom_url_var = tk.StringVar(value=self.ai_custom_url)
        url_entry = tk.Entry(self.ai_url_frame, textvariable=self.ai_custom_url_var, bg=PANEL, fg=TEXT,
                              font=("Consolas",8), width=50, relief="flat", insertbackground=GREEN)
        url_entry.pack(side="left", padx=4, ipady=2)
        url_entry.bind("<FocusOut>", lambda e: setattr(self, "ai_custom_url", self.ai_custom_url_var.get().strip()))
        # Hide by default, show only for Custom provider
        if self.ai_provider != "Custom / Local (Ollama etc.)":
            self.ai_url_frame.pack_forget()

        # Auto-fix + options row
        opt_frame = tk.Frame(frame, bg=BG3, pady=4)
        opt_frame.pack(fill="x", padx=8)
        self.ai_autofix_var = tk.BooleanVar(value=True)
        tk.Checkbutton(opt_frame, text="🔧 Auto-Fix ADB Errors",
                       variable=self.ai_autofix_var, bg=BG3, fg=SUCCESS, font=FONT,
                       selectcolor=BG3, activebackground=BG3,
                       command=lambda: setattr(self, "ai_auto_fix", self.ai_autofix_var.get())
                       ).pack(side="left", padx=8)

        # Agent Mode toggle
        self.ai_agent_var = tk.BooleanVar(value=False)
        tk.Checkbutton(opt_frame, text="🤖 Agent Mode (AI controls device)",
                       variable=self.ai_agent_var, bg=BG3, fg=GREEN, font=FONT_B,
                       selectcolor=BG3, activebackground=BG3,
                       command=self._ai_toggle_agent_mode
                       ).pack(side="left", padx=12)
        self.agent_status_lbl = tk.Label(opt_frame, text="💬 Chat Mode",
                                          bg=BG3, fg=SUBTEXT, font=("Consolas",8))
        self.agent_status_lbl.pack(side="left", padx=4)

        # ── Quick Actions
        qa_frame = tk.Frame(frame, bg="#0d0d18", pady=5)
        qa_frame.pack(fill="x", padx=8, pady=(2,0))
        tk.Label(qa_frame, text="⚡ Quick:", bg="#0d0d18", fg=GREEN, font=FONT_B).pack(side="left", padx=6)
        quick = [
            ("📱 Device Help",   "What ADB commands help diagnose a connected Android device?"),
            ("🔋 Battery",       "How do I check Android battery health and optimize it via ADB?"),
            ("📦 App Manager",   "How do I list, backup and uninstall system apps using ADB?"),
            ("🛡 Security",      "What ADB commands check Android device security status?"),
            ("🔓 Root Guide",    "Explain the general process of rooting an Android device safely."),
            ("🐛 Fix My Error",  "I got an ADB error. Can you help me troubleshoot it?"),
            ("💿 ROM Flash",     "How do I flash a custom ROM using TWRP and ADB sideload?"),
            ("📡 WiFi ADB",      "How do I connect to Android device via WiFi using ADB?"),
        ]
        for label, prompt in quick:
            self._btn(qa_frame, label, lambda p=prompt: self._ai_quick_ask(p), "B.TButton").pack(side="left", padx=2)

        # ── Chat area
        self.ai_chat_box = scrolledtext.ScrolledText(
            frame, bg="#07070f", fg=TEXT, font=("Consolas", 9),
            relief="flat", state="disabled", wrap="word", cursor="arrow"
        )
        self.ai_chat_box.pack(fill="both", expand=True, padx=8, pady=(4,0))
        self.ai_chat_box.tag_configure("user_label",   foreground="#5599ff", font=("Consolas",9,"bold"))
        self.ai_chat_box.tag_configure("user_text",    foreground="#99b8f0")
        self.ai_chat_box.tag_configure("ai_label",     foreground=GREEN,     font=("Consolas",9,"bold"))
        self.ai_chat_box.tag_configure("ai_streaming", foreground="#c8f0c8")
        self.ai_chat_box.tag_configure("system_msg",   foreground=YELLOW,    font=("Consolas",8,"italic"))
        self.ai_chat_box.tag_configure("error_msg",    foreground=RED,       font=("Consolas",9))
        self.ai_chat_box.tag_configure("divider",      foreground="#2a2a3a")
        self.ai_chat_box.tag_configure("tool_call",    foreground="#ffaa44", font=("Consolas",8,"italic"))
        self.ai_chat_box.tag_configure("tool_result",  foreground="#88ccff", font=("Consolas",8))

        # ── Input row
        inp = tk.Frame(frame, bg=BG3, pady=5)
        inp.pack(fill="x", padx=8, pady=4)
        tk.Label(inp, text="💬", bg=BG3, fg=GREEN, font=("Consolas",13)).pack(side="left", padx=5)
        self.ai_input = tk.Text(inp, bg=PANEL, fg=TEXT, font=("Consolas",9),
                                 insertbackground=GREEN, relief="flat", height=3, wrap="word")
        self.ai_input.pack(side="left", fill="x", expand=True, padx=4, ipady=3)
        self.ai_input.bind("<Return>",       self._ai_send_enter)
        self.ai_input.bind("<Shift-Return>", lambda e: None)
        btns = tk.Frame(inp, bg=BG3)
        btns.pack(side="left", padx=3)
        self._btn(btns, "▶ Send\n(Enter)", self._ai_send,       "G.TButton").pack(pady=2)
        self._btn(btns, "🗑 Clear\nChat",   self._ai_clear_chat, "R.TButton").pack(pady=2)

        # ── Footer hint
        tk.Label(frame,
                 text="💡 Shift+Enter = new line  |  Enter = send  |  🔧 Auto-Fix = ADB errors pe AI fix suggest karta hai",
                 bg="#070712", fg=SUBTEXT, font=("Consolas",7)).pack(fill="x", padx=10, pady=(0,2))

        self._ai_refresh_provider_ui()
        self._ai_append_system(
            "🤖 AI Assistant — Multi-Provider Support\n"
            "Supported: Claude, GPT-4o, Gemini, Groq (Free!), DeepSeek, Mistral, OpenRouter, Ollama\n"
            "Provider select karo → API Key enter karo → Save → Chat start karo!\n"
        )

    # ── Provider change handler
    def _ai_on_provider_change(self, event=None):
        self.ai_provider     = self.ai_provider_var.get()
        self.ai_api_key      = self._load_ai_key(self.ai_provider)
        self.ai_custom_model = ""
        self._ai_refresh_provider_ui()
        # Load saved key for this provider
        self.ai_key_entry.delete(0, "end")
        if self.ai_api_key:
            self.ai_key_entry.insert(0, self.ai_api_key)
        # Feature 8: re-check connectivity when provider changes
        self._check_ai_connectivity()

    def _ai_refresh_provider_ui(self):
        prov = self.AI_PROVIDERS.get(self.ai_provider, self.AI_PROVIDERS["Claude (Anthropic)"])
        # Update key hint label
        self.ai_key_hint_var.set(f"🔑 Key ({prov['key_hint'][:12]}…):")
        # Update model placeholder
        if not self.ai_custom_model:
            self.ai_model_var.set(prov["model"])
        # Show/hide custom URL frame
        if self.ai_provider == "Custom / Local (Ollama etc.)":
            self.ai_url_frame.pack(fill="x", padx=8)
        else:
            self.ai_url_frame.pack_forget()
        # Update status
        if self.ai_api_key:
            self.ai_status_var.set(f"🟢 Ready — {self.ai_provider}  ({self._mask_key(self.ai_api_key)})")
        else:
            self.ai_status_var.set(f"🔴 No key — {self.ai_provider}")
        self._ai_append_system(f"🔄 Provider: {self.ai_provider}  |  Model: {self.ai_model_var.get()}\n")

    def _ai_toggle_agent_mode(self):
        self.ai_agent_mode = self.ai_agent_var.get()
        if self.ai_agent_mode:
            prov = self.AI_PROVIDERS.get(self.ai_provider,{}).get("format","")
            if prov != "anthropic":
                self._ai_append_system(
                    f"⚠️ Agent Mode sirf Claude ke saath kaam karta hai.\n"
                    f"Abhi {self.ai_provider} select hai — chat mode mein rahega.\n")
                self.agent_status_lbl.configure(fg=WARNING,
                    text=f"⚠️ Agent = Claude only (abhi: {self.ai_provider})")
            else:
                self.agent_status_lbl.configure(fg=GREEN,
                    text="🤖 AGENT MODE ON — AI controls device!")
                self._ai_append_system(
                    "🤖 AGENT MODE ACTIVATED!\n"
                    "Ab AI tumhare device ko directly control kar sakta hai.\n"
                    "Example: 'Battery check karo' / 'Screenshot lo' / 'WhatsApp ka cache clear karo'\n"
                    "Dangerous actions (reboot/uninstall) ke liye AI tumse confirm karega.\n"
                    f"Tools available: {len(self.AI_TOOLS)}\n")
        else:
            self.agent_status_lbl.configure(fg=SUBTEXT, text="💬 Chat Mode")
            self._ai_append_system("💬 Chat Mode — normal conversation.\n")

    def _ai_open_key_url(self):
        prov = self.AI_PROVIDERS.get(self.ai_provider, {})
        url  = prov.get("key_url", "https://console.anthropic.com")
        webbrowser.open(url)
        self._ai_append_system(f"🔗 Opening: {url}\n")

    def _ai_toggle_key_vis(self):
        self.ai_key_entry.configure(show="" if self.ai_key_entry.cget("show") == "•" else "•")

    def _ai_save_key(self):
        key = self.ai_key_entry.get().strip()
        if not key:
            messagebox.showwarning("⚠", "API key field khaali hai!")
            return
        if self._save_ai_key(key, self.ai_provider):
            self.ai_status_var.set(f"🟢 Ready — {self.ai_provider}  ({self._mask_key(key)})")
            self._ai_append_system(f"✅ Key saved for {self.ai_provider}!\n")
            messagebox.showinfo("✅ Saved", f"API Key saved!\nProvider: {self.ai_provider}")
        else:
            messagebox.showerror("❌", "Key save nahi hui! Session ke liye set hai.")

    def _ai_clear_key(self):
        if not messagebox.askyesno("🗑 Clear Key", f"Remove key for {self.ai_provider}?"):
            return
        self.ai_api_key = ""
        self.ai_key_entry.delete(0, "end")
        try:
            f = self._ai_key_file_for(self.ai_provider)
            if os.path.exists(f):
                os.remove(f)
        except Exception:
            pass
        self.ai_status_var.set(f"🔴 No key — {self.ai_provider}")
        self._ai_append_system(f"🔴 Key cleared for {self.ai_provider}.\n")

    def _ai_append_chat(self, tag, label, text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", "\n" + label + "\n", tag + "_label")
        self.ai_chat_box.insert("end", text + "\n")
        self.ai_chat_box.insert("end", "─" * 72 + "\n", "divider")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")

    def _ai_append_system(self, text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", text, "system_msg")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")

    def _ai_append_stream_start(self):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", f"\n🤖 {self.ai_provider}:\n", "ai_label")
        self.ai_chat_box.configure(state="disabled")

    def _ai_stream_chunk(self, text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", text, "ai_streaming")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")

    def _ai_stream_done(self, full_text):
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.insert("end", "\n" + "─" * 72 + "\n", "divider")
        self.ai_chat_box.see("end")
        self.ai_chat_box.configure(state="disabled")
        self.ai_chat_history.append({"role": "assistant", "content": full_text})
        self.ai_input.configure(state="normal")

    def _ai_send_enter(self, event):
        self.root.after(1, self._ai_send)
        return "break"

    def _ai_send(self):
        text = self.ai_input.get("1.0", "end").strip()
        if not text:
            return
        if not self.ai_api_key:
            messagebox.showwarning("🔑 No API Key",
                f"API key set nahi hai!\n\nProvider: {self.ai_provider}\n"
                f"Key milega: {self.AI_PROVIDERS.get(self.ai_provider,{}).get('key_url','')}")
            return
        self.ai_input.delete("1.0", "end")
        self.ai_input.configure(state="disabled")
        self._ai_append_chat("user", "👤 You:", text)

        # Route to Agent Mode or normal Chat
        if self.ai_agent_mode:
            self._ai_agent_run(text)
        else:
            self.ai_chat_history.append({"role": "user", "content": text})
            # Phase 4: auto-attach device context to system prompt
            dev_ctx = self._ai_device_context()
            system_prompt = (
                "You are an expert Android developer and ADB specialist inside MegaADB Explorer v7.0 ULTRA PRO "
                "by UGGAMER. Help with ADB, rooting, bootloader, ROM, debugging. Be concise, use emojis.\n\n"
                + dev_ctx
            )
            self._ai_append_stream_start()
            self._ai_call(
                messages=self.ai_chat_history[-20:],
                system_prompt=system_prompt,
                on_chunk=self._ai_stream_chunk,
                on_done=self._ai_stream_done,
                on_error=lambda e: (
                    self._ai_append_chat("error", "❌ Error:", e),
                    self.ai_input.configure(state="normal")
                )
            )

    def _ai_quick_ask(self, prompt):
        self.ai_input.delete("1.0", "end")
        self.ai_input.insert("1.0", prompt)
        self._ai_send()

    def _ai_clear_chat(self):
        self.ai_chat_history.clear()
        self.ai_chat_box.configure(state="normal")
        self.ai_chat_box.delete("1.0", "end")
        self.ai_chat_box.configure(state="disabled")
        self._ai_append_system("🗑 Chat cleared.\n")
