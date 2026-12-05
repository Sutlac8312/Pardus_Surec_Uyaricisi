import os
import time

from olcum import Olcumcu


class SurecIOIzleyici:
    def __init__(self, proc_kok="/proc"):
        self.proc_kok = proc_kok
        self._olcumcu = Olcumcu(proc_kok=proc_kok)
        self._onceki = {}

    def _sayaclari_oku(self, pid):
        yol = os.path.join(self.proc_kok, str(pid), "io")
        sayaclar = {}
        with open(yol, encoding="ascii") as dosya:
            for satir in dosya:
                ad, _, deger = satir.partition(":")
                if ad in ("read_bytes", "write_bytes"):
                    sayac = int(deger)
                    if ad in sayaclar or not 0 <= sayac < 2**64:
                        raise ValueError("Geçersiz süreç disk sayacı")
                    sayaclar[ad] = sayac
        return sayaclar["read_bytes"], sayaclar["write_bytes"]

    def guncelle(self, surecler):
        """Ölçülebilen süreçlerin PID başına okuma ve yazma hızını B/sn döndürür."""
        hizlar = {}
        yeni_onceki = {}
        for surec in surecler:
            pid = surec["pid"]
            baslangic = surec["baslangic"]
            try:
                okuma, yazma = self._sayaclari_oku(pid)
                zaman = time.monotonic()
                # PID, ilk stat okuması ile io okuması arasında el değiştirebilir.
                if self._olcumcu.surec_bilgisi(pid)["baslangic"] != baslangic:
                    continue
            except (OSError, ValueError, IndexError, KeyError):
                continue

            anahtar = (pid, baslangic)
            yeni_onceki[anahtar] = (zaman, okuma, yazma)
            onceki = self._onceki.get(anahtar)
            if onceki is None:
                continue
            gecen = zaman - onceki[0]
            okuma_farki = okuma - onceki[1]
            yazma_farki = yazma - onceki[2]
            if gecen > 0 and okuma_farki >= 0 and yazma_farki >= 0:
                hizlar[pid] = (okuma_farki / gecen, yazma_farki / gecen)

        self._onceki = yeni_onceki
        return hizlar
