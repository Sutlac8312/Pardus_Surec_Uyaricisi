"""Pardus Süreç Uyarıcısı için masaüstü arayüzü."""

import sys
from argparse import ArgumentTypeError
from collections import deque
from datetime import datetime

try:
    import tkinter as tk
    from tkinter import font, messagebox, ttk
except ImportError:
    raise SystemExit("Grafik arayüz için python3-tk paketini kurun.") from None

from olcum import Olcumcu
from surec_uyarici import (
    EsikIzleyici,
    VARSAYILAN_ARALIK,
    VARSAYILAN_ARDISIK,
    VARSAYILAN_ESIK,
    VARSAYILAN_KAYIT,
    en_yuksek_surecler,
    gorunen_surec_adi,
    pozitif_saniye,
    pozitif_tamsayi,
    yuzde,
    yuzde_metni,
)


ZEMIN = "#101a25"
PANEL = "#1a2a39"
CIZGI = "#344b60"
METIN = "#f0f5f9"
IKINCIL = "#b6c8d5"
CPU = "#72e2ca"
RAM = "#ffca78"
UYARI = "#ff9a87"
GRAFIK_KAPASITESI = 36


def etiket(ebeveyn, metin, yazi=None, renk=METIN):
    return tk.Label(ebeveyn, text=metin, font=yazi, fg=renk, bg=ebeveyn["bg"], anchor="w")


class KaynakGrafigi(tk.Frame):
    def __init__(self, ebeveyn, ad, renk, sayi_yazisi):
        super().__init__(ebeveyn, bg=PANEL, padx=16, pady=10)
        self.renk = renk
        self.esik = VARSAYILAN_ESIK
        self.gecmis = deque(maxlen=GRAFIK_KAPASITESI)
        self.columnconfigure(1, weight=1)

        etiket(self, ad, renk=renk).grid(row=0, column=0, sticky="w")
        self.esik_yazisi = etiket(self, f"Eşik {yuzde_metni(self.esik)}", renk=IKINCIL)
        self.esik_yazisi.grid(row=0, column=1, sticky="e")
        self.deger = etiket(self, "–", sayi_yazisi)
        self.deger.grid(row=1, column=0, columnspan=2, sticky="w")
        self.grafik = tk.Canvas(self, bg=PANEL, height=63, highlightthickness=0)
        self.grafik.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(4, 2))
        self.grafik.bind("<Configure>", self.ciz)

    def guncelle(self, deger, asim_sayisi, gereken):
        self.gecmis.append(deger)
        if deger is None:
            durum = "Ölçüm bekleniyor"
        elif asim_sayisi == 0:
            durum = "Eşik aşılmadı"
        elif asim_sayisi < gereken:
            durum = f"Ardışık aşım {asim_sayisi}/{gereken}"
        else:
            durum = "Uyarı verildi"
        self.esik_yazisi.configure(text=f"Eşik {yuzde_metni(self.esik)} · {durum}")
        self.deger.configure(text=yuzde_metni(deger), fg=UYARI if asim_sayisi else METIN)
        self.ciz()

    def sifirla(self, esik):
        self.esik = esik
        self.gecmis.clear()
        self.esik_yazisi.configure(text=f"Eşik {yuzde_metni(esik)}")
        self.deger.configure(text="–", fg=METIN)
        self.ciz()

    def ciz(self, _olay=None):
        tuval = self.grafik
        tuval.delete("all")
        genislik = max(1, tuval.winfo_width() - 8)
        yukseklik = max(1, tuval.winfo_height() - 8)

        def y_konumu(deger):
            return 4 + yukseklik * (1 - max(0, min(100, deger)) / 100)

        for seviye in (0, 50, 100):
            y = y_konumu(seviye)
            tuval.create_line(4, y, genislik + 4, y, fill=CIZGI)
        y = y_konumu(self.esik)
        tuval.create_line(4, y, genislik + 4, y, fill=IKINCIL, dash=(4, 5))

        onceki = None
        adim = genislik / (GRAFIK_KAPASITESI - 1)
        ilk_x = genislik + 4 - adim * (len(self.gecmis) - 1)
        for sira, deger in enumerate(self.gecmis):
            if deger is None:
                onceki = None
                continue
            nokta = (ilk_x + sira * adim, y_konumu(deger))
            if onceki is not None:
                tuval.create_line(*onceki, *nokta, fill=self.renk, width=2)
            onceki = nokta
        if onceki is not None:
            x, y = onceki
            tuval.create_oval(x - 3, y - 3, x + 3, y + 3, fill=self.renk, outline="")


class IzlemePenceresi:
    def __init__(self, pencere):
        self.pencere = pencere
        pencere.title("Pardus Süreç Uyarıcısı")
        pencere.geometry("960x680")
        pencere.minsize(770, 625)
        pencere.configure(bg=ZEMIN)
        pencere.protocol("WM_DELETE_WINDOW", self.kapat)
        self.zamanlayici = None
        self.surecler = []

        normal = font.nametofont("TkDefaultFont").actual("family")
        sabit = font.nametofont("TkFixedFont").actual("family")
        baslik = (normal, 25, "bold")
        bolum = (normal, 13, "bold")
        sayi = (sabit, 28, "bold")
        self.bicimleri_ayarla(normal, sabit)

        govde = tk.Frame(pencere, bg=ZEMIN, padx=24, pady=16)
        govde.pack(fill="both", expand=True)
        govde.columnconfigure(0, weight=1)
        govde.rowconfigure(3, weight=1)

        ust = tk.Frame(govde, bg=ZEMIN)
        ust.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        etiket(ust, "Pardus Süreç Uyarıcısı", baslik).pack(side="left")
        self.durum = etiket(ust, "İzleme hazır", renk=IKINCIL)
        self.durum.configure(wraplength=285, justify="right")
        self.durum.pack(side="right", padx=(12, 0))

        grafikler = tk.Frame(govde, bg=ZEMIN)
        grafikler.grid(row=1, column=0, sticky="ew")
        grafikler.columnconfigure((0, 1), weight=1, uniform="grafik")
        self.cpu = KaynakGrafigi(grafikler, "CPU kullanımı", CPU, sayi)
        self.ram = KaynakGrafigi(grafikler, "RAM kullanımı", RAM, sayi)
        self.cpu.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.ram.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        ayarlar = tk.Frame(govde, bg=ZEMIN)
        ayarlar.grid(row=2, column=0, sticky="ew", pady=12)
        self.girdiler = {}
        for ad, varsayilan in (
            ("CPU eşiği (%)", VARSAYILAN_ESIK),
            ("RAM eşiği (%)", VARSAYILAN_ESIK),
            ("Aralık (sn)", VARSAYILAN_ARALIK),
            ("Ardışık ölçüm", VARSAYILAN_ARDISIK),
        ):
            alan = tk.Frame(ayarlar, bg=ZEMIN)
            alan.pack(side="left", padx=(0, 12))
            etiket(alan, ad, renk=IKINCIL).pack(anchor="w")
            girdi = ttk.Entry(alan, width=8)
            girdi.insert(0, str(varsayilan))
            girdi.pack(anchor="w", pady=(3, 0))
            self.girdiler[ad] = girdi

        self.baslat_dugmesi = ttk.Button(
            ayarlar, text="İzlemeyi başlat", style="Baslat.TButton", command=self.baslat
        )
        self.baslat_dugmesi.pack(side="right", anchor="s")
        self.durdur_dugmesi = ttk.Button(
            ayarlar, text="Durdur", width=8, command=self.durdur, state="disabled"
        )
        self.durdur_dugmesi.pack(side="right", anchor="s", padx=(8, 8))

        tablo = tk.Frame(govde, bg=PANEL, padx=12, pady=8)
        tablo.grid(row=3, column=0, sticky="nsew")
        tablo.columnconfigure(0, weight=1)
        tablo.rowconfigure(1, weight=1)
        tablo_ustu = tk.Frame(tablo, bg=PANEL)
        tablo_ustu.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))
        etiket(tablo_ustu, "Süreçler", bolum).pack(side="left")
        self.siralama = ttk.Combobox(
            tablo_ustu, values=("CPU’ya göre", "RAM’e göre"), state="readonly", width=14
        )
        self.siralama.current(1)
        self.siralama.pack(side="right")
        self.siralama.bind("<<ComboboxSelected>>", self.tabloyu_guncelle)

        self.tablo = ttk.Treeview(tablo, columns=("pid", "ad", "cpu", "ram"), show="headings", height=5)
        for sutun, ad, boyut, esnek in (
            ("pid", "PID", 92, False), ("ad", "Süreç adı", 260, True),
            ("cpu", "CPU (%)", 95, False), ("ram", "RAM (%)", 95, False),
        ):
            konum = "w" if esnek else "e"
            self.tablo.heading(sutun, text=ad, anchor=konum)
            self.tablo.column(sutun, width=boyut, anchor=konum, stretch=esnek)
        self.tablo.tag_configure("cift", background=ZEMIN)
        self.tablo.grid(row=1, column=0, sticky="nsew")
        kaydir = ttk.Scrollbar(tablo, orient="vertical", command=self.tablo.yview)
        kaydir.grid(row=1, column=1, sticky="ns")
        self.tablo.configure(yscrollcommand=kaydir.set)

        alt = tk.Frame(govde, bg=PANEL, padx=12, pady=8)
        alt.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        alt.columnconfigure(0, weight=1)
        etiket(alt, "Uyarı geçmişi", bolum).grid(row=0, column=0, sticky="w")
        etiket(alt, str(VARSAYILAN_KAYIT), renk=IKINCIL).grid(row=0, column=1, sticky="e")
        self.uyari_gecmisi = tk.Text(
            alt, height=3, width=1, bg=PANEL, fg=UYARI, wrap="word", relief="flat",
            padx=3, pady=5, highlightthickness=0, font=(normal, 11), state="disabled",
        )
        self.uyari_gecmisi.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.uyari_gecmisi.tag_configure("bilgi", foreground=IKINCIL)
        kaydir = ttk.Scrollbar(alt, orient="vertical", command=self.uyari_gecmisi.yview)
        kaydir.grid(row=1, column=2, sticky="ns")
        self.uyari_gecmisi.configure(yscrollcommand=kaydir.set)
        self.gecmisi_yukle()

    def gecmisi_yukle(self):
        try:
            with VARSAYILAN_KAYIT.open(encoding="utf-8", errors="replace") as dosya:
                gecmis = "".join(deque(dosya, maxlen=100)).rstrip("\n")
        except FileNotFoundError:
            gecmis = ""
        except OSError as hata:
            self.uyari_metni_ekle(f"Kayıt dosyası okunamadı: {hata}", "bilgi")
            return

        if gecmis:
            self.uyari_metni_ekle(gecmis + "\n")
        else:
            self.uyari_metni_ekle("Eşik art arda aşıldığında uyarılar burada görünür.", "bilgi")

    def uyari_metni_ekle(self, metin, etiket_adi=""):
        kutu = self.uyari_gecmisi
        kutu.configure(state="normal")
        if kutu.tag_ranges("bilgi"):
            kutu.delete("1.0", "end")
        kutu.insert("end", metin, etiket_adi)
        kutu.see("end")
        kutu.configure(state="disabled")

    def bicimleri_ayarla(self, normal, sabit):
        stil = ttk.Style(self.pencere)
        stil.theme_use("clam")
        kenar = {"bordercolor": CIZGI, "lightcolor": PANEL, "darkcolor": PANEL}
        stil.configure("TEntry", fieldbackground=PANEL, foreground=METIN, insertcolor=METIN, padding=5, **kenar)
        stil.map("TEntry", bordercolor=[("focus", CPU)], fieldbackground=[("disabled", PANEL)],
                 foreground=[("disabled", IKINCIL)])
        stil.configure("TCombobox", foreground=METIN, arrowcolor=METIN, background=ZEMIN, padding=5, **kenar)
        stil.map("TCombobox", fieldbackground=[("readonly", ZEMIN)])
        stil.configure("TButton", background=PANEL, foreground=METIN, padding=(11, 8), **kenar)
        stil.map("TButton", bordercolor=[("focus", CPU)], background=[("active", CIZGI)],
                 foreground=[("disabled", IKINCIL)])
        stil.configure("Baslat.TButton", background=CPU, foreground=ZEMIN, lightcolor=CPU,
                       darkcolor=CPU, font=(normal, 11, "bold"))
        stil.map("Baslat.TButton", background=[("disabled", PANEL), ("active", "#a6f2e2")])
        stil.configure("Vertical.TScrollbar", background=CIZGI, troughcolor=ZEMIN,
                       arrowcolor=IKINCIL, **kenar)
        stil.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=METIN,
                       borderwidth=0, rowheight=25, font=(sabit, 11), **kenar)
        stil.configure("Treeview.Heading", background=CIZGI, foreground=METIN, relief="flat",
                       padding=(5, 4), font=(normal, 10, "bold"))
        stil.map("Treeview.Heading", background=[("active", CIZGI)])
        stil.map("Treeview", background=[("selected", CIZGI)], foreground=[("selected", METIN)])

    def baslat(self):
        if self.zamanlayici is not None:
            return
        try:
            cpu_esik = yuzde(self.girdiler["CPU eşiği (%)"].get())
            ram_esik = yuzde(self.girdiler["RAM eşiği (%)"].get())
            aralik = pozitif_saniye(self.girdiler["Aralık (sn)"].get())
            ardisik = pozitif_tamsayi(self.girdiler["Ardışık ölçüm"].get())
            self.aralik_ms = max(1, int(aralik * 1000))
            if self.aralik_ms > 2_147_483_647:
                raise ArgumentTypeError("Ölçüm aralığı çok büyük.")
        except ArgumentTypeError as hata:
            self.durum.configure(text=str(hata), fg=UYARI)
            return
        except (ValueError, OverflowError):
            self.durum.configure(text="Geçerli bir eşik, aralık ve ölçüm sayısı girin.", fg=UYARI)
            return

        self.olcumcu = Olcumcu()
        self.esik_izleyici = EsikIzleyici(cpu_esik, ram_esik, ardisik)
        self.cpu.sifirla(cpu_esik)
        self.ram.sifirla(ram_esik)
        self.dugmeleri_ayarla(True)
        self.zamanlayici = self.pencere.after(0, self.olc)

    def olc(self):
        self.zamanlayici = None
        try:
            olcum = self.olcumcu.olcum_al()
            zaman = datetime.now()
            kullanimlar = {"CPU": olcum["cpu_yuzde"], "RAM": olcum["ram_yuzde"]}
            uyarilar = self.esik_izleyici.uyarilar(kullanimlar)
            sayaclar = self.esik_izleyici.sayaclar
            gereken = self.esik_izleyici.ardisik
            self.cpu.guncelle(kullanimlar["CPU"], sayaclar["CPU"], gereken)
            self.ram.guncelle(kullanimlar["RAM"], sayaclar["RAM"], gereken)
            self.surecler = olcum["surecler"]
            self.tabloyu_guncelle()

            if uyarilar:
                zamanli = [f"{zaman:%Y-%m-%d %H:%M:%S}  {uyari}" for uyari in uyarilar]
                yeni_kayit = "\n".join(zamanli) + "\n"
                self.uyari_metni_ekle(yeni_kayit)
                with VARSAYILAN_KAYIT.open("a", encoding="utf-8") as dosya:
                    dosya.write(yeni_kayit)

            self.durum.configure(text=f"İzleniyor · {zaman:%H:%M:%S}", fg=CPU)
            self.zamanlayici = self.pencere.after(self.aralik_ms, self.olc)
        except (OSError, ValueError, KeyError, ZeroDivisionError) as hata:
            self.durdur()
            self.durum.configure(text="İzleme sırasında hata oluştu", fg=UYARI)
            messagebox.showerror("İzleme hatası", str(hata), parent=self.pencere)

    def tabloyu_guncelle(self, _olay=None):
        alan = "cpu_yuzde" if self.siralama.current() == 0 else "ram_yuzde"
        satirlar = en_yuksek_surecler(self.surecler, alan, 12)
        secim = self.tablo.selection()
        kaydirma = self.tablo.yview()[0]
        self.tablo.delete(*self.tablo.get_children())
        for sira, surec in enumerate(satirlar):
            self.tablo.insert(
                "", "end", iid=str(surec["pid"]), tags=("cift",) if sira % 2 == 0 else (),
                values=(surec["pid"], gorunen_surec_adi(surec["ad"]),
                        yuzde_metni(surec["cpu_yuzde"]), yuzde_metni(surec["ram_yuzde"])),
            )
        self.tablo.selection_set([pid for pid in secim if self.tablo.exists(pid)])
        self.tablo.yview_moveto(kaydirma)

    def dugmeleri_ayarla(self, izleniyor):
        self.baslat_dugmesi.configure(state="disabled" if izleniyor else "normal")
        self.durdur_dugmesi.configure(state="normal" if izleniyor else "disabled")
        for girdi in self.girdiler.values():
            girdi.configure(state="disabled" if izleniyor else "normal")

    def durdur(self):
        if self.zamanlayici is not None:
            self.pencere.after_cancel(self.zamanlayici)
            self.zamanlayici = None
        self.dugmeleri_ayarla(False)
        self.durum.configure(text="İzleme durduruldu", fg=IKINCIL)

    def kapat(self):
        self.durdur()
        self.pencere.destroy()


def main():
    try:
        pencere = tk.Tk()
    except tk.TclError as hata:
        print(f"Grafik oturumu açılamadı: {hata}", file=sys.stderr)
        return 1
    IzlemePenceresi(pencere)
    pencere.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
