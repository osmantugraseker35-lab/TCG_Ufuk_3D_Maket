[English](#english) · [Türkçe](#turkce)

![genel](render_genel.png)

## Images · Görseller

![sancak](render_yan.png)
![iskele](render_iskele.png)
![ön](render_on.png)
![arka](render_arka.png)
![üst](render_ust.png)
![stand](render_stand.png)
![parçalar](render_parcalar.png)
![montaj kesiti](render_montaj.png)
![üst yapı](render_yakin_ust_yapi.png)
![kıç](render_yakin_kic.png)
![stand yazısı](render_yakin_yazi.png)

<a id="english"></a>

# TCG Ufuk (A-591), about 1:569 3D-printable model

> **Before printing** · [Current per-part settings and 3MF files](BASKI.md). If the orientation, support or brim advice below differs, use the current table.

> A personal, fan-made model. It is not connected with the Naval Forces, SSB, STM, the shipyard or any other organisation.
> Exterior only. Do not use it as technical data or reference.

## Size

| | Real | Model |
|---|---|---|
| Length | 99.5 m | 175 mm |
| Beam | 14.4 m | 25.3 mm |
| Waterline to mast tip | not published | 62.5 mm |
| Underwater depth | 3.6 m | 6.3 mm |

Stand 136 × 34 mm. Total height with the stand is about 77 mm.

## Parts

| File | Part | Print orientation | Size (mm) | Suggested colour |
|---|---|---|---|---|
| `1_alt_govde.stl` | underwater hull, propellers, rudders | upside down, waterline on the bed | 160.7 × 24.6 × 6.3 | red, propellers bronze |
| `2_ust_govde.stl` | hull, foredeck, helicopter deck | waterline on the bed | 175 × 25.3 × 24.5 | grey, deck dark grey |
| `3_ust_yapi.stl` | superstructure, bridge, domes, antennas | deck face on the bed | 93.3 × 25.3 × 25.5 | grey, domes light grey |
| `4_ana_direk.stl` | main mast | base on the bed | 13.4 × 15.5 × 40.7 | grey |
| `5_baca_evi.stl` | middle superstructure | base on the bed | 15.3 × 11.5 × 9.8 | grey |
| `6_kic_direk.stl` | aft mast | base on the bed | 7.4 × 9.5 × 15.4 | grey, top bar dark |
| `7_bayrak.stl` | flag staff and flag | lying down | 9.9 × 15.2 × 2 | grey, flag red and white |
| `8_govde_kamalari.stl` | two keys joining the two hulls | lying down | 23 × 8 × 5.4 | any |
| `9_stand.stl` | stand with two cradles | base on the bed | 136 × 34.4 × 10.7 | black, lettering white |

The largest part is 175 mm; it fits a 180 × 180 bed parallel to the axis. No room is left for a brim.

## Print settings

0.4 mm nozzle, 0.12 mm layers, 3 perimeters, 15% infill, no supports. Socket ceilings are bridges of at most 8 mm.
For the whip antennas (2 mm at the bottom, 1.2 mm at the tip) and mast tips, keep layer cooling on and print slowly.

## Assembly

Dry fit first, then use a little glue.

1. Seat the two keys in the slots of `1_alt_govde`. The long one (12 × 6) goes toward the bow, the nearly square one (8 × 8) toward the stern.
2. Put `2_ust_govde` onto the keys.
3. Seat `3_ust_yapi` on the two pins on the deck.
4. Fit `4_ana_direk`, `5_baca_evi` and `6_kic_direk` onto the pins on the superstructure. The pin sections differ, so they do not fit the wrong place or backwards.
5. Push the `7_bayrak` pin into the socket at the stern. The flag faces aft.
6. Seat the ship on the pins of `9_stand`.

Pin clearance is 0.13 mm per side, 0.15 mm on the stand.

## Estimates

- Heights and the positions of superstructure, masts, domes, hatches and openings were measured by eye from side photos. Expect errors of a metre or two.
- Widths across the ship (masts, bridge, how far out the domes sit) are guesses because there is no clear front view.
- Helicopter deck markings are representative.
- The underwater hull, propellers, rudders and small deck fittings are representative.
- Lattice antennas were simplified to double cones.
- On the real ship the flag can appear in different places at ceremonies and at sea; on the model it was put on the stern staff.

## Sources

- [Photo in the STM gallery (starboard)](https://www.stm.com.tr/uploads/images/projeler/test-ve-egitim-gemisi/1751282934_tcg-ufuk-gallery-1.jpg)
- [Wikipedia, TCG Ufuk](https://en.wikipedia.org/wiki/TCG_Ufuk)
- Port view: photo by Oğuz Eroğuz (in image search)
- Length and beam: delivery infographic dated 14 January 2022 (in image search)

## Regenerating the files

```
python ufuk.py .
blender --background --factory-startup --python ufuk_blender.py -- .
```

Made by [osmantugraseker35-lab](https://github.com/osmantugraseker35-lab) and [Slimoo-Official](https://github.com/Slimoo-Official).

Code is MIT (`LICENSE`), models and images are CC BY 4.0 (`LICENSE-MODELS`).

---

<a id="turkce"></a>

# TCG Ufuk (A-591), yaklaşık 1:569 3D baskı maketi

> **Baskı öncesi** · [Güncel parça ayarları ve 3MF dosyaları](BASKI.md). Aşağıdaki yön, destek veya kenarlık önerileri farklıysa güncel tabloyu kullanın.

> Kişisel, hayran yapımı bir maket. Deniz Kuvvetleri, SSB, STM, tersane ya da başka bir kurumla bağlantısı yoktur.
> Yalnız dış görünüş vardır. Teknik veri ya da referans olarak kullanılmamalıdır.

## Ölçüler

| | Gerçek | Maket |
|---|---|---|
| Boy | 99,5 m | 175 mm |
| En | 14,4 m | 25,3 mm |
| Su hattından direk ucuna | yayınlanmadı | 62,5 mm |
| Su altı derinliği | 3,6 m | 6,3 mm |

Stand 136 × 34 mm. Standla toplam yükseklik yaklaşık 77 mm.

## Parçalar

| Dosya | Parça | Baskı yönü | Boyut (mm) | Renk önerisi |
|---|---|---|---|---|
| `1_alt_govde.stl` | su altı gövdesi, pervaneler, dümenler | ters, su hattı tablada | 160,7 × 24,6 × 6,3 | kırmızı, pervaneler bronz |
| `2_ust_govde.stl` | gövde, baş güverte, helikopter güvertesi | su hattı tablada | 175 × 25,3 × 24,5 | gri, güverte koyu gri |
| `3_ust_yapi.stl` | üst yapı, köprüüstü, kubbeler, antenler | güverte yüzü tablada | 93,3 × 25,3 × 25,5 | gri, kubbeler açık gri |
| `4_ana_direk.stl` | ana direk | tabanı tablada | 13,4 × 15,5 × 40,7 | gri |
| `5_baca_evi.stl` | orta üst yapı | tabanı tablada | 15,3 × 11,5 × 9,8 | gri |
| `6_kic_direk.stl` | kıç direği | tabanı tablada | 7,4 × 9,5 × 15,4 | gri, üst çubuk koyu |
| `7_bayrak.stl` | gönder ve bayrak | yatık | 9,9 × 15,2 × 2 | gri, bayrak kırmızı beyaz |
| `8_govde_kamalari.stl` | iki gövdeyi birleştiren iki kama | yatık | 23 × 8 × 5,4 | herhangi |
| `9_stand.stl` | iki beşikli stand | tabanı tablada | 136 × 34,4 × 10,7 | siyah, yazı beyaz |

En büyük parça 175 mm; 180 × 180 tablaya eksene paralel sığar. Etek (brim) için yer kalmaz.

## Baskı ayarı

0,4 mm uç, 0,12 mm katman, 3 çevre, %15 dolgu, destek yok. Yuva tavanları en çok 8 mm köprüdür.
Kamçı antenler (dipte 2 mm, uçta 1,2 mm) ve direk uçları için katman soğutması açık olsun, baskı yavaş yapılsın.

## Montaj

Önce kuru deneyin, sonra az yapıştırıcı kullanın.

1. İki kamayı `1_alt_govde` yuvalarına oturtun. Uzun olan (12 × 6) baş tarafa, kareye yakın olan (8 × 8) kıç tarafa gider.
2. `2_ust_govde` parçasını kamaların üstüne geçirin.
3. `3_ust_yapi` parçasını güvertedeki iki pime oturtun.
4. `4_ana_direk`, `5_baca_evi`, `6_kic_direk` parçalarını üst yapıdaki pimlere takın. Pimlerin kesitleri farklıdır, yanlış yere ya da ters oturmaz.
5. `7_bayrak` pimini kıçtaki yuvaya sokun. Bayrak kıça doğru bakar.
6. Gemiyi `9_stand` pimlerine oturtun.

Pim boşluğu yan başına 0,13 mm, standda 0,15 mm.

## Tahmin edilenler

- Yükseklikler, üst yapı, direkler, kubbeler, kapak ve açıklıkların yerleri yan fotoğraflardan göz kararı ölçüldü. Bir iki metrelik hata beklenmelidir.
- Enine genişlikler (direkler, köprüüstü, kubbelerin yana uzaklığı) net bir önden görünüş olmadığı için tahmindir.
- Helikopter güvertesi işaretleri temsilidir.
- Su altı gövdesi, pervaneler, dümenler ve güverte üstü küçük donanım temsilidir.
- Kafes antenler çift koni olarak sadeleştirildi.
- Bayrak gerçek gemide törende ve seyirde farklı yerlerde görülebilir; maketde kıç gönderine kondu.

## Kaynaklar

- [STM galerisindeki fotoğraf (sancak)](https://www.stm.com.tr/uploads/images/projeler/test-ve-egitim-gemisi/1751282934_tcg-ufuk-gallery-1.jpg)
- [Wikipedia, TCG Ufuk](https://en.wikipedia.org/wiki/TCG_Ufuk)
- İskele görünüşü: Oğuz Eroğuz'un fotoğrafı (görsel aramada)
- Boy ve en: 14 Ocak 2022 tarihli teslim infografiği (görsel aramada)

## Dosyaları yeniden üretmek

```
python ufuk.py .
blender --background --factory-startup --python ufuk_blender.py -- .
```

Yapanlar: [osmantugraseker35-lab](https://github.com/osmantugraseker35-lab) ve [Slimoo-Official](https://github.com/Slimoo-Official).

Kod MIT (`LICENSE`), modeller ve görseller CC BY 4.0 (`LICENSE-MODELS`).
