# Mars L1 Manyetik Kalkan Fikrinin Geometrik Kapsama Sınırları

Bu depo, TÜBİTAK 2204-A proje raporu **"Mars L1 Manyetik Kalkan Fikrinin Geometrik Kapsama Sınırları ve Gereksinimlerinin MAVEN Verileriyle İncelenmesi"** için yapılan hesapların kodunu, testlerini ve şekillerini içerir. Amaç, rapordaki her sayının başkaları tarafından yeniden üretilebilmesidir.

Başvuru sürümü **v1.0** etiketidir (Releases bölümü). Sonradan yapılan düzeltmeler yeni sürüm olarak eklenir.

## İçerik

| Dosya / klasör | Açıklama |
|---|---|
| `Mars_L1_Hesaplar.ipynb` | Bütün hesaplar, otomatik testler, belirsizlik analizleri ve şekiller (bölüm 1–15). Çıktılar dosyanın içindedir. |
| `Mars_L1_Cekirdek_Hesap.xlsx` | Çekirdek formüllerin not defterinden bağımsız hesap tablosu (raporun Ek E8 bölümü). |
| `tests/test_model.py` | Not defterinden bağımsız 6 temel test. |
| `omni/OMNI_ON_KAYIT_v4.txt` | Sonraki aşamadaki OMNI kontrolünün güncel ön kaydı (v4): tahminler ve karar kuralları, OMNI verisi açılmadan önce yazılmıştır. Danışman yorumlarıyla netleştirilmiştir; tahminler ve sayısal eşikler v3 ile aynıdır (Ek E9). |
| `omni/OMNI_ON_KAYIT_v3.txt` | Ön kaydın danışmana e-postayla gönderilen sürümü (15.11.2026). |
| `omni/OMNI_on_kayit.txt` | Ön kaydın ilk sürümü (v1); A testi eşikleri buradan gelir. |
| `omni/omni_kontrol_v4.py` | OMNI kontrolünün kodu (v4, güncel). OMNI kontrolü projenin sonraki aşamasıdır; kod bu aşamada çalıştırılacaktır. |
| `omni/omni_kontrol_v3.py` | Kodun önceki sürümü (kullanılmaz; v4'teki düzeltmeler için bkz. ön kayıt v4). |
| `omni/maven_referans.py` | Ön kayıttaki MAVEN referans değerlerini yeniden hesaplar. |
| `sekiller/` | Not defterinin ürettiği şekiller ve animasyon. |
| `requirements.txt` | Gerekli Python paketleri ve test edilen sürümler. |
| `SHA256SUMS` | Dosyaların ve kullanılan MAVEN veri dosyasının SHA-256 özetleri. |

## Çalıştırma (Google Colab)

1. `Mars_L1_Hesaplar.ipynb` dosyasını Colab'da açın.
2. MAVEN verisini indirin: <https://homepage.physics.uiowa.edu/~jhalekas/drivers.html> (yörünge ortalamalı "upstream driver" dosyası). Veri bu depoda yeniden dağıtılmamıştır.
3. İndirilen dosyanın SHA-256 özetini `SHA256SUMS` içindeki değerle karşılaştırın (Colab'da `!sha256sum dosya.txt`). Değer farklıysa veri sayfası güncellenmiş olabilir ve sonuçlar küçük farklar gösterebilir.
4. `Mars_L1_Cekirdek_Hesap.xlsx` dosyasını not defteriyle aynı klasöre yükleyin (bölüm 15 için).
5. **Çalışma zamanı → Tümünü çalıştır.** MAVEN bölümünde dosya yükleme penceresi açılır.
6. Rastgele işlemler (bootstrap, Monte Carlo, Sobol) sabit tohumla yapıldığından her çalıştırmada aynı sonuçlar elde edilir.

Testler için: `pip install -r requirements.txt` ve ardından `pytest -q tests`.

## Veri ve atıf

MAVEN SWIA/MAG verisi kullanılırken veri sayfasının istediği kaynaklar: Halekas vd. (2015; SWIA aracı), Connerney vd. (2015; MAG aracı) ve Halekas vd. (2017; seçme algoritması). OMNI verisi: NASA GSFC/SPDF OMNIWeb; King ve Papitashvili (2005). Tam künyeler proje raporunun Kaynaklar bölümündedir.

## Yapay zekâ kullanımı

Kodların ilk taslakları ve son kontrolleri bir üretken yapay zekâ aracı (Claude, Anthropic) desteğiyle yapılmıştır. Ayrıntılar proje raporundaki Yapay Zeka Araçları Kullanım Beyanı'ndadır.

## Lisans

Kod MIT lisansıyla paylaşılır (`LICENSE`). Şekiller ve metinler CC BY 4.0 ile paylaşılır.
