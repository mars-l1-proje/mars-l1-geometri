"""Ek Belgeler E17'nin yeniden üretimi: yörünge ortalaması yerine 47 dakikalık ortalamalarla R_90.

Yazılma tarihi : 30.12.2026. Bu betik E17'deki tarife göre SONRADAN yazılmıştır. 18.11.2026'da kullanılan
                 swia_yuksek_cozunurluk.py, analiz_swia.py ve analiz_swia_ga.py dosyalarının kendisi değildir.
                 Claude (Anthropic) tarafından yazılmıştır.

Kullanım
  python3 swia_yeniden_uretim.py maven_upstream.txt
      Yörünge ortalamaları projede kullanılan dosyadan alınır (SHA-256: c6813cbe...f185e2).
  python3 swia_yeniden_uretim.py --zenodo drivers_merge_l2_hires.txt
      Yörünge ortalamaları, aynı veri setinin Zenodo'daki yüksek çözünürlüklü sürümünden hesaplanır
      (doi:10.5281/zenodo.11406464). Bu sürümde bazı yörüngeler eksiktir; sonuçlar E17'ye yakındır, aynı değildir.
Gerekli paketler: numpy, cdflib. SWIA dosyaları (yaklaşık 160 MB) yoksa NASA SPDF'ten swia_veri/ klasörüne indirilir.

Yöntem (1-3, 5 ve 6: E17'deki tarif; 4: aşağıdaki nota bakınız)
  1. SWIA L2 yerleşik momentler (4 s, MSO hız), Ocak 2016, Temmuz 2019 ve Ekim 2023.
  2. Her yörünge ortalamasının ±60 dakikası; kalite bayrağı iyi; hız farkı < %15; yön farkı < 15°.
  3. 1 dakikalık ortalamalar (en az 3 ölçüm).
  4. Yörünge içinde art arda 47 dakikalık bloklar (ilk geçerli dakikadan başlayarak).
  5. Radyal model Δ = d·v_dik/|v_x|; ölçülen yön modeli Δ = d·sqrt(v_y²+v_z²)/|v_x|; R = Δ/R_M + 1.
  6. R_90: her yörüngenin toplam ağırlığı eşit. Güven aralığı: 3 günlük bloklarla 1000 bootstrap.

Not: E17, 47 dakikalık ortalamanın nasıl alındığını yazmaz. 30.12.2026'da Ekim 2023 verisiyle dört ortalama
biçimi denenmiş ve E17 değerlerine en yakın olan (art arda bloklar) seçilmiştir. Bu nedenle E17 ile yakınlık
bağımsız bir doğrulama sayılmaz. Karşılaştırma için kullanılan "ort." değeri yörünge ortalamasının kendisidir.
"""
import datetime as dt
import glob
import hashlib
import os
import re
import sys
import urllib.request

import numpy as np

try:
    import cdflib
except ImportError:
    raise SystemExit('cdflib gerekli: pip install cdflib')

KLASOR = os.environ.get('SWIA_KLASOR', 'swia_veri')
KOK = 'https://spdf.gsfc.nasa.gov/pub/data/maven/swia/l2/onboardsvymom'
AYLAR = [(2016, 1, 'Oca 2016'), (2019, 7, 'Tem 2019'), (2023, 10, 'Eki 2023')]
PENCERE_DK, HIZ_FARKI, YON_FARKI, EN_AZ, BLOK_DK = 60, 0.15, 15.0, 3, 47
TEKRAR, TOHUM, GA_GUN = 1000, 7, 3

# Yalnız --zenodo seçeneği için: yörünge dönemi (saat) ve verisiz (enberi) evrenin ortası
KATLAMA = {(2016, 1): (4.5060, 0.79), (2019, 7): (3.6485, 0.12), (2023, 10): (3.6420, 0.95)}

AU, GM_S, GM_M = 149597870.700, 132712e6, 0.042828e6
A_KM, ECC, R_M = 1.52366231*AU, 0.09341233, 3389.5
VARPI, L0, P_GUN = 336.04084, 355.45332, 686.980
HILL = (GM_M/GM_S/3)**(1/3)
H = np.sqrt(GM_S*A_KM*(1 - ECC**2))
U0 = dt.datetime(1970, 1, 1)


def unix(t):
    return (t - U0).total_seconds()


def metin_oku(yol):
    """Sütunlar: zaman, n_p, n_alfa, |v|, vx, vy, vz (MSO), T_p, Bx, By, Bz."""
    s_ = []
    for s in open(yol, encoding='utf-8', errors='replace'):
        p = s.split()
        if len(p) >= 11 and '/' in p[0]:
            s_.append([unix(dt.datetime.strptime(p[0], '%Y-%m-%d/%H:%M:%S'))] + [float(x) for x in p[1:11]])
    return np.array(s_)


def yorungeler(X, yil, ay, zenodo):
    """Ayın yörünge ortalamaları: zaman, vx, vy, vz."""
    a = unix(dt.datetime(yil, ay, 1)); b = unix(dt.datetime(yil + ay//12, ay % 12 + 1, 1))
    x = X[(X[:, 0] >= a) & (X[:, 0] < b)]
    if not zenodo:
        g = (x[:, 1] > 0) & (x[:, 3] > 150) & (x[:, 3] < 1200) & (x[:, 4] < 0)
        return x[g][:, [0, 4, 5, 6]]
    donem, evre = KATLAMA[(yil, ay)]
    k = np.floor((x[:, 0] - a)/(donem*3600) - evre).astype(int)
    return np.array([x[k == j][:, [0, 4, 5, 6]].mean(axis=0) for j in np.unique(k)])


def swia_dosyalari(yil, ay):
    os.makedirs(KLASOR, exist_ok=True)
    kalip = os.path.join(KLASOR, f'mvn_swi_l2_onboardsvymom_{yil}{ay:02d}??_v*.cdf')
    gun_sayisi = (dt.date(yil + ay//12, ay % 12 + 1, 1) - dt.date(yil, ay, 1)).days
    if len(glob.glob(kalip)) < gun_sayisi:
        adres = f'{KOK}/{yil}/{ay:02d}/'
        sayfa = urllib.request.urlopen(adres).read().decode()
        for ad in sorted(set(re.findall(r'mvn_swi_l2_onboardsvymom_\d{8}_v\d+_r\d+\.cdf', sayfa))):
            yol = os.path.join(KLASOR, ad)
            if not os.path.exists(yol):
                urllib.request.urlretrieve(adres + ad, yol + '.part'); os.replace(yol + '.part', yol)
    d = sorted(glob.glob(kalip))
    if len(d) != gun_sayisi:
        print(f'UYARI: {yil}-{ay:02d} için {gun_sayisi} gün yerine {len(d)} dosya var.')
    return d


def swia_oku(dosyalar):
    t, v, q, ozet = [], [], [], hashlib.sha256()
    for yol in dosyalar:
        ozet.update(open(yol, 'rb').read())
        c = cdflib.CDF(yol)
        t.append(np.asarray(c.varget('time_unix'), float) + 2.0)      # örnek başlangıcı → 4 s'nin ortası
        v.append(np.asarray(c.varget('velocity_mso'), float))
        q.append(np.asarray(c.varget('quality_flag'), float))
    return np.concatenate(t), np.concatenate(v), np.concatenate(q), ozet.hexdigest()


def dakikalar(t, v, q, yor):
    """Bir yörünge ortalamasıyla tutarlı ölçümlerin 1 dakikalık ortalamaları."""
    m = (np.abs(t - yor[0]) <= PENCERE_DK*60) & (q >= 0.5)
    t, v = t[m], v[m]
    u = yor[1:4]; s0 = np.linalg.norm(u); s = np.linalg.norm(v, axis=1)
    with np.errstate(invalid='ignore', divide='ignore'):
        g = (np.abs(s/s0 - 1) < HIZ_FARKI) & (v @ u/(s*s0) > np.cos(np.radians(YON_FARKI)))
    t, v = t[g], v[g]
    if len(t) == 0:
        return np.array([]), np.empty((0, 3))
    dk, ters, n = np.unique(np.floor(t/60).astype(int), return_inverse=True, return_counts=True)
    ort = np.stack([np.bincount(ters, v[:, i])/n for i in range(3)], axis=1)
    return dk[n >= EN_AZ], ort[n >= EN_AZ]


def uzaklik(t):
    """Mars-L1 uzaklığı (km), Hill yaklaşımı ve Kepler hesabı."""
    M = np.radians((L0 - VARPI + 360/P_GUN*(t - unix(dt.datetime(2000, 1, 1, 12)))/86400) % 360)
    E = M
    for _ in range(50):
        E = E - (E - ECC*np.sin(E) - M)/(1 - ECC*np.cos(E))
    return HILL*A_KM*(1 - ECC*np.cos(E))


def yaricap(v, d, model, s=0.0):
    """Tam kapsama için gereken yarıçap (R_M); s: kaydırma (km, yalnız radyal model)."""
    v = np.atleast_2d(v)
    k = np.abs(HILL*H/np.abs(v[:, 0]) - s) if model == 'radyal' else d*np.hypot(v[:, 1], v[:, 2])/np.abs(v[:, 0])
    return k/R_M + 1


def aciklik(v):
    return np.degrees(np.arctan2(v[:, 1], -v[:, 0]))


def agirlikli_yuzdelik(x, w, p):
    o = np.argsort(x); x, w = x[o], w[o]
    return np.interp(p/100*w.sum(), np.cumsum(w) - 0.5*w, x)


def hazirla(Y):
    """Her yörünge için ölçekler: 'ort' (yörünge ortalaması), '47' (47 dk bloklar), '1' (1 dk)."""
    c = []
    for yor, dk, v in Y:
        d = uzaklik(yor[0]); b = (dk - dk[0])//BLOK_DK
        bl = np.array([v[b == j].mean(axis=0) for j in np.unique(b)])
        c.append(dict(t=yor[0], n=len(dk), d=d, ort=yor[None, 1:4], b47=bl, b1=v))
    return c


def r90(C, olcek, model, s=0.0):
    x = np.concatenate([yaricap(c[olcek], c['d'], model, s) for c in C])
    if olcek == 'ort':
        return np.percentile(x, 90)
    return agirlikli_yuzdelik(x, np.concatenate([np.full(len(c[olcek]), 1/len(c[olcek])) for c in C]), 90)


def degisim(C, olcek, model, s=0.0):
    return 100*(r90(C, olcek, model, s)/r90(C, 'ort', model, s) - 1)


def yon_dalgalanmasi(C):
    """47 dakikalık blokların düzlem içi yönünün, yörüngenin 1 dakikalık ortalamasından sapmasının rms değeri (°)."""
    f = np.concatenate([aciklik(c['b47']) - aciklik(c['b1'].mean(axis=0)[None]) for c in C])
    w = np.concatenate([np.full(len(c['b47']), 1/len(c['b47'])) for c in C])
    return np.sqrt((w*f**2).sum()/w.sum())


def guven(C):
    k = np.array([int(c['t']//(GA_GUN*86400)) for c in C]); gr = [np.where(k == j)[0] for j in np.unique(k)]
    rng = np.random.default_rng(TOHUM); s_ = []
    for _ in range(TEKRAR):
        B = [C[i] for j in rng.integers(0, len(gr), len(gr)) for i in gr[j]]
        s_.append([degisim(B, o, m) for o in ('b47', 'b1') for m in ('radyal', 'yön')])
    return np.percentile(s_, [2.5, 97.5], axis=0).T


def ana():
    arg = [a for a in sys.argv[1:] if a != '--zenodo']; zenodo = '--zenodo' in sys.argv
    if len(arg) != 1:
        raise SystemExit(__doc__)
    ham = open(arg[0], 'rb').read()
    print('Yörünge ortalamaları:', 'Zenodo 11406464 sürümünden hesaplandı' if zenodo else 'verilen dosyadan okundu')
    print(f'  {os.path.basename(arg[0])}  SHA-256 {hashlib.sha256(ham).hexdigest()}')
    X = metin_oku(arg[0]); hepsi = []
    def satir(ad, C):
        a = [r90(C, o, m) for m in ('radyal', 'yön') for o in ('ort', 'b47')]
        print(f'{ad:14s} {len(C):4d} / {sum(c["n"] for c in C):6d}   {a[0]:5.1f} -> {a[1]:5.1f} ({100*(a[1]/a[0]-1):+5.1f}%)'
              f'   {a[2]:5.1f} -> {a[3]:5.1f} ({100*(a[3]/a[2]-1):+5.1f}%)   {yon_dalgalanmasi(C):.2f}')
    bilgi = []; tablo = []
    for yil, ay, ad in AYLAR:
        yor = yorungeler(X, yil, ay, zenodo); d = swia_dosyalari(yil, ay); t, v, q, ozet = swia_oku(d)
        Y = [(y, *dakikalar(t, v, q, y)) for y in yor]; Y = [y for y in Y if len(y[1])]
        bilgi.append(f'  {ad}: {len(d)} SWIA dosyası, birleşik SHA-256 {ozet}; yörünge ortalaması {len(yor)}, SWIA verisi bulunan {len(Y)}')
        C = hazirla(Y); tablo.append((ad, C)); hepsi += C
    print('\n'.join(bilgi))
    print('\nAy             Yör. / 1 dk     R_90 radyal, ort. -> 47 dk    R_90 ölçülen yön, ort. -> 47 dk   Yön dalg. (°)')
    for ad, C in tablo: satir(ad, C)
    satir('Üç ay birlikte', hepsi)
    G = guven(hepsi)
    adlar = ['47 dk, radyal', '47 dk, ölçülen yön', '1 dk, radyal', '1 dk, ölçülen yön']
    nokta = [degisim(hepsi, o, m) for o in ('b47', 'b1') for m in ('radyal', 'yön')]
    print('\nR_90 değişimi, üç ay birlikte (%95 GA, 3 günlük bloklar)')
    for a, n, g in zip(adlar, nokta, G): print(f'  {a:20s} {n:+5.1f}%  [{g[0]:+.1f}; {g[1]:+.1f}]')
    s = 65750.0
    print(f'\nKaydırılmış kalkan (s = 65 750 km), radyal R_90: {r90(hepsi, "ort", "radyal", s):.2f} -> {r90(hepsi, "b47", "radyal", s):.2f} R_M')
    print('\nEk Belgeler Tablo E17 (18.11.2026, özgün hesap):')
    print('  Oca 2016  146 / 17058  23,6 -> 23,6 (+%0,1)  35,8 -> 41,3 (+%15)  0,90')
    print('  Tem 2019  198 / 20546  24,4 -> 25,8 (+%5,4)  36,6 -> 52,4 (+%43)  1,31')
    print('  Eki 2023  199 / 17139  23,6 -> 24,6 (+%4,1)  40,9 -> 52,2 (+%28)  1,47')
    print('  Üç ay     543 / 54743  23,9 -> 24,6 (+%3,0 [1,4; 5,3])  37,7 -> 49,0 (+%30 [22; 42])  1,28')
    print('  1 dk: radyal +%2,9 [1,2; 5,2], ölçülen yön +%42 [31; 58]; kaydırılmış 5,65 -> 6,30 R_M')
    print('\nÇalıştırma zamanı:', dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
          '| numpy', np.__version__, '| cdflib', getattr(cdflib, '__version__', '?'))


if __name__ == '__main__':
    ana()
