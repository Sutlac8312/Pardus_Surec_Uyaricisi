"""Eşik uyarılarını masaüstü bildirimi olarak gösterir."""

import tkinter as tk


BASLIK = "Kaynak eşiği aşıldı"
GORUNME_SURESI_MS = 6500


class MasaustuBildirimi:
    def __init__(self, pencere):
        self.pencere = pencere
        self._balon = None
        self._kapanis = None

    def bildir(self, uyarilar):
        metin = "\n".join(uyari.removeprefix("UYARI: ") for uyari in uyarilar)
        if self._balon is None:
            self._balonu_olustur()
        self._metin.configure(text=metin)
        self._balon.deiconify()
        self._balon.lift()
        if self._kapanis is not None:
            self.pencere.after_cancel(self._kapanis)
        self._kapanis = self.pencere.after(GORUNME_SURESI_MS, self._balonu_gizle)

    def _balonu_olustur(self):
        zemin = "#1a2a39"
        vurgu = "#ffca78"
        balon = tk.Toplevel(self.pencere, takefocus=False)
        self._balon = balon
        balon.withdraw()
        balon.overrideredirect(True)
        balon.attributes("-topmost", True)
        balon.configure(bg=vurgu, padx=1, pady=1)

        icerik = tk.Frame(balon, bg=zemin, padx=14, pady=10)
        icerik.pack(fill="both", expand=True)
        icerik.columnconfigure(0, weight=1)
        tk.Label(icerik, text=BASLIK, bg=zemin, fg=vurgu, font=("TkDefaultFont", 11, "bold")).grid(
            row=0, column=0, sticky="w",
        )
        tk.Button(
            icerik, text="×", command=self._balonu_gizle, bg=zemin, fg="#f0f5f9",
            activebackground=zemin, activeforeground=vurgu, relief="flat", borderwidth=0,
            highlightthickness=0, padx=3, pady=0,
        ).grid(row=0, column=1, sticky="e")
        self._metin = tk.Label(
            icerik, bg=zemin, fg="#f0f5f9", justify="left", wraplength=322,
        )
        self._metin.grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))

        balon.geometry("-18+48")

    def _balonu_gizle(self):
        if self._kapanis is not None:
            self.pencere.after_cancel(self._kapanis)
            self._kapanis = None
        if self._balon is not None:
            self._balon.withdraw()

    def kapat(self):
        self._balonu_gizle()
        if self._balon is not None:
            self._balon.destroy()
            self._balon = None
