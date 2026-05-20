"""Presenter/UI — Tkinter desacoplado dos casos de uso (MVP)."""

from __future__ import annotations

import os
import threading
import winsound

import tkinter as tk
from tkinter import filedialog, messagebox

from tratador_prod.bootstrap import ApplicationContainer
from tratador_prod.config import NOME_SISTEMA
from tratador_prod.paths import caminho_icone
from tratador_prod.ui import theme as T


class TratadorTkApp:
    def __init__(self, container: ApplicationContainer) -> None:
        self._csv = container.csv_processing
        self._dash = container.dash_launcher
        self._janela = tk.Tk()
        self._frm_pad = 24
        self._build_ui()

    def _build_ui(self) -> None:
        j = self._janela
        j.title(NOME_SISTEMA)
        j.configure(bg=T.BG)
        sw = max(j.winfo_screenwidth(), 320)
        sh = max(j.winfo_screenheight(), 240)
        ww = max(300, min(520, int(sw * 0.88)))
        wh = max(240, min(420, int(sh * 0.42)))
        j.geometry(f"{ww}x{wh}")
        j.minsize(280, 220)
        self._frm_pad = max(16, min(32, int(ww * 0.06)))

        icone = caminho_icone()
        if os.path.exists(icone):
            j.iconbitmap(icone)

        frm = tk.Frame(j, bg=T.BG, padx=self._frm_pad, pady=max(16, self._frm_pad - 4))
        frm.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            frm,
            text=NOME_SISTEMA,
            font=("Segoe UI", 16, "bold"),
            fg=T.FG,
            bg=T.BG,
        ).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(
            frm,
            text="Tratamento de CSV e dashboard no navegador",
            font=("Segoe UI", 9),
            fg=T.MUTED,
            bg=T.BG,
        ).pack(anchor=tk.W, pady=(0, 18))

        btn_base = dict(
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            relief=tk.FLAT,
            padx=16,
            pady=10,
            borderwidth=0,
            anchor=tk.CENTER,
            wraplength=0,
        )

        self._status = tk.Label(
            frm,
            text="Aguardando arquivo…",
            fg=T.ACCENT,
            bg=T.BG,
            font=("Segoe UI", 9),
            wraplength=max(160, ww - 2 * self._frm_pad - 8),
            justify=tk.LEFT,
        )

        self._botao_processar = tk.Button(
            frm,
            text="Selecionar CSV e processar",
            command=self._on_processar_csv,
            bg=T.ACCENT,
            fg="#ffffff",
            activebackground=T.ACCENT_H,
            activeforeground="#ffffff",
            **btn_base,
        )
        self._botao_processar.pack(fill=tk.X, pady=(0, 10))

        self._botao_dash = tk.Button(
            frm,
            text="Abrir dashboard no navegador",
            command=self._on_abrir_dashboard,
            bg="#ffffff",
            fg=T.FG,
            activebackground="#e2e8f0",
            activeforeground=T.FG,
            highlightthickness=1,
            highlightbackground="#cbd5e1",
            highlightcolor="#cbd5e1",
            **btn_base,
        )
        self._botao_dash.pack(fill=tk.X, pady=(0, 14))
        self._status.pack(anchor=tk.W, fill=tk.X)

        j.bind("<Configure>", self._on_resize)
        j.after_idle(self._on_resize)

    def _atualizar_status(self, msg: str, cor: str = "blue") -> None:
        self._status.config(text=msg, fg=cor)
        self._janela.update_idletasks()

    def _on_resize(self, event=None) -> None:
        if event is not None and getattr(event, "widget", None) is not self._janela:
            return
        try:
            w = max(self._janela.winfo_width() - 2 * self._frm_pad - 8, 120)
            self._status.config(wraplength=w)
            wl = max(120, w - 24)
            self._botao_processar.config(wraplength=wl)
            self._botao_dash.config(wraplength=wl)
        except tk.TclError:
            pass

    def _on_processar_csv(self) -> None:
        caminho = filedialog.askopenfilename(
            title="Selecione o arquivo CSV",
            filetypes=[("Arquivos CSV", "*.csv"), ("Todos", "*.*")],
        )
        if not caminho:
            return

        self._botao_processar.config(state="disabled")
        self._atualizar_status("Processando arquivo...", "orange")

        def tarefa():
            try:
                resultado = self._csv.processar(caminho)
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
                self._janela.after(
                    0,
                    lambda: self._atualizar_status(
                        "Concluído. Dashboard disponível.", "green"
                    ),
                )
                self._janela.after(
                    0,
                    lambda: messagebox.showinfo(
                        "Sucesso",
                        f"Arquivo gerado:\n{resultado.caminho_saida}\n\n"
                        "Use 'Abrir dashboard' para gráficos interativos.",
                    ),
                )
            except Exception as e:
                self._janela.after(
                    0, lambda: self._atualizar_status("Erro ao processar", "red")
                )
                self._janela.after(0, lambda: messagebox.showerror("Erro", str(e)))
            finally:
                self._janela.after(
                    0, lambda: self._botao_processar.config(state="normal")
                )

        threading.Thread(target=tarefa, daemon=True).start()

    def _on_abrir_dashboard(self) -> None:
        erro = self._dash.abrir_dashboard()
        if erro:
            if "CSV" in erro:
                messagebox.showwarning("Dashboard", erro)
            else:
                messagebox.showerror("Dependências", erro)

    def run(self) -> None:
        self._janela.mainloop()


def run_app(container: ApplicationContainer | None = None) -> None:
    if container is None:
        from tratador_prod.bootstrap import build_container

        container = build_container()
    TratadorTkApp(container).run()
