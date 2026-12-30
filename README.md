[README-2.md](https://github.com/user-attachments/files/36999650/README-2.md)
# Mars L1 Manyetik Kalkan Fikrinin Geometrik Kapsama Sınırları

Bu depo, **"Mars L1 Manyetik Kalkan Fikrinin Geometrik Kapsama Sınırları ve Gereksinimlerinin MAVEN Verileriyle İncelenmesi"** başlıklı TÜBİTAK 2204-A projesinin hesap kodlarını, testlerini, OMNI ön kaydını ve şekillerini içerir. Amaç, rapordaki hesapların başkaları tarafından yeniden üretilebilmesidir.

Başvuru sürümü **v1.1** etiketidir (Releases bölümü). v1.0, 15.11.2026 tarihli önceki sürümdür.

## Ana sonuçlar

| Büyüklük | Değer |
|---|---|
| Yanal kayma (400 km/s) | 65 108 km (19,2 Mars yarıçapı, R_M) |
| Ölçümlerin %90'ında tam kapsama için gereken yarıçap, radyal model | 25,5 R_M [%95 GA 24,5–26,8] |
| Aynı koşul, 65 750 km kaydırılmış kalkan, radyal model | 7,0 R_M [6,5–7,5] |
| Aynı koşul, ölçülen yön modeli (keşifsel üst değer): L1'de / kaydırılmış | 41,2 / 31,8 R_M |

Sonuçlar yalnız geometrik kapsama koşuluna aittir. Kalkanın plazma fiziği ve koruma etkinliği modellenmemiştir.

## İçerik

| Dosya / klasör | Açıklama |
|---|---|
| `Mars_L1_Hesaplar.ipynb` | Model, 15 otomatik test, MAVEN çözümlemesi, belirsizlik ve kaydırma hesapları, şekiller. Çıktılar dosyanın içindedir. |
| `Mars_L1_Cekirdek_Hesap.xlsx` | Çekirdek formüllerin ayrı hesap tablosu (Ek Belgeler E7). |
| `tests/test_model.py` | Not defterinden ayrı çalışan 6 temel test. |
| `omni/OMNI_ON_KAYIT_v4.txt` | OMNI testinin geçerli ön kaydı (15.11.2026; Ek Belgeler E8). |
| `omni/OMNI_ON_KAYIT_v3.txt`, `omni/OMNI_on_kayit.txt` | Ön kaydın önceki sürümleri. |
| `omni/omni_kontrol_v4.py` | OMNI testinin 18.11.2026'da çalıştırılan kodu. |
| `omni/omni_kontrol_v3.py` | Kodun önceki sürümü (kullanılmamıştır). |
| `omni/omni_cikti_2026-11-18.txt` | OMNI testinin ham çıktısı. |
| `omni/maven_referans.py` | Ön kayıttaki MAVEN referans değerlerini hesaplar. |
| `swia/swia_yuksek_cozunurluk.py` | Üç örnek ayın yüksek çözünürlüklü SWIA verisini indirir ve seçer (Ek Belgeler E17). |
| `swia/analiz_swia.py`, `swia/analiz_swia_ga.py` | Yüksek çözünürlük çözümlemesi ve güven aralıkları (Ek Belgeler E17). |
| `sekiller/` | Not defterinin ürettiği şekiller ve animasyon. Dosya adlarındaki numaralar rapordaki şekil numaralarıyla aynı değildir. |
| `requirements.txt` | Gerekli Python paketleri. |
| `SHA256SUMS` | Dosyaların ve kullanılan MAVEN veri dosyasının SHA-256 özetleri. |

## Çalıştırma (Google Colab)

1. `Mars_L1_Hesaplar.ipynb` dosyasını Colab'da açın.
2. Yörünge ortalamalı MAVEN "upstream driver" dosyasını indirin: <https://homepage.physics.uiowa.edu/~jhalekas/drivers.html>. Veri bu depoda yeniden dağıtılmamıştır.
3. Dosyanın SHA-256 özetini `SHA256SUMS` içindeki değerle karşılaştırın. Farklıysa veri güncellenmiş olabilir ve sonuçlar değişebilir.
4. `Mars_L1_Cekirdek_Hesap.xlsx` dosyasını not defteriyle aynı klasöre yükleyin.
5. **Çalışma zamanı → Tümünü çalıştır** seçeneğini kullanın. MAVEN bölümünde dosya yükleme penceresi açılır.

Rastgele işlemlerde sabit tohum kullanılmıştır. Testler için:

    pip install -r requirements.txt
    pytest -q tests

## Veri ve atıf

- MAVEN SWIA/MAG: Halekas vd. (2015, 2017); Connerney vd. (2015).
- OMNI: NASA GSFC/SPDF OMNIWeb; King ve Papitashvili (2005).

Tam künyeler proje raporunun Kaynaklar bölümündedir.

## Yapay zekâ kullanımı

**Kullanılan araç:** Claude (Anthropic), Opus 5.5, Ekim–Aralık 2026.

- **Metin:** Raporda bazı paragrafların kısaltılıp yeniden düzenlenmesi, son yazım kontrolü ve Ek Belgeler E7'deki elle hesap adımlarının temize çekilmesi.
- **Kod:** Kodların ilk taslakları ve son kontrolleri.

**İnsan müdahalesi:** Projenin kapsamı, aşamalı yaklaşımı ve sonuçların hangi sınırlar içinde yorumlanacağı belirlendikten sonra raporun ilk taslağı öğrenci tarafından yazılmıştır. Çekirdek hesap öğrenci tarafından elle yeniden yapılmıştır.

## Lisans

Kod MIT lisansıyla (`LICENSE`), şekiller ve metinler CC BY 4.0 ile paylaşılır.
