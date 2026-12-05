"""Eşik uyarılarını masaüstü bildirimi olarak gösterir."""

import tkinter as tk


GORUNME_SURESI_MS = 6500
VURGULAR = {"CPU": "#72e2ca", "RAM": "#ffca78"}


class MasaustuBildirimi:
    def __init__(self, pencere):
        self.pencere = pencere
        self._balon = None
        self._kartlar = {}
        self._kapanislar = {}

    def bildir(self, uyarilar):
        if self._balon is None:
            self._balonu_olustur()
        for kaynak, uyari in uyarilar.items():
            kart, metin = self._kartlar[kaynak]
            metin.configure(text=uyari.removeprefix("UYARI: "))
            kart.grid()
            onceki_kapanis = self._kapanislar.get(kaynak)
            if onceki_kapanis is not None:
                self.pencere.after_cancel(onceki_kapanis)
            self._kapanislar[kaynak] = self.pencere.after(GORUNME_SURESI_MS, self._karti_gizle, kaynak)
        self._balon.deiconify()
        self._balon.lift()

    def _balonu_olustur(self):
        balon = tk.Toplevel(self.pencere, takefocus=False)
        self._balon = balon
        balon.withdraw()
        balon.overrideredirect(True)
        balon.attributes("-topmost", True)
        balon.configure(bg="#101a25")
        balon.columnconfigure(0, weight=1)
        for satir, (kaynak, vurgu) in enumerate(VURGULAR.items()):
            kart, metin = self._karti_olustur(balon, kaynak, vurgu)
            kart.grid(row=satir, column=0, sticky="ew", pady=(0, 5))
            kart.grid_remove()
            self._kartlar[kaynak] = (kart, metin)
        balon.geometry("-18+48")

    def _karti_olustur(self, balon, kaynak, vurgu):
        zemin = "#1a2a39"
        icerik = tk.Frame(balon, bg=zemin, padx=14, pady=10, highlightbackground=vurgu, highlightthickness=1)
        icerik.columnconfigure(0, weight=1)
        tk.Label(
            icerik, text=f"{kaynak} eşiği aşıldı", bg=zemin, fg=vurgu, font=("TkDefaultFont", 11, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Button(
            icerik, text="×", command=lambda: self._karti_gizle(kaynak), bg=zemin, fg="#f0f5f9",
            activebackground=zemin, activeforeground=vurgu, relief="flat", borderwidth=0,
            highlightthickness=0, padx=3, pady=0,
        ).grid(row=0, column=1, sticky="e")
        metin = tk.Label(
            icerik, bg=zemin, fg="#f0f5f9", justify="left", wraplength=322,
        )
        metin.grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))
        return icerik, metin

    def _karti_gizle(self, kaynak):
        kapanis = self._kapanislar.pop(kaynak, None)
        if kapanis is not None:
            self.pencere.after_cancel(kapanis)
        kart, _ = self._kartlar[kaynak]
        kart.grid_remove()
        if not self._kapanislar:
            self._balon.withdraw()

    def kapat(self):
        if self._balon is not None:
            for kaynak in list(self._kapanislar):
                self._karti_gizle(kaynak)
            self._balon.destroy()
            self._balon = None
            self._kartlar.clear()
