"""Eşik uyarılarını masaüstü bildirimi olarak gösterir."""

from concurrent.futures import ThreadPoolExecutor
from shutil import which
from subprocess import DEVNULL, TimeoutExpired, run
import tkinter as tk


UYGULAMA = "Pardus Süreç Uyarıcısı"
BASLIK = "Kaynak eşiği aşıldı"
GORUNME_SURESI_MS = 6500


class MasaustuBildirimi:
    def __init__(self, pencere):
        self.pencere = pencere
        self.komut = which("notify-send")
        self._islemci = ThreadPoolExecutor(max_workers=1)
        self._balon = None
        self._kapanis = None

    def bildir(self, uyarilar):
        metin = "\n".join(uyari.removeprefix("UYARI: ") for uyari in uyarilar)
        if self.komut is None:
            self._balonu_goster(metin)
            return

        sonuc = self._islemci.submit(self._sisteme_gonder, metin)
        self._gonderimi_kontrol_et(sonuc, metin)

    def _sisteme_gonder(self, metin):
        try:
            sonuc = run(
                [self.komut, "--app-name", UYGULAMA, "--icon", "dialog-warning",
                 "--urgency", "normal", "--expire-time", str(GORUNME_SURESI_MS), BASLIK, metin],
                stdin=DEVNULL, stdout=DEVNULL, stderr=DEVNULL, timeout=2,
            )
            return sonuc.returncode == 0
        except (OSError, TimeoutExpired):
            return False

    def _gonderimi_kontrol_et(self, sonuc, metin):
        if not sonuc.done():
            self.pencere.after(50, self._gonderimi_kontrol_et, sonuc, metin)
        elif not sonuc.result():
            self._balonu_goster(metin)

    def _balonu_goster(self, metin):
        self._balonu_kapat()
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
            icerik, text="×", command=self._balonu_kapat, bg=zemin, fg="#f0f5f9",
            activebackground=zemin, activeforeground=vurgu, relief="flat", borderwidth=0,
            highlightthickness=0, padx=3, pady=0,
        ).grid(row=0, column=1, sticky="e")
        tk.Label(
            icerik, text=metin, bg=zemin, fg="#f0f5f9", justify="left", wraplength=322,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))

        balon.geometry("-18+48")
        balon.deiconify()
        self._kapanis = self.pencere.after(GORUNME_SURESI_MS, self._balonu_kapat)

    def _balonu_kapat(self):
        if self._kapanis is not None:
            self.pencere.after_cancel(self._kapanis)
            self._kapanis = None
        if self._balon is not None:
            self._balon.destroy()
            self._balon = None

    def kapat(self):
        self._balonu_kapat()
        self._islemci.shutdown(wait=False, cancel_futures=True)
