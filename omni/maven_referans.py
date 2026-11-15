# OMNI ön kaydındaki MAVEN referans değerlerini (madde 2) not defteriyle aynı tanımlarla yeniden hesaplar.
# Kullanım: python3 maven_referans.py maven_upstream.txt
import sys, datetime as dt, numpy as np
a_AU, e, VARPI, L0, P_GUN = 1.52366231, 0.09341233, 336.04084, 355.45332, 686.980   # NASA Mars Fact Sheet (J2000)
AU_KM, GM = 149597870.700, 132712e6
a = a_AU*AU_KM; h = np.sqrt(GM*a*(1 - e**2)); J2000 = dt.datetime(2000, 1, 1, 12)
zaman, sat = [], []
for s in open(sys.argv[1] if len(sys.argv) > 1 else 'maven_upstream.txt', encoding='utf-8', errors='replace'):
    p = s.split()
    if len(p) < 11 or '/' not in p[0]: continue
    zaman.append(dt.datetime.strptime(p[0], '%Y-%m-%d/%H:%M:%S')); sat.append([float(x) for x in p[1:11]])
X = np.array(sat); n_p, n_a, vmag, vx, vy, vz, Tp = X.T[:7]
g = (n_p > 0) & (vmag > 150) & (vmag < 1200) & (vx < 0) & np.isfinite(X).all(axis=1)
gun = np.array([(t - J2000).total_seconds()/86400 for t in zaman])
M = np.radians((L0 - VARPI) + 360.0/P_GUN*gun) % (2*np.pi); E = M.copy()
for _ in range(50): E = E - (E - e*np.sin(E) - M)/(1 - e*np.cos(E))
nu = 2*np.arctan2(np.sqrt(1 + e)*np.sin(E/2), np.sqrt(1 - e)*np.cos(E/2))
vdik = h/(a*(1 - e**2)/(1 + e*np.cos(nu)))
D = vy - vdik
ofs = np.degrees(np.arctan2(vy, -vx)) - np.degrees(np.arctan2(vdik, -vx))
V, D, ofs, T = vmag[g], D[g], ofs[g], Tp[g]
print(f'Geçerli ölçüm: {g.sum()}')
print(f'Kalıntı D = vy − v⊥, hıza göre eğim: {np.polyfit(V, D, 1)[0]*100:+.2f} km/s / 100 km/s')
for lo, hi in [(150, 350), (300, 350), (550, 1200)]:
    m = (V >= lo) & (V < hi); print(f'  {lo}–{hi} km/s: N = {m.sum():5d}, ortalama D = {D[m].mean():+.2f} km/s')
q = np.percentile(T, [100/3, 200/3]); grp = np.digitize(T, q)
o = [ofs[grp == k].mean() for k in range(3)]
print(f'Sıcaklık grupları (eşit sayılı): ölçülen − kuramsal açı = {o[0]:+.2f}° / {o[1]:+.2f}° / {o[2]:+.2f}°;  sıcak − soğuk = {o[2]-o[0]:+.2f}°')
