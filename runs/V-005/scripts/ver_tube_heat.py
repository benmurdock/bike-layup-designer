"""Independent steady-state tube-in-sun model (V-005). Written from scratch.
Cross-section of thin-walled horizontal tube, sun at zenith (perpendicular to axis), N nodes round hoop.
Energy balance per node: k t/R^2 T'' + absorbed - h_c (T-Ta) - eps sigma [Fs (T^4-Tsky^4) + Fg (T^4-Tg^4)] - h_in (T - Tcav) = 0
Air properties: Incropera Table A.4 values (250,300,350,400 K) interpolated."""
import numpy as np
from scipy.optimize import fsolve
SIG = 5.670374e-8
_T = np.array([250, 300, 350, 400.])
_nu = np.array([11.44, 15.89, 20.92, 25.90]) * 1e-6
_k = np.array([22.3, 26.3, 30.0, 33.8]) * 1e-3
_al = np.array([15.9, 22.5, 29.9, 38.3]) * 1e-6
_pr = np.array([0.720, 0.707, 0.700, 0.690])
def air(T):
    f = lambda a: float(np.interp(T, _T, a))
    return f(_nu), f(_k), f(_al), f(_pr)

def h_natural(D, Ts, Ta):
    Tf = 0.5 * (Ts + Ta)
    nu, k, al, pr = air(Tf)
    Ra = 9.81 * (1 / Tf) * abs(Ts - Ta) * D**3 / (nu * al)
    Nu = (0.60 + 0.387 * Ra**(1 / 6) / (1 + (0.559 / pr)**(9 / 16))**(8 / 27))**2  # Churchill-Chu
    return Nu * k / D

def h_forced(D, Ts, Ta, V):
    if V <= 0: return 0.0
    Tf = 0.5 * (Ts + Ta)
    nu, k, al, pr = air(Tf)
    Re = V * D / nu
    Nu = 0.3 + 0.62 * Re**0.5 * pr**(1 / 3) / (1 + (0.4 / pr)**(2 / 3))**0.25 * (1 + (Re / 282000)**(5 / 8))**(4 / 5)  # Churchill-Bernstein
    return Nu * k / D

def h_conv(D, Ts, Ta, V, mixed=True):
    hn = h_natural(D, Ts, Ta); hf = h_forced(D, Ts, Ta, V)
    return (hf**3 + hn**3)**(1 / 3) if mixed else max(hn, hf)

def solve(OD, t, k, alpha, Ta_C, V=0.0, I=1000., Id=100., rho_g=0.2, eps=0.9, dsky=10., Tg_rise=0.,
          h_in=0.0, N=72, mixed=True):
    """Return dict(crown, mean, min). Angles phi from zenith; node 0 = crown."""
    R = OD / 2000.; D = OD / 1000.
    phi = 2 * np.pi * np.arange(N) / N
    c = np.cos(phi)
    Ta = Ta_C + 273.15; Tsky = Ta - dsky; Tg = Ta + Tg_rise
    Ib = I - Id
    absb = alpha * (Ib * np.clip(c, 0, None) + Id * (1 + c) / 2 + rho_g * I * (1 - c) / 2)
    Fs = (1 + c) / 2; Fg = 1 - Fs
    dphi = 2 * np.pi / N
    def F(T, hc):
        lap = (np.roll(T, -1) - 2 * T + np.roll(T, 1)) / (R * dphi)**2
        Tcav = T.mean()
        return (k * t / 1000. * lap + absb - hc * (T - Ta)
                - eps * SIG * (Fs * (T**4 - Tsky**4) + Fg * (T**4 - Tg**4)) - h_in * (T - Tcav))
    T = np.full(N, Ta + 30.)
    for _ in range(30):
        hc = h_conv(D, T.mean(), Ta, V, mixed)
        T = fsolve(F, T, args=(hc,), xtol=1e-9)
    return dict(crown=T[0] - 273.15, mean=T.mean() - 273.15, hc=hc, minT=T.min() - 273.15)

def flat(alpha, eps, I, Ta, Tsky, hc):
    return fsolve(lambda T: alpha * I - hc * (T - Ta) - eps * SIG * (T**4 - Tsky**4), Ta + 30)[0]
