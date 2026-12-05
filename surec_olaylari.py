class SurecOlayIzleyici:
    """Ardışık ölçümlerde görünür süreçlerin değişimini izler."""

    def __init__(self):
        self._onceki = None

    def guncelle(self, surecler):
        guncel = {
            (surec["pid"], surec["baslangic"]): surec["ad"]
            for surec in surecler
        }
        onceki = self._onceki
        self._onceki = guncel
        if onceki is None:
            return []

        olaylar = [
            ("Listeden çıktı", pid, onceki[(pid, baslangic)])
            for pid, baslangic in sorted(onceki.keys() - guncel.keys())
        ]
        olaylar.extend(
            ("Görüldü", pid, guncel[(pid, baslangic)])
            for pid, baslangic in sorted(guncel.keys() - onceki.keys())
        )
        return olaylar
