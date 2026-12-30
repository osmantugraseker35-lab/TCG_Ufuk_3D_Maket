# FDM baskı ayarları

Her satırdan bir dosya biçimi seçin. PrusaSlicer için 3MF dosyasını açın ve nesne ayarlarını tablodan kontrol edin. STL kullanıyorsanız ayarları elle girin. Adetler ve montaj sırası için [README](README.md) dosyasına bakın.

Deneme profili PrusaSlicer 2.9.8, 0,4 mm uç, ilk katman dahil 0,12 mm katman, %100 ölçek, 3 duvar, 5 alt ve üst katman, %15 dolgu. Her dosya 180 × 180 × 180 mm hacimde ayrı dilimlendi. Destek açık olanlarda eşik 35°, üst temas mesafesi 0,2 mm. Kenarlık değerleri mm cinsindendir.

| STL | 3MF | Kenarlık | Destek | Duvar | Düzenleme |
|---|---|---:|---|---|---|
| [1_alt_govde](renksiz_STL/1_alt_govde.stl) | [3MF](PrusaSlicer/1_alt_govde.3mf) | 0 | Kapalı | Arachne | Bağlantı, İnce detay |
| [2_ust_govde](renksiz_STL/2_ust_govde.stl) | [3MF](PrusaSlicer/2_ust_govde.3mf) | 0 | Kapalı | Arachne | — |
| [3_ust_yapi](renksiz_STL/3_ust_yapi.stl) | [3MF](PrusaSlicer/3_ust_yapi.3mf) | 0 | Kapalı | Arachne | İnce detay |
| [4_ana_direk](renksiz_STL/4_ana_direk.stl) | [3MF](PrusaSlicer/4_ana_direk.3mf) | 5 | Kapalı | Arachne | — |
| [5_baca_evi](renksiz_STL/5_baca_evi.stl) | [3MF](PrusaSlicer/5_baca_evi.3mf) | 0 | Kapalı | Arachne | İnce detay |
| [6_kic_direk](renksiz_STL/6_kic_direk.stl) | [3MF](PrusaSlicer/6_kic_direk.3mf) | 5 | Kapalı | Arachne | — |
| [7_bayrak](renksiz_STL/7_bayrak.stl) | [3MF](PrusaSlicer/7_bayrak.3mf) | 0 | Kapalı | Arachne | — |
| [8_govde_kamalari](renksiz_STL/8_govde_kamalari.stl) | [3MF](PrusaSlicer/8_govde_kamalari.3mf) | 5 | Kapalı | Arachne | — |
| [9_stand](renksiz_STL/9_stand.stl) | [3MF](PrusaSlicer/9_stand.3mf) | 0 | Kapalı | Arachne | İnce detay |

Kendi yazıcı ve filament profilinizi seçin. Tablaya ortalayıp önizlemede ilk katmanı, destekleri ve geçmeleri kontrol edin. Fiziksel baskı ve montaj denenmedi. Önce küçük bir geçme çifti basın.

Bu ayarlar depodaki hazır baskı dosyaları için geçerlidir. Kaynak betikleri yeniden çalıştırmak STL düzeltmelerini geri alabilir.
