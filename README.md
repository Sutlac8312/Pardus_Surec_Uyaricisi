# Pardus Süreç Uyarıcısı

BİL461 kapsamında geliştirilen bu komut satırı aracı, Pardus’ta sistemin CPU ve RAM kullanımını izler. Her ölçümde CPU ve RAM’i en çok kullanan süreçleri ayrı listelerde PID, süreç adı ve kullanım yüzdeleriyle gösterir. Belirlenen eşik art arda aşıldığında terminalde Türkçe uyarı gösterir ve uyarıyı tarih ve saatle bir metin dosyasına ekler.

## Çalıştırma

Ölçüm katmanı Linux’un `/proc` dosya sistemini kullanır. Hedef ortam **Pardus 25.2 XFCE**. Uygulama Debian masaüstünde de çalıştırılabilir. Projeyi indirdikten veya teslim ZIP’ini açtıktan sonra Python dosyalarının bulunduğu klasörde terminal açın. Teslim ZIP’inde bu klasör `source_code/` dizinidir.

### Grafik arayüz

Pardus veya Debian’da grafik arayüzün Tkinter paketi için şu komutları çalıştırın.

```bash
sudo apt update
sudo apt install python3 python3-tk
python3 arayuz.py
```

CPU ve RAM eşiklerini, örnekleme aralığını ve uyarı için gereken ardışık ölçüm sayısını ayarlayıp **İzlemeyi başlat** düğmesine basın. CPU ve RAM grafikleri son 36 ölçümü gösterir. Kesikli çizgi uyarı eşiğini işaretler.

- **Süreç ayrıntıları** için bir tablo satırı seçin. Altında PID, üst sürecin PID’si (PPID), çekirdekteki süreç durumu, iş parçacığı sayısı ve fiziksel bellekte yerleşik alan (RSS) görünür.
- **Süreç olayları** sekmesi iki ölçüm arasında ilk kez görülen ve listeden çıkan süreçleri gösterir. İlk ölçüm karşılaştırmanın başlangıcıdır. İkinci bir terminalde `sleep 10` çalıştırarak iki olayı da gözleyebilirsiniz.
- **Disk G/Ç’ye göre** seçeneği süreçleri toplam okuma ve yazma hızına göre sıralar. Hızlar `/proc/PID/io` sayaç farkından hesaplanır ve KiB/sn olarak gösterilir. Erişilemeyen sayaçlarda veya ilk ölçümde hız alanı `–` görünür.

Uyarılar pencerenin altındaki **Uyarı geçmişi** alanında görünür ve `surec_uyarilari.log` dosyasına yazılır. Demoda RAM eşiğini `1`, aralığı `1` ve ardışık ölçüm sayısını `2` yaparak uyarıyı gözlemleyebilirsiniz.

RAM kullanımı eşik üstünde kalırsa her **Ardışık ölçüm** adedinde bir hatırlatma daha gönderilir. Örneğin 2 saniyelik aralık ve 3 ardışık ölçümle, ilk RAM uyarısından sonra yaklaşık 6 saniyede bir yeni uyarı gelir. CPU her kesintisiz aşımda bir kez uyarı verir.

**Arka plana al** düğmesi pencereyi küçültür ve izleme sürer. Pencereyi görev çubuğundan geri açabilirsiniz. Eşik koşulu gerçekleştiğinde küçük bir masaüstü bildirimi görünür. Sistem bildirimlerini kullanmak için `sudo apt install libnotify-bin` komutunu çalıştırabilirsiniz. Yerleşik konumu XFCE’de **Bildirimler → Görünüm → Varsayılan konum** ayarından sağ üst olarak seçebilirsiniz. Sistem bildirimi gönderilemezse uygulama sağ üstte kendi kısa bildirimini gösterir. Pencereyi kapatmak izlemeyi bitirir.

### Komut satırı

Komut satırı sürümü Python 3 standart kütüphanesini kullanır.

```bash
python3 surec_uyarici.py
```

Örneğin her saniye ölçüm alıp CPU kullanımı %80’i veya RAM kullanımı %85’i art arda iki ölçümde aşınca uyarı vermek için şu komutu kullanın.

```bash
python3 surec_uyarici.py --aralik 1 --cpu-esik 80 --ram-esik 85 --ardisik 2
```

İzlemeyi durdurmak için `Ctrl+C` tuşlarına basın. CPU yüzdesi hesaplanana kadar terminalde `-` görünür. CPU ve RAM eşikleri ayrı izlenir. Her kesintisiz eşik aşımında bir kez uyarı verilir ve kullanım eşik değerine döndüğünde veya altına indiğinde sayaç sıfırlanır.

## Komut satırı seçenekleri

| Seçenek | Varsayılan | Açıklama |
| --- | --- | --- |
| `--aralik` | `2.0` | Ölçümler arasındaki bekleme süresi (saniye) |
| `--cpu-esik` | `85.0` | Sistem CPU kullanım eşiği (%) |
| `--ram-esik` | `85.0` | Sistem RAM kullanım eşiği (%) |
| `--ardisik` | `3` | Uyarı için gereken ardışık eşik aşımı sayısı |
| `--surec-sayisi` | `5` | Her listede gösterilecek en fazla süreç sayısı |
| `--kayit-dosyasi` | `surec_uyarilari.log` | Uyarıların ekleneceği dosya |
| `-h`, `--help` | | Yardım ekranını gösterir |

## Proje ekibi

- **Ömer Bulunmaz** — Terminal arayüzü, süreç listesi, eşik uyarıları ve kayıt.
- **Selim Şeker** — `/proc` verilerinin okunması ve CPU/RAM ölçümleri.
