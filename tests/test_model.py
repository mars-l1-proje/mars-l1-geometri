"""Not defterinden bağımsız temel model testleri (pytest). Çalıştırma: pytest -q tests"""
import numpy as np
from scipy.optimize import brentq

AU = 149597870.700; GM_S = 132712e6; GM_M = 0.042828e6
a = 1.52366231*AU; e = 0.09341233; R_M = 3389.5
q = GM_M/GM_S; mu = q/(1+q); h = np.sqrt(GM_S*a*(1-e**2))

def r_nu(nu): return a*(1-e**2)/(1+e*np.cos(nu))
def L1_sayisal(r):
    w2 = (GM_S+GM_M)/r**3
    return brentq(lambda x: GM_S/(r-x)**2 - GM_M/x**2 - w2*(r*(1-mu)-x), 1e3, 0.1*r, xtol=1e-6)

def test_kepler_nasa_hizlari():
    assert abs(h/r_nu(0)-26.50) < 0.005 and abs(h/r_nu(np.pi)-21.97) < 0.005

def test_hill_sayisal_fark():
    for r in (r_nu(0), a, r_nu(np.pi)):
        assert abs(r*(q/3)**(1/3)/L1_sayisal(r)-1) < 0.01

def test_gamma_r_den_bagimsiz():
    g = brentq(lambda g_: -(1-mu-g_) + (1-mu)/(1-g_)**2 - mu/g_**2, 1e-4, 0.1, xtol=1e-15)
    for r in (r_nu(0), a, r_nu(np.pi)):
        assert abs(L1_sayisal(r)/r - g) < 1e-9

def test_dunya_standart_tablo():
    for v, t in {300: 5.67, 400: 4.26, 500: 3.41, 800: 2.13}.items():
        assert abs(np.degrees(np.arctan(29.78/v)) - t) < 0.01

def test_delta_konumdan_bagimsiz():
    D = [r_nu(nu)*(q/3)**(1/3)*(h/r_nu(nu))/400 for nu in (0, 1, 2, 3)]
    assert np.allclose(D, (q/3)**(1/3)*h/400, rtol=1e-12)
    assert abs((q/3)**(1/3)*h/400 - 65108) < 1

def test_konum_koruma_ivmesi():
    w = 2*np.pi/(686.980*86400); s = 65750.0
    assert abs(3*w**2*s*1e3 - 2.21e-6) < 0.01e-6
