# OMNI (1 AU) KÖR KONTROL DENEYİ – v3
# Ön kayıt: OMNI_ON_KAYIT_v3.txt (danışmana e-postayla gönderildikten SONRA çalıştırın).
# Colab'da tek hücre olarak ya da bilgisayarda "python3 omni_kontrol_v3.py" ile çalışır.
# Veri: omni/ klasöründeki omni2_2014.dat … omni2_2025.dat (yoksa indirmeyi dener).
# v1'e göre eklenenler: (B) proton sıcaklığı grupları, (C) Wind ve ACE ayrı ayrı, işaret kuralının otomatik denetimi.
import os, hashlib, datetime as dt, numpy as np, urllib.request

KLASOR = os.environ.get('OMNI_KLASOR', 'omni')
YILLAR = range(2014, 2026)
ADRESLER = ['https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_{}.dat',
            'https://cdaweb.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_{}.dat']
VE = 29.78                      # Dünya ortalama yörünge hızı, km/s (NASA Earth Fact Sheet)
MAVEN = dict(egim=6.09, yavas=-5.46, hizli=10.62, ofset=(-1.15, -0.44, +0.92))   # maven_referans.py ile hesaplanmıştır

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
        # sözcük no (1'den): 1 yıl, 2 gün, 3 saat, 6 plazma aracı, 23 T(K), 24 n, 25 V, 26 φ, 27 θ
        satirlar.append([float(p[i]) for i in (0, 1, 2, 5, 22, 23, 24, 25, 26)])
if not satirlar: raise SystemExit('Hiç OMNI verisi okunamadı.')

X = np.array(satirlar); yil, gun, saat, arac, T, n, V, phiV, thV = X.T
g = (V < 9000) & (np.abs(phiV) < 900) & (np.abs(thV) < 900) & (T < 9e6) & (T > 0)
t_gun = np.array([(dt.date(int(a), 1, 1) - dt.date(2014, 1, 1)).days for a in yil]) + gun - 1 + saat/24
V, T, arac, t_gun = V[g], T[g], arac[g], t_gun[g]
phiV, thV = np.radians(phiV[g]), np.radians(thV[g])
Vx = -V*np.cos(thV)*np.cos(phiV); Vy = V*np.cos(thV)*np.sin(phiV)
print(f'\nGeçerli saatlik ölçüm: {len(V)}  (V, açılar ve sıcaklık dolu)')

# İşaret ve aberasyon denetimi (ön kayıt madde 3)
ort = Vy.mean()
aberasyon_var = abs(ort) > 15
isaret = np.sign(ort) if aberasyon_var else 1.0
Vy = isaret*Vy
print(f'Ortalama Vy = {ort:+.2f} km/s →', 'aberasyon veride DURUYOR' if aberasyon_var else 'aberasyon ÇIKARILMIŞ',
      '(φ işaret kuralı ters, Vy çevrildi)' if isaret < 0 else '')
D = Vy - VE if aberasyon_var else Vy                     # kalıntı (MAVEN'deki vy − v⊥ ile aynı tanım)
alfa_olc = np.degrees(np.arctan2(Vy, -Vx))
alfa_bek = np.degrees(np.arctan2(VE, -Vx)) if aberasyon_var else np.zeros_like(Vx)
ofset = alfa_olc - alfa_bek

kodlar, sayi = np.unique(arac, return_counts=True)
print('Plazma aracı kodları (OMNI: 71 = ACE, 51/52 = Wind, 60 = Geotail):', dict(zip(kodlar.astype(int).tolist(), sayi.tolist())))
qT = np.percentile(T, [100/3, 200/3])                    # gruplar tüm OMNI verisinin kendi dağılımından
grup = np.digitize(T, qT)
blok = np.floor(t_gun/27.0).astype(int)

def A_testi(m):
    egim = np.polyfit(V[m], D[m], 1)[0]*100
    y_, h_ = D[m & (V >= 300) & (V < 350)].mean(), D[m & (V >= 550)].mean()
    karar = 'P' if (egim >= 3 and y_ < 0 < h_) else ('I' if abs(egim) < 1.5 else 'P+I')
    return egim, y_, h_, karar

def B_degerleri(idx):
    o = [ofset[idx][grup[idx] == j].mean() for j in range(3)]
    k = []
    for j in range(3):
        s = idx[grup[idx] == j]
        k.append(np.polyfit(alfa_bek[s], alfa_olc[s], 1)[0] if aberasyon_var else np.nan)
    return np.array(o + k)

def B_testi(m, B=500, tohum=7):
    idx = np.where(m)[0]; deg = B_degerleri(idx)
    bl = [idx[blok[idx] == b] for b in np.unique(blok[idx])]
    rng = np.random.default_rng(tohum)
    bs = np.array([B_degerleri(np.concatenate([bl[i] for i in rng.integers(0, len(bl), len(bl))])) for _ in range(B)])
    fark = deg[2] - deg[0]; fark_bs = bs[:, 2] - bs[:, 0]
    monoton = deg[0] < deg[1] < deg[2]
    karar = 'P' if (fark >= 1.0 and monoton) else ('I' if abs(fark) < 0.5 else 'P+I')
    return deg, bs, fark, np.percentile(fark_bs, [2.5, 97.5]), monoton, karar

def rapor(m, ad):
    print(f'\n=== {ad}  (N = {m.sum()}) ===')
    egim, y_, h_, kA = A_testi(m)
    print(f'A) Kalıntının hıza göre eğimi: {egim:+.2f} km/s / 100 km/s   [MAVEN +{MAVEN["egim"]}]')
    print(f'   Yavaş (300–350): {y_:+.2f}   Hızlı (≥550): {h_:+.2f} km/s   [MAVEN {MAVEN["yavas"]} / +{MAVEN["hizli"]}]')
    print(f'   Ön kayıt kuralına göre A kararı: {kA}')
    deg, bs, fark, ga, mon, kB = B_testi(m)
    print('B) Sıcaklık grubu   ölçülen − kuramsal açı [%95 GA]      k (eğim, beklenen 1)')
    for j, ad_ in enumerate(['soğuk', 'orta ', 'sıcak']):
        lo, hi = np.percentile(bs[:, j], [2.5, 97.5]); klo, khi = np.percentile(bs[:, 3+j], [2.5, 97.5])
        print(f'   {ad_}          {deg[j]:+.2f}° [{lo:+.2f}, {hi:+.2f}]     MAVEN {MAVEN["ofset"][j]:+.2f}°     k = {deg[3+j]:.2f} [{klo:.2f}, {khi:.2f}]')
    print(f'   sıcak − soğuk = {fark:+.2f}° [%95 GA {ga[0]:+.2f}, {ga[1]:+.2f}]  (MAVEN +2,07°);  sıralama soğuk<orta<sıcak: {"evet" if mon else "hayır"}')
    print(f'   Ön kayıt kuralına göre B kararı: {kB}')
    return kA, kB

kararlar = {'Tüm OMNI': rapor(np.ones(len(V), bool), 'Tüm OMNI')}
for ad, kod in [('Wind (Faraday kabı)', (51, 52)), ('ACE (elektrostatik analizör)', (71,))]:
    m = np.isin(arac, kod)
    if m.sum() >= 2000: kararlar[ad] = rapor(m, ad)
    else: print(f'\n{ad}: yeterli veri yok (N = {m.sum()})')

# Ortalama almanın etkisi (ön kayıt madde 5)
pencere = np.floor(t_gun*24/4 + 1e-6).astype(int)
u, ters = np.unique(pencere, return_inverse=True); sayi4 = np.bincount(ters)
ort4 = np.bincount(ters, ofset)/sayi4; tam = sayi4 >= 3
if tam.sum() >= 10:
    print(f'\nYön dağılımının standart sapması: saatlik {ofset.std():.2f}°, 4 saatlik ortalamalarda {ort4[tam].std():.2f}°')
    print(f'Ortalama almanın bastırdığı dalgalanma: {np.sqrt(max(ofset.std()**2 - ort4[tam].std()**2, 0)):.2f}°')

print('\nÖZET (karar A / karar B):')
for k_, v_ in kararlar.items(): print(f'  {k_:30s} {v_[0]:4s} / {v_[1]}')
print('Yorum için OMNI_ON_KAYIT_v3.txt, madde 6 (yorum kuralı).')
print('Çalıştırma zamanı:', dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'))
