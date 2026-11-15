# OMNI (1 AU) KÖR KONTROL DENEYİ – v4
# Ön kayıt: OMNI_ON_KAYIT_v4.txt (danışmana gönderildikten SONRA çalıştırın).
# Colab'da tek hücre olarak ya da bilgisayarda "python3 omni_kontrol_v4.py" ile çalışır.
# Veri: omni/ klasöründeki omni2_2014.dat … omni2_2025.dat (yoksa indirmeyi dener).
# v3'e göre: işaret ve aberasyon belgeye göre sabit (otomatik çevirme yok); Wind = kod 52 (51 ayrı satır), ACE = kod 71;
# sınıflandırma nokta tahminleriyle, güven aralıkları ayrıca; sıcaklık grupları her veri setinin kendi dağılımından.
import os, sys, hashlib, datetime as dt, numpy as np, urllib.request

KLASOR = os.environ.get('OMNI_KLASOR', 'omni')
YILLAR = range(2014, 2026)
ADRESLER = ['https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_{}.dat',
            'https://cdaweb.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_{}.dat']
MAVEN = dict(egim=6.09, yavas=-5.46, hizli=10.62, ofset=(-1.15, -0.44, +0.92))   # maven_referans.py
B_TEKRAR, TOHUM, BLOK_GUN, EN_AZ_SAAT = 500, 7, 27.0, 2000

os.makedirs(KLASOR, exist_ok=True)
satirlar = []
for y in YILLAR:
    yol = os.path.join(KLASOR, f'omni2_{y}.dat')
    if not os.path.exists(yol):
        for adr in ADRESLER:
            try:
                urllib.request.urlretrieve(adr.format(y), yol); break
            except Exception as hata:
                print(y, 'indirilemedi:', adr.format(y), '→', repr(hata))
                if os.path.exists(yol): os.remove(yol)
    if not os.path.exists(yol):
        print(f'{y}: dosya yok. Tarayıcıdan indirip {KLASOR}/ klasörüne koyun.'); continue
    ham = open(yol, 'rb').read()
    print(y, f'{len(ham):>9d} bayt  SHA-256: {hashlib.sha256(ham).hexdigest()[:16]}')
    for s in ham.decode(errors='replace').splitlines():
        p = s.split()
        if len(p) < 27: continue
        # sözcük no (1'den): 1 yıl, 2 gün, 3 saat, 6 plazma kaynağı, 23 T(K), 24 n, 25 V, 26 φ, 27 θ
        satirlar.append([float(p[i]) for i in (0, 1, 2, 5, 22, 23, 24, 25, 26)])
if not satirlar: raise SystemExit('Hiç OMNI verisi okunamadı.')

X = np.array(satirlar); yil, gun, saat, arac, T, n, V, phiV, thV = X.T
g = (V < 9000) & (np.abs(phiV) < 900) & (np.abs(thV) < 900) & (T < 9e6) & (T > 0)
t_gun = np.array([(dt.date(int(a), 1, 1) - dt.date(2014, 1, 1)).days for a in yil]) + gun - 1 + saat/24
V, T, arac, t_gun = V[g], T[g], arac[g].astype(int), t_gun[g]
phiV, thV = np.radians(phiV[g]), np.radians(thV[g])

# Ön kayıt madde 3: işaret OMNI belgesindeki tanımdan (ow_data.html, dipnot 1); veriye bakılarak DEĞİŞTİRİLMEZ.
Vx = -V*np.cos(thV)*np.cos(phiV)
Vy = +V*np.cos(thV)*np.sin(phiV)
# Aberasyon girdi verilerinde çıkarılmıştır (HROdocum.html) → kalıntı D = Vy; 29,78 km/s yeniden çıkarılmaz.
D = Vy
ofset = np.degrees(np.arctan2(Vy, -Vx))
print(f'\nGeçerli saatlik ölçüm: {len(V)}')
kodlar, sayi = np.unique(arac, return_counts=True)
print('Plazma kaynak kodları (52 Wind tanımlayıcı, 51 Wind KP, 71 ACE):', dict(zip(kodlar.tolist(), sayi.tolist())))

SETLER = [('Wind (52, Faraday kabı) – ANA', arac == 52), ('ACE (71, elektrostatik analizör) – ANA', arac == 71),
          ('Wind KP (51) – yalnız bilgi', arac == 51)]

# Önceden belirlenmiş tutarlılık denetimi: |ortalama Vy| > 15 km/s ise analiz durur, düzeltme yapılmaz.
for ad, m in SETLER[:2]:
    if m.sum() == 0: continue
    print(f'{ad}: ortalama Vy = {Vy[m].mean():+.2f} km/s')
    if abs(Vy[m].mean()) > 15:
        raise SystemExit('DURDURULDU: ortalama Vy belgeyle çelişiyor (|Vy| > 15 km/s). Otomatik düzeltme YAPILMAZ; '
                         'danışmanla incelenip ön kayıttan sapma olarak raporlanacaktır (ön kayıt madde 3).')

blok = np.floor(t_gun/BLOK_GUN).astype(int)

def degerler(idx):
    """Nokta tahminleri: A eğimi, D(300–350), D(≥550), üç sıcaklık grubunun açı kayması (gruplar bu setin kendi dağılımından)."""
    v, d, o, t = V[idx], D[idx], ofset[idx], T[idx]
    egim = np.polyfit(v, d, 1)[0]*100
    y_ = d[(v >= 300) & (v < 350)].mean(); h_ = d[v >= 550].mean()
    grp = np.digitize(t, np.percentile(t, [100/3, 200/3]))
    return np.array([egim, y_, h_] + [o[grp == j].mean() for j in range(3)])

def siniflandir(x):
    egim, y_, h_, o0, o1, o2 = x
    kA = 'P' if (egim >= 3 and y_ < 0 < h_) else ('I' if abs(egim) < 1.5 else 'P+I')
    fark = o2 - o0
    kB = 'P' if (fark >= 1.0 and o0 < o1 < o2) else ('I' if abs(fark) < 0.5 else 'P+I')
    return kA, kB

def rapor(m, ad):
    print(f'\n=== {ad}  (N = {m.sum()} saat) ===')
    if m.sum() < EN_AZ_SAAT:
        print('   Yetersiz veri: karar verilmez (ön kayıt madde 5).'); return ('yetersiz', 'yetersiz')
    idx = np.where(m)[0]; x = degerler(idx); kA, kB = siniflandir(x)        # SINIFLANDIRMA: yalnız nokta tahmini
    bl = [idx[blok[idx] == b] for b in np.unique(blok[idx])]
    rng = np.random.default_rng(TOHUM)
    bs = np.array([degerler(np.concatenate([bl[i] for i in rng.integers(0, len(bl), len(bl))])) for _ in range(B_TEKRAR)])
    ga = lambda a: np.percentile(a, [2.5, 97.5])                               # GÜVEN ARALIĞI: yalnız raporlama
    e_ga, y_ga, h_ga = ga(bs[:, 0]), ga(bs[:, 1]), ga(bs[:, 2])
    print(f'A) Eğim: {x[0]:+.2f} km/s / 100 km/s [%95 GA {e_ga[0]:+.2f}, {e_ga[1]:+.2f}]   (MAVEN +{MAVEN["egim"]})')
    print(f'   D(300–350): {x[1]:+.2f} [{y_ga[0]:+.2f}, {y_ga[1]:+.2f}]   D(≥550): {x[2]:+.2f} [{h_ga[0]:+.2f}, {h_ga[1]:+.2f}] km/s'
          f'   (MAVEN {MAVEN["yavas"]} / +{MAVEN["hizli"]})')
    print(f'   A sınıfı (nokta tahmini ve ön kayıt eşikleri): {kA}')
    for j, ad_ in enumerate(['soğuk', 'orta ', 'sıcak']):
        lo, hi = ga(bs[:, 3+j]); print(f'B) {ad_}: {x[3+j]:+.2f}° [%95 GA {lo:+.2f}, {hi:+.2f}]   (MAVEN {MAVEN["ofset"][j]:+.2f}°)')
    fark = x[5] - x[3]; f_ga = ga(bs[:, 5] - bs[:, 3])
    print(f'   sıcak − soğuk = {fark:+.2f}° [%95 GA {f_ga[0]:+.2f}, {f_ga[1]:+.2f}]   (MAVEN +2,07°);'
          f'  sıralama soğuk<orta<sıcak: {"evet" if x[3] < x[4] < x[5] else "hayır"}')
    print(f'   B sınıfı (nokta tahmini ve ön kayıt eşikleri): {kB}')
    esikler = [e for e in (0.5, 1.0, -0.5) if f_ga[0] <= e <= f_ga[1]]
    if esikler: print(f'   Not: güven aralığı şu eşik(ler)i içeriyor: {esikler} (sınıf değişmez; belirsizlik olarak raporlanır).')
    return kA, kB

kararlar = {ad: rapor(m, ad) for ad, m in SETLER}

# Ortalama almanın etkisi (v1 madde 5), yalnız ana setlerde
ana = (arac == 52) | (arac == 71)
pencere = np.floor(t_gun[ana]*24/4 + 1e-6).astype(int)
u, ters = np.unique(pencere, return_inverse=True); sayi4 = np.bincount(ters)
ort4 = np.bincount(ters, ofset[ana])/sayi4; tam = sayi4 >= 3
if tam.sum() >= 10:
    s1, s4 = ofset[ana].std(), ort4[tam].std()
    print(f'\nYön dağılımının standart sapması: saatlik {s1:.2f}°, 4 saatlik ortalamalarda {s4:.2f}°;'
          f' bastırılan dalgalanma {np.sqrt(max(s1**2 - s4**2, 0)):.2f}°')

YORUM = {('P', 'P'): 'İlişki farklı ölçüm tekniklerinde de görülmektedir; fiziksel bir kökenle uyumludur ancak bunu kanıtlamaz.',
         ('I', 'P'): 'Ölçüm tekniğiyle (elektrostatik analizör) ilişkili bir açıklamayla uyumlu olabilir; ancak bunu kanıtlamaz.',
         ('I', 'I'): "İlişki 1 AU'da belirlenen eşiklerle saptanmamıştır; bu, Mars'taki kaymanın nedenini açıklamaz."}
w, a = kararlar[SETLER[0][0]][1], kararlar[SETLER[1][0]][1]
print('\nÖZET (A sınıfı / B sınıfı):')
for k_, v_ in kararlar.items(): print(f'  {k_:40s} {v_[0]:8s} / {v_[1]}')
print('Ön kayıt madde 6 yorumu (B testi, Wind 52 ve ACE 71):',
      YORUM.get((w, a), 'P+I / karışık: olası açıklamalar birlikte ve kesin ifade kullanılmadan raporlanır.'))
print("Ölçülen yön sonuçları her durumda keşifsel (K) düzeyde kalır.")
print('Çalıştırma zamanı:', dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'))
