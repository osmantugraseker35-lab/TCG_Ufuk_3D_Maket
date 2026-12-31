"""TCG Ufuk (A-591) - yaklasik 1:569 maket (boy 175 mm), su alti genel/temsili.
u: pruva ucundan kica mesafe, y: iskele +, z: su hatti 0. Model X = U0 - u (pruva +X).
Oranlar fotograflardan okundu, olculer README'de.

Kullanim: python ufuk.py <klasor>
"""
import json, os, shutil, sys
import numpy as np
from manifold3d import Manifold, CrossSection, JoinType, OpType
from ortak import BOSLUK, PAH, cs, hull_pts, union, yazi, oteg, ayikla, stl_yaz

U0 = 87.5
L = 175.0
ZF = 12.0        # bas guverte
ZH = 7.5         # helikopter guvertesi
ZU = 18.6        # ust yapi catisi
ZK = 21.8        # koprustu catisi
KIL = -6.3
OY = 0.24        # guverte cizgisi derinligi
ST_BOSLUK = 0.15


def X(u):
    return U0 - u


def H(pts):
    return hull_pts([(X(u), y, z) for u, y, z in pts])


def box(u0, u1, y0, y1, z0, z1):
    return H([(u, y, z) for u in (u0, u1) for y in (y0, y1) for z in (z0, z1)])


def kesik(u0, u1, w0, z0, v0, v1, w1, z1):
    """altta [u0,u1] x +-w0, ustte [v0,v1] x +-w1"""
    return H([(u, s*w0, z0) for u in (u0, u1) for s in (1, -1)] +
             [(u, s*w1, z1) for u in (v0, v1) for s in (1, -1)])


def cyl(u, y, z0, z1, r0, r1=None, seg=32):
    return Manifold.cylinder(z1 - z0, r0, r0 if r1 is None else r1, seg).translate([X(u), y, z0])


def cubuk(p, q, r, seg=16):
    a = np.array([X(p[0]), p[1], p[2]], float); b = np.array([X(q[0]), q[1], q[2]], float)
    d = (b - a)/np.linalg.norm(b - a)
    n = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); n /= np.linalg.norm(n)
    m = np.cross(d, n)
    t = np.linspace(0, 2*np.pi, seg, endpoint=False)
    return hull_pts([c + r*(np.cos(i)*n + np.sin(i)*m) for c in (a, b) for i in t])


def kubbe(u, y, z, r, zalt, rp):
    """kaide + 45 derece bilezik + kure"""
    zk = z - r*0.707
    g = cyl(u, y, zalt - .05, zk - (r*.707 - rp) + .05, rp)
    g += cyl(u, y, zk - (r*.707 - rp), zk + .02, rp, r*.707)
    top = Manifold.sphere(r, 48).translate([X(u), y, z])
    return g + (top ^ box(u - r - 1, u + r + 1, y - r - 1, y + r + 1, zk, z + r + 1)), top


def interp(u, t):
    a = np.array(t, float)
    return float(np.interp(u, a[:, 0], a[:, 1]))


# ------------------------------------------------------------ govde
GUV = [(0, .45), (5, 3.3), (10, 5.3), (20, 8.4), (35, 11.0), (50, 12.2), (70, 12.6), (125, 12.65),
       (145, 12.35), (165, 11.6), (175, 11.0)]
SU = [(9.8, .35), (20, 3.0), (35, 6.8), (50, 9.6), (70, 11.6), (90, 12.3), (120, 12.2), (145, 11.7), (170.5, 10.2), (175, 9.8)]
BODOS = [(9.8, 0), (0, ZF)]


def yari(u, z):
    """su hattindan basa guverteye dogrusal borda"""
    w0 = interp(max(u, 9.8), SU) if u >= 9.8 else .35
    w1 = interp(u, GUV)
    z0 = 0 if u >= 9.8 else ZF*(9.8 - u)/9.8
    return w0 + (w1 - w0)*max(0.0, z - z0)/(ZF - z0 + 1e-9)


def kic_u(z):
    return 170.5 + 4.5*z/ZH


def govde_kati():
    us = [0, 1, 2, 3.5, 5, 7, 9.8, 13, 17, 20, 25, 30, 35, 42, 50, 60, 70, 90, 110, 125, 136.3, 145, 155, 165, 170.5]
    kes = []
    for u in us:
        z0 = 0 if u >= 9.8 else ZF*(9.8 - u)/9.8
        z0 = min(z0, ZF - .4)
        kes.append([(u, s*yari(u, z), z) for z in (z0, ZF) for s in (1, -1)])
    g = union(H(a + b) for a, b in zip(kes, kes[1:]))
    g += H(kes[-1] + [(kic_u(z), s*yari(175, z), z) for z in (0, ZF) for s in (1, -1)])
    # kic: ucus guvertesine inen egik yuz
    kes_u = lambda z: 137.8 - 3.8*(z - ZH)/(ZU - ZH)
    g -= H([(u, y, z) for y in (-20, 20) for u, z in ((kes_u(ZH), ZH), (kes_u(ZF + 1), ZF + 1), (200, ZF + 1), (200, ZH))])
    return g


def yan_prizma(kesit, yon):
    p = kesit.extrude(19).rotate([90, 0, 0]).translate([0, -1, 0])    # y: -20..-1
    return p if yon < 0 else p.mirror([0, 1, 0])


def yuzey(govde, yon, kesit, h):
    """borda yuzunden h kabartma (h>0) ya da oyma (h<0)"""
    pr = yan_prizma(kesit, yon)
    if h > 0:
        return (govde.translate([0, yon*h, 0]) - govde) ^ pr
    return (govde - govde.translate([0, yon*h, 0])) ^ pr


def dikd(u0, u1, z0, z1):
    return CrossSection.square([u1 - u0, z1 - z0]).translate([X(u1), z0])


def borda_no(u_orta, z, boy, yon):
    c, w = yazi("A591", boy, boy*0.2)
    c = c.translate([-w/2, 0]).offset(0.04, JoinType.Round, 2.0, 8)
    if yon > 0:                      # iskeleden bakinca ekranin sagi -X
        c = c.mirror([1, 0])
    return c.translate([X(u_orta), z])


NO = ((29.6, 3.4, 3.3), (163.2, 3.3, 2.4))


def duz_cita(a, b, zc):
    """alti 45 derece, tepesi 0,45 mm duz korkuluk citasi"""
    d = np.array([X(b[0]) - X(a[0]), b[1] - a[1]]); n = np.array([-d[1], d[0]])/np.linalg.norm(d)
    return hull_pts([(X(u) + n[0]*q, y + n[1]*q, zc + dz) for u, y in (a, b)
                     for q, dz in ((0, -.35), (.35, 0), (-.35, 0), (.35, .15), (-.35, .15), (.225, .3), (-.225, .3))])


def korkuluk(pts, z, h=1.8, duz=False):
    """(u,y) hatti boyunca dikme + ust cita; dikme arasi 1.3 mm"""
    out = []
    for (a, b) in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(np.ceil(np.linalg.norm(b - a)/2.0)))
        for i in range(n + 1):
            p = a + (b - a)*i/n
            out.append(box(p[0] - .35, p[0] + .35, p[1] - .35, p[1] + .35, z - .1, z + h))
        out.append(duz_cita(a, b, z + h - .3) if duz else
                   cubuk((a[0], a[1], z + h - .3), (b[0], b[1], z + h - .3), .35, 4))
    return union(out)


# ------------------------------------------------------------ gecmeler
def D_(w, h, p):
    """+X ucundaki iki kosesi pahli dikdortgen; ters takilmaz"""
    return [(-w/2, -h/2), (w/2 - p, -h/2), (w/2, -h/2 + p), (w/2, h/2 - p), (w/2 - p, h/2), (-w/2, h/2)]


def pim_z(poly, u, y, z, boy):
    c = cs([(X(u) + a, y + b) for a, b in poly])
    d = lambda k, zz: k.extrude(0.01).translate([0, 0, zz])
    return (Manifold.batch_hull([d(c, z - .6), d(c, z + boy - .4)]) +
            Manifold.batch_hull([d(c, z + boy - .4), d(c.offset(-.3, JoinType.Miter, 4), z + boy - .01)]))


def yuva_z(poly, u, y, z, derin, bosluk=BOSLUK):
    c = cs([(X(u) + a, y + b) for a, b in poly]).offset(bosluk, JoinType.Miter, 4)
    d = lambda k, zz: k.extrude(0.01).translate([0, 0, zz])
    return (c.extrude(derin + .1).translate([0, 0, z - .1]) +
            Manifold.batch_hull([d(c.offset(PAH, JoinType.Miter, 4), z - .01), d(c, z + PAH)]))


def yuva_alt(poly, u, z, derin, bosluk=BOSLUK):
    """z yuzunden asagi inen yuva"""
    return yuva_z(poly, u, 0, 0, derin, bosluk).mirror([0, 0, 1]).translate([0, 0, z])


PIM = 3.0
# (kesit, u, z) - guverteden yukari pim, ustteki parcada yuva
S1 = (D_(7, 3.5, 1.2), 82.0, ZF)
S2 = (D_(5, 5, 1.5), 104.0, ZF)
P_BACA = (D_(7, 2, .7), 101.0, ZU)
P_DIREK = (D_(3.6, 3.6, 1.2), 69.0, ZK)
P_KIC = (D_(2, 4.2, .8), 125.0, ZU)
# bayrak pimi: kic tarafi pahli
P_BAY = ([(-.4, -1.0), (1.2, -1.0), (1.2, 1.0), (-.4, 1.0), (-1.2, .2), (-1.2, -.2)], 166.5, ZH)
ST1 = (D_(5, 3, 1.0), 50.0)
ST2 = (D_(8, 3, 1.0), 130.0)
# govde kamalari: (ad, u, boy_x, en_y)
KAMA = ((72.0, 12.0, 6.0), (108.0, 8.0, 8.0))
KAMA_D = 3.0      # her govdede derinlik
KAMA_H = 2.7      # yarim yukseklik


def kama_poly(a, b):
    return [(-a/2, -b/2), (a/2, -b/2), (a/2, b/2), (-a/2, b/2)]


# ------------------------------------------------------------ alt govde
def alt_yap():
    # u, su hatti yari en, dip yari en, dip z
    T = [(9.8, .35, .3, -.05), (14, 1.6, .5, -3.2), (20, 3.0, .8, -5.3), (27, 5.0, 1.5, -6.1), (40, 7.9, 3.5, KIL),
         (70, 11.6, 6.0, KIL), (100, 12.3, 6.5, KIL), (135, 11.95, 5.5, KIL), (148, 11.6, 5.0, -4.6),
         (160, 10.9, 4.5, -2.8), (170.5, 10.2, 4.0, -1.1)]
    kes = [[(u, s*w, 0) for s in (1, -1)] + [(u, s*(b + (w - b)*.75), z*.55) for s in (1, -1)] +
           [(u, s*b, z) for s in (1, -1)] for u, w, b, z in T]
    g = union(H(a + b) for a, b in zip(kes, kes[1:]))
    pervane = []
    for s in (1, -1):
        y = s*4.2
        # saft kamasi: govdeden safta kadar dolu (ters baskida desteksiz)
        g += H([(u, y + q, z) for q in (-.6, .6) for u, z in ((143, -4.2), (149, -5.0), (161.5, -5.0), (161.5, -2.2))])
        g += H([(u, y + a, -5.0 + b) for u in (148.5, 161.6) for a, b in ((-.8, 0), (0, .8), (.8, 0), (0, -.8))])
        p = cubuk((160.8, y, -5.0), (162.4, y, -5.0), .85, 24)
        for k in range(3):
            a = np.radians(90 + 120*k)
            uc = (y + 1.85*np.cos(a), -5 + 1.85*np.sin(a))
            p += H([(u, y + q*.4*np.sin(a), -5 - q*.4*np.cos(a)) for u in (161.2, 162.2) for q in (1, -1)] +
                   [(u, uc[0] + q*.45*np.sin(a), uc[1] - q*.45*np.cos(a)) for u in (161.3, 162.1) for q in (1, -1)])
        pervane.append(p)
        g += p
        # dumen
        g += H([(u, y + q, z) for q in (-.6, .6) for u, z in ((164.2, -1.0), (167.8, -.8), (167.4, -5.6), (165.0, -5.6))])
    g -= box(0, 200, -30, 30, 0, 10)
    for u, a, b in KAMA:
        g -= yuva_alt(kama_poly(a, b), u, 0, KAMA_D)
    for poly, u in (ST1, ST2):
        g -= yuva_z(poly, u, 0, KIL, PIM + .4, ST_BOSLUK)
    return g, [("kirmizi", None), ("bronz", union(pervane))]


def kama_yap():
    m = []
    for u, a, b in KAMA:
        c = cs([(X(u) + x, y) for x, y in kama_poly(a, b)])
        d = lambda k, z: k.extrude(.01).translate([0, 0, z])
        m.append(Manifold.batch_hull([d(c.offset(-.3, JoinType.Miter, 4), -KAMA_H), d(c, -KAMA_H + .4),
                                      d(c, KAMA_H - .4), d(c.offset(-.3, JoinType.Miter, 4), KAMA_H - .01)]))
    return union(m), [("koyu", None)]


# ------------------------------------------------------------ ust govde
def ust_govde_yap():
    ham = govde_kati()
    g = ham
    ekle, oyma = [], []
    # borda acikliklari: sancak ve iskele farkli
    boya_kah, boya_koyu = [], []
    for yon, liste in ((-1, ((102, 109, 9.0, 11.0, boya_kah), (93.7, 100.6, 9.6, 11.0, boya_koyu))),
                       (1, ((95, 101, 8.6, 10.0, boya_koyu), (108, 111, 8.6, 9.8, boya_kah)))):
        for u0, u1, z0, z1, hedef in liste:
            q = dikd(u0, u1, z0, z1)
            oyma.append(yuzey(ham, yon, q, -.45))
            hedef.append(yuzey(ham, yon, q.offset(.02, JoinType.Miter), -.8))
        for u in (44, 52, 90, 104, 110, 152):
            q = CrossSection.circle(.45, 16).translate([X(u), 7.6])
            oyma.append(yuzey(ham, yon, q, -.4)); boya_koyu.append(yuzey(ham, yon, q.offset(.02), -.75))
        # borda kirilma cizgisi
        oyma.append(yuzey(ham, yon, dikd(2, 133, 7.3, 7.7), -.25))
        # capa yuvasi ve capa
        q = dikd(14.6, 18.0, 4.6, 8.0)
        oyma.append(yuzey(ham, yon, q, -.5)); capa_q = yuzey(ham, yon, q.offset(.02), -.85)
        capa = (dikd(16.0, 16.8, 4.9, 7.8) + dikd(15.0, 17.8, 4.9, 5.7) + dikd(15.0, 15.7, 5.6, 6.4) +
                dikd(17.1, 17.8, 5.6, 6.4))
        kol_ = yuzey(ham, yon, capa, -.55) - yuzey(ham, yon, capa, -.05)
        ekle.append(kol_); boya_koyu.append(capa_q - kol_)
    g -= union(oyma)
    nolar = []
    for yon in (1, -1):
        for u, z, b in NO:
            n = yuzey(ham, yon, borda_no(u, z, b, yon), .3)
            nolar.append(n); ekle.append(n)

    # pruva donanimi: kafes antenler (cift koni)
    tel = []
    for u in (3.9, 21, 26.5, 35.8, 40.2):
        ekle.append(cyl(u, 0, ZF - .1, ZF + 1.9, .65))
        tel.append(cyl(u, 0, ZF + 1.5, ZF + 2.55, .55, 1.3) + cyl(u, 0, ZF + 2.54, ZF + 3.9, 1.3, .4))
    ekle += tel
    # pruva diregi ve payandasi
    ekle += [cyl(30.5, 0, ZF - .1, ZF + 1.2, 1.3, .8), cyl(30.5, 0, ZF + 1.0, 24.5, .75),
             cubuk((33.8, 0, ZF - .2), (30.6, 0, 19.0), .55)]
    for u, y in ((9, 2.6), (13, 3.6), (24, 6.6), (33, 8.4), (41, 9.6)):
        for s in (1, -1):
            ekle += [cyl(u, s*y, ZF - .1, ZF + .9, .55), cyl(u + 1.3, s*y, ZF - .1, ZF + .9, .55)]
    ekle += [cyl(11.5, 0, ZF - .1, ZF + 1.4, 1.2), box(14.0, 17.0, -2.6, -1.0, ZF - .1, ZF + .9),
             box(14.0, 17.0, 1.0, 2.6, ZF - .1, ZF + .9), box(44.5 - 2.6, 43.0, 3.5, 6.0, ZF - .1, ZF + 1.3)]
    # zincirler
    for s in (1, -1):
        ekle.append(cubuk((11.5, s*.9, ZF + .05), (16.5, s*3.2, ZF + .05), .35, 8))
    # korkuluklar
    for s in (1, -1):
        ekle.append(korkuluk([(u, s*(interp(u, GUV) - .5)) for u in (2.5, 10, 20, 35, 42.5)], ZF))
        ekle.append(korkuluk([(u, s*(yari(u, ZH) - .55)) for u in (139, 150, 160, 169, 173.8)], ZH))
    ekle.append(korkuluk([(173.9, -10.2), (173.9, 10.2)], ZH))
    # helikopter guvertesi donanimi
    for u, y in ((139.6, 7), (139.6, -7), (171, 7.5), (171, -7.5)):
        ekle.append(box(u - .7, u + .7, y - .7, y + .7, ZH - .1, ZH + 1.0))
    # kic yuzunde kapilar
    kesu = lambda z: 137.8 - 3.8*(z - ZH)/(ZU - ZH)
    for y0, y1 in ((-7.5, -4.5), (-2.5, 2.5), (5.5, 7.5)):
        k = H([(kesu(z) + d, y, z) for y in (y0, y1) for z in (ZH + .5, ZH + 3.4) for d in (-.4, 1)])
        g -= k
        boya_koyu.append(H([(kesu(z) + d, y, z) for y in (y0, y1) for z in (ZH + .5, ZH + 3.4) for d in (-.8, 0)]))
    g += union(ekle)

    # ucus guvertesi isaretleri
    cu = 154.0
    halka = (CrossSection.circle(7.6, 72) - CrossSection.circle(6.7, 72)).translate([X(cu), 0])
    R = lambda u0, u1, y0, y1: CrossSection.square([u1 - u0, y1 - y0]).translate([X(u1), y0])
    isaret = halka + R(142, 146.0, -.35, .35) + R(162, 172, -.35, .35) + R(cu - 2.4, cu + 2.4, -.35, .35)
    isaret += R(cu - .35, cu + .35, -6.8, 6.8)
    for s in (1, -1):
        isaret += R(141, 168.5, s*9.2 - .3, s*9.2 + .3)
    g -= isaret.extrude(OY + .1).translate([0, 0, ZH - OY])
    for s in (1, -1):                                      # capa mapalari
        for u in (145, 163):
            g -= cyl(u, s*7.9, ZH - .3, ZH + .1, .55)
    for poly, u, z in (S1, S2):
        g += pim_z(poly, u, 0, z, PIM)
    g -= yuva_alt(P_BAY[0], P_BAY[1], ZH, PIM + .4)
    for u, a, b in KAMA:
        g -= yuva_z(kama_poly(a, b), u, 0, 0, KAMA_D)

    guverte = ((ham - ham.translate([0, 0, -.06])) ^ box(-2, 180, -13, 13, ZH - .1, ZF + .1))
    guverte += box(139, 180, -13, 13, ZH - .06, ZH + .01)
    boya = [("gri", None),
            ("beyaz", isaret.extrude(.4).translate([0, 0, ZH - OY - .3])),
            ("beyaz", union([(g ^ yan_prizma(borda_no(u, z, b, yon), yon)) - ham for yon in (1, -1) for u, z, b in NO])),
            ("kahve", union(boya_kah)), ("koyu", union(boya_koyu) + union(tel)),
            ("guverte", guverte),
            ("siyah", box(-5, 200, -20, 20, -.1, .7))]
    return g, boya


# ------------------------------------------------------------ ust yapi
def ust_yapi_yap():
    # alt govdenin guverte kenariyla ayni hizada baslar, yukari dogru iceri yatar
    alt = [(43.0, yari(43, ZF)), (50, 12.2), (70, 12.6), (125, 12.65), (136.3, 12.5)]
    ust = [(50.0, 10.0), (56, 11.0), (70, 11.6), (125, 11.65), (134.0, 11.4)]
    parts = []
    for i in range(len(alt) - 1):
        parts.append(H([(u, s*w, ZF) for u, w in alt[i:i + 2] for s in (1, -1)] +
                       [(u, s*w, ZU) for u, w in ust[i:i + 2] for s in (1, -1)]))
    g = union(parts)
    ham = g
    ekle, oyma, cam, koyu, kubbeler = [], [], [], [], []
    for yon, liste in ((-1, ((56.5, 67, 14.6, 17.0), (80, 82, 13.0, 15.0))), (1, ((89, 103, 13.0, 16.0), (58, 66, 15.0, 17.0)))):
        for u0, u1, z0, z1 in liste:
            q = dikd(u0, u1, z0, z1)
            oyma.append(yuzey(ham, yon, q, -.45)); koyu.append(yuzey(ham, yon, q.offset(.02, JoinType.Miter), -.8))
        # kapaklar ve panel cizgileri
        for u0, u1, z0, z1 in ((72, 76, 12.8, 16.6), (112, 120, 13.0, 16.8), (128, 131, 12.6, 16.2)):
            q = dikd(u0, u1, z0, z1)
            oyma.append(yuzey(ham, yon, q - q.offset(-.45, JoinType.Miter), -.3))
        for u in (54, 85, 108, 123):
            oyma.append(yuzey(ham, yon, dikd(u, u + .45, 12.4, ZU - .4), -.25))
    # koprustu
    kop = H([(u, s*w, z) for s in (1, -1) for u, w, z in
             ((49.8, 8.8, ZU - .1), (56, 10.0, ZU - .1), (66, 10.0, ZU - .1), (52.3, 8.2, ZK), (57, 9.4, ZK), (66, 9.4, ZK))])
    evi = kesik(65.5, 81.0, 8.6, ZU - .1, 65.5, 80.0, 8.0, ZK)
    ekle += [kop, evi]
    # camlar: on yuz (egik) ve yanlar
    on_u = lambda z: 49.8 + 2.5*(z - ZU)/(ZK - ZU)
    z0, z1 = ZU + .8, ZK - .5
    boya_cam = []
    for y in np.arange(-7.4, 6.0, 1.9):
        boya_cam.append(H([(on_u(z) + d, yy, z) for yy in (y - .03, y + 1.48) for z in (z0 - .03, z1 + .03) for d in (.3, .9)]))
        cam.append(H([(on_u(z) + d, yy, z) for yy in (y, y + 1.45) for z in (z0, z1) for d in (-1, .45)]))
    for s in (1, -1):
        for u in np.arange(57.6, 65, 1.9):
            cam.append(box(u, u + 1.45, s*(9.7 - .65), s*12, z0, z1))
            boya_cam.append(box(u - .03, u + 1.48, s*(9.7 - 1.05), s*(9.7 - .55), z0 - .03, z1 + .03))
    # cati kenari, kapilar
    u0, u1, w, z = 51.8, 66.2, 9.8, ZK - .35
    ekle.append(H([(u, s*(w - .7), z - .5) for u in (u0 + .7, u1) for s in (1, -1)] +
                      [(u, s*w, zz) for u in (u0, u1) for s in (1, -1) for zz in (z, z + .35)]))
    # kubbeler
    for u, y, z, r, rp in ((57.6, 6.4, 25.4, 1.9, .9), (70.0, 6.6, 24.6, 2.4, 1.1), (77.3, 4.9, 25.6, 1.7, .9)):
        for s in (1, -1):
            k, top = kubbe(u, s*y, z, r, ZK, rp)
            ekle.append(k); kubbeler.append(top ^ box(u - 4, u + 4, -20, 20, z - r*.7, 40))
    # kamcilar
    for u, y, ust_z in ((84.5, 8.5, 36.0), (92, -8.8, 37.0), (112.4, 8.8, 39.0), (121.5, -8.8, 39.0)):
        ekle += [cyl(u, y, ZU - .1, ZU + .5, 1.55, .98), cyl(u, y, ZU + .3, ust_z - 1.5, 1.0, .6)]
    # cati ustu donanim
    for u, y, a, b, h in ((84, -5, 3, 2.4, 1.6), (88, 4, 2.4, 3, 1.2), (114, -5.5, 3, 2, 1.8), (116, 5, 4, 3, 1.3),
                          (130.5, 4, 2.4, 2.4, 1.5), (130.5, -5, 2.4, 3, 1.1), (52.5 + 4, 0, 2.6, 3, ZK - ZU + 1.4)):
        ekle.append(box(u - a/2, u + a/2, y - b/2, y + b/2, ZU - .1, ZU + h))
    # can salı kaplari: kenarda yatik silindirler (alti dolu)
    for u in (86.5, 90.0, 110.0, 118.0):
        for s in (1, -1):
            ekle += [cubuk((u, s*10.1, ZU + .75), (u + 2.6, s*10.1, ZU + .75), .9, 8), box(u + .1, u + 2.5, s*9.6, s*10.6, ZU - .1, ZU + .7)]
    # kafes antenler
    for u, y in ((88.5, -8.2), (117.0, 8.0), (81.5, 9.0)):
        ekle += [cyl(u, y, ZU - .1, ZU + 1.6, .65), cyl(u, y, ZU + 1.3, ZU + 2.35, .55, 1.3), cyl(u, y, ZU + 2.34, ZU + 3.7, 1.3, .4)]
    for s in (1, -1):
        ekle.append(korkuluk([(82, s*11.0), (125, s*11.1), (133.3, s*10.9)], ZU, 1.6, True))
    ekle.append(korkuluk([(133.3, -10.9), (133.3, 10.9)], ZU, 1.6, True))
    g -= union(oyma)
    g += union(ekle)
    g -= union(cam)
    for poly, u, z in (S1, S2):
        g -= yuva_z(poly, u, 0, z, PIM + .4)
    for poly, u, z in (P_BACA, P_DIREK, P_KIC):
        g += pim_z(poly, u, 0, z, PIM)
    guv = box(0, 180, -20, 20, ZU - .06, ZU + .01) + box(51, 82, -20, 20, ZK - .06, ZK + .01)
    return g, [("gri", None), ("cam", union(boya_cam)), ("kubbe", union(kubbeler)), ("koyu", union(koyu)), ("guverte", guv)]


# ------------------------------------------------------------ direkler ve baca evi
def kol(u, z, y1, r=.65):
    """yana seren: alttan 45 derece payanda"""
    g = Manifold()
    for s in (1, -1):
        g += cubuk((u, 0, z), (u, s*y1, z), r)
        g += cubuk((u, 0, z - y1 + 1.0), (u, s*(y1 - .8), z - .1), r - .1)
        g += cyl(u, s*y1, z - .3, z + 1.7, .55)
    return g


def direk_yap():
    poly, um, z = P_DIREK
    g = kesik(63.0, 75.0, 4.2, z, 66.3, 72.0, 2.2, 41.0)
    g += kesik(66.3, 72.0, 2.2, 38.6, 64.0, 74.0, 4.3, 41.0)
    g += box(64.0, 74.0, -4.3, 4.3, 40.9, 43.4)
    g += cyl(69, 0, 43.3, 44.5, 3.0) + cyl(69, 0, 44.4, 45.2, 3.0, 3.8) + cyl(69, 0, 45.1, 46.2, 3.8)
    g += cyl(69, 0, 46.1, 47.2, 3.0) + cyl(69, 0, 47.1, 48.6, 2.4, 1.6) + cyl(69, 0, 48.4, 50.4, 1.3)
    g += cyl(69, 0, 50.2, 56.5, .95) + cyl(69, 0, 56.3, 62.5, .65)
    g += kol(69, 53.0, 2.8, .55) + kol(69, 57.5, 1.8, .5)
    g += kol(69.3, 38.0, 7.2) + kol(69.3, 31.5, 6.2)
    # on ve arka sahanliklar, alti 45 derece
    for zz, u_yuz, yon, c in ((28.6, 64.2, -1, 2.0), (34.4, 65.1, -1, 1.8), (32.0, 73.4, 1, 2.2)):
        g += H([(u_yuz - yon*.8, y, zz - c - .8) for y in (-1.6, 1.6)] +
               [(u_yuz + yon*c, y, zz + h) for y in (-1.6, 1.6) for h in (0, .6)] +
               [(u_yuz - yon*.8, y, zz + .6) for y in (-1.6, 1.6)])
        g += cyl(u_yuz + yon*c*.5, 0, zz + .5, zz + 2.3, .9) + cyl(u_yuz + yon*c*.5, 0, zz + 2.2, zz + 2.9, .9, .5)
    # platform uzerindeki kucuk kutular
    for u, y in ((64.8, 3.4), (64.8, -3.4), (73.2, 3.4), (73.2, -3.4)):
        g += box(u - .6, u + .6, y - .6, y + .6, 43.3, 44.8)
    g -= yuva_z(poly, um, 0, z, PIM + .4)
    disk = box(60, 80, -10, 10, 43.4, 48.6) ^ (cyl(69, 0, 43, 49, 4.0))
    return g, [("gri", None), ("kubbe", disk)]


def baca_yap():
    poly, um, z = P_BACA
    g = kesik(93.7, 109.0, 5.6, z, 94.6, 108.2, 4.6, 24.6)
    ham = g
    g += box(94.4, 103.0, -4.9, 4.9, 24.4, 25.4)
    g += kubbe(99.3, 0, 27.3, 1.1, 25.3, .65)[0]
    for u in (104.5, 106.8):
        g += cyl(u, 0, 24.5, 26.3, 1.1)
        g -= cyl(u, 0, 24.9, 27, .55)
    for u, y in ((95.6, 3.6), (95.6, -3.6), (101.8, 3.4), (101.8, -3.4)):
        g += cyl(u, y, 25.3, 27.2, .5, seg=16)
    cam = []
    for u in np.arange(97.2, 105.5, 1.7):
        for s in (1, -1):
            cam.append(box(u, u + 1.2, s*4.75, s*8, 20.0, 21.4))
    boya_cam = [box(u - .03, u + 1.23, s*4.3, s*4.8, 19.97, 21.43) for u in np.arange(97.2, 105.5, 1.7) for s in (1, -1)]
    for s in (1, -1):
        for zz in np.arange(19.4, 24.0, .9):         # merdiven basamaklari
            g += H([(u, s*(5.6 - (zz - z)/6 + d), h) for u in (107.0, 108.2) for d, h in ((-.2, zz - .3), (.3, zz + .2), (-.2, zz + .35))])
    g -= union(cam)
    g -= yuva_z(poly, um, 0, z, PIM + .4)
    return g, [("gri", None), ("cam", union(boya_cam)), ("koyu", cyl(104.5, 0, 24.5, 25.1, .6) + cyl(106.8, 0, 24.5, 25.1, .6))]


def kic_direk_yap():
    poly, um, z = P_KIC
    g = kesik(121.7, 128.3, 3.6, z, 123.3, 126.7, 1.7, 29.5)
    g += box(123.6, 126.4, -1.3, 1.3, 29.4, 30.6)
    g += cyl(125, 0, 30.5, 31.6, 1.0)
    g += H([(u, y, 29.6) for u in (123.8, 126.2) for y in (-.7, .7)] +
           [(u, y, h) for u in (121.3, 128.7) for y in (-.7, .7) for h in (32.0, 32.9)])
    g += kol(125, 26.6, 4.2, .55)
    g += cyl(125, 0, 32.8, 34.0, .65)
    g -= yuva_z(poly, um, 0, z, PIM + .4)
    return g, [("gri", None), ("koyu", box(120, 130, -2, 2, 32.0, 33.0))]


def bayrak_yap():
    poly, u, z = P_BAY
    d = lambda c, zz: c.extrude(.01).translate([0, 0, zz])
    p = cs([(X(u) + a, b) for a, b in poly])
    g = Manifold.batch_hull([d(p, z - PIM + .01), d(p, z + .6)])
    g += H([(uu, y, zz) for uu in (u - .9, u + .9) for y in (-1, 1) for zz in (z, z + 1.0)])
    g += box(u - .8, u + .8, -1, 1, z + .9, z + 12.2)
    z0, z1 = z + 6.2, z + 11.8
    g += box(u + .7, u + 8.7, -1, 0, z0, z1)
    # ay gonder tarafinda, yildiz ucta
    zc, uc = (z0 + z1)/2, u + .7 + 3.0
    ay = CrossSection.circle(1.75, 48).translate([X(uc), zc]) - CrossSection.circle(1.4, 48).translate([X(uc + .48), zc])
    a = np.radians(np.arange(10)*36)          # bir ucu gondere bakar (+X)
    r = np.where(np.arange(10) % 2 == 0, .95, .42)
    yld = cs(list(zip(X(uc + 2.3) + r*np.cos(a), zc + r*np.sin(a))))
    k = (ay + yld).extrude(3).rotate([90, 0, 0]).translate([0, 1.5, 0])      # y: -1.5..1.5
    iz = k ^ (box(u + .8, u + 9, -1.1, -.76, z0, z1) + box(u + .8, u + 9, -.24, .1, z0, z1))
    g -= iz
    mask = k ^ (box(u + .8, u + 9, -.8, -.7, z0, z1) + box(u + .8, u + 9, -.3, -.2, z0, z1))
    return g, [("gri", None), ("beyaz", mask), ("bayrak", box(u + .8, u + 9, -3, 3, z0, z1))]


def stand_yap(alt):
    U1, U2, W = 22.0, 158.0, 34.0
    zt, zb = -10.0, -14.0

    def plaka(d, z):
        return box(U1 + d, U2 - d, -W/2 + d, W/2 - d, z, z + .01)

    s = Manifold.batch_hull([plaka(.4, zb), plaka(0, zb + .4), plaka(0, zt - .4), plaka(.4, zt - .01)])
    yer = union(alt.translate([0, dy, dz]) for dy in (-ST_BOSLUK, 0, ST_BOSLUK) for dz in (-ST_BOSLUK, 0))
    for poly, u in (ST1, ST2):
        c = kesik(u - 5.5, u + 5.5, 9.0, zt - .1, u - 4.5, u + 4.5, 9.0, -3.8) - yer
        s += c + pim_z(poly, u, 0, KIL - ST_BOSLUK, PIM + ST_BOSLUK)
    ad, w = yazi("TCG UFUK  A-591", 3.0, .45)
    imza, ow = oteg()
    on = lambda c, x0, z0: c.extrude(.6).transform([[1, 0, 0, x0], [0, 0, -1, -W/2 + .2], [0, 1, 0, z0]])
    yz = on(ad, X((U1 + U2)/2) - w/2, zb + .55) + on(imza, X(U1) - ow - 2.5, zb + 1.0)
    s += yz
    return s, [("stand", None), ("yazi", box(U1, U2, -W, -W/2 - .001, zb, zt))]


# ------------------------------------------------------------ kurulum
def parcalar():
    alt = alt_yap()
    return {"1_alt_govde": alt, "2_ust_govde": ust_govde_yap(), "3_ust_yapi": ust_yapi_yap(),
            "4_ana_direk": direk_yap(), "5_baca_evi": baca_yap(), "6_kic_direk": kic_direk_yap(),
            "7_bayrak": bayrak_yap(), "8_govde_kamalari": kama_yap(), "9_stand": stand_yap(alt[0])}


# baski yonu: montaj -> tabla
def baski_matrisi(ad):
    if ad == "1_alt_govde":
        return [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0]]
    if ad == "7_bayrak":                       # y=-1 yuzu tablada, yatik
        return [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]]
    return [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


def baski(ad, m):
    q = m.transform(baski_matrisi(ad))
    b = q.bounding_box()
    return q.translate([-(b[0] + b[3])/2, -(b[1] + b[4])/2, -b[2]])


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
    stl = os.path.join(out, "renksiz_STL"); lay = os.path.join(out, "_katman")
    for d in (stl, lay):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    parts = parcalar()
    yerlesim = {"names": [k for k in parts if k != "9_stand"], "stand": "9_stand",
                "explode": {"1_alt_govde": [0, 0, -22], "8_govde_kamalari": [0, 0, -9], "2_ust_govde": [0, 0, 6],
                            "3_ust_yapi": [0, 0, 26], "4_ana_direk": [0, 0, 50], "5_baca_evi": [0, 0, 46],
                            "6_kic_direk": [0, 0, 46], "7_bayrak": [-6, 0, 30], "9_stand": [0, 0, -44]}}
    for ad, (m, boya) in parts.items():
        m = ayikla(m)
        q = baski(ad, m)
        if ad == "8_govde_kamalari":           # iki kama yan yana yakin
            a, b = sorted(q.decompose(), key=lambda p: p.bounding_box()[0])
            ba, bb = a.bounding_box(), b.bounding_box()
            q = a + b.translate([ba[3] + 3 - bb[0], 0, 0])
            c = q.bounding_box(); q = q.translate([-(c[0] + c[3])/2, -(c[1] + c[4])/2, 0])
        q = ayikla(q.simplify(0.004))
        stl_yaz(q, os.path.join(stl, ad + ".stl"))
        kalan = m
        for i, (renk, maske) in enumerate(boya[1:]):
            dil = kalan ^ maske
            if not dil.is_empty():
                stl_yaz(dil, os.path.join(lay, f"{ad}__{renk}{i}.stl"))
                kalan = kalan - maske
        stl_yaz(kalan, os.path.join(lay, f"{ad}__{boya[0][0]}.stl"))
        k = m - box(-20, 200, 0, 40, -30, 80)
        if not k.is_empty():
            stl_yaz(k, os.path.join(lay, f"kesit__{ad}.stl"))
        b = q.bounding_box()
        print(f"{ad:18s} {b[3]-b[0]:6.1f} x {b[4]-b[1]:5.1f} x {b[5]-b[2]:5.1f} mm  cisim={len(q.decompose())} V={q.volume()/1000:.2f} cm3")
    json.dump(yerlesim, open(os.path.join(lay, "yerlesim.json"), "w"))
    tum = union(parts[k][0] for k in yerlesim["names"])
    b = tum.bounding_box()
    print("monte: boy %.1f en %.1f yukseklik %.1f" % (b[3] - b[0], b[4] - b[1], b[5] - b[2]))
    adlar = list(parts)
    for i, a in enumerate(adlar):
        for c in adlar[i + 1:]:
            v = (parts[a][0] ^ parts[c][0]).volume()
            if v > 1e-4:
                bb = (parts[a][0] ^ parts[c][0]).bounding_box()
                print("KESISIM", a, c, round(v, 4), [round(x, 1) for x in bb])


if __name__ == "__main__":
    main()
