#!/usr/bin/env python3
"""Skapar ljuden till Orfeusakten: ledmotiv, miljöslingor och effekter.
Några allmänna ljud (tick, sorl, regn_ute, lada, klick) lånas från mopsen och papegojan
(ljudmapp i aventyr.js).

Kör:  python3 aventyr/orfeus/verktyg/skapa_ljud.py [musik] [miljo] [effekter]
      python3 motor/verktyg/bygg.py orfeus
"""
import sys
from pathlib import Path

MAPP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MAPP.parent.parent / "motor" / "verktyg"))
import ljudverktyg   # noqa: E402
from ljudverktyg import *   # noqa: E402,F401,F403
ljudverktyg.UT = MAPP / "ljud"

SLINGLANGD = 24.0
RNG = np.random.default_rng(1963)


def norm(x, niva=0.8):
    return x / max(1e-6, np.abs(x).max()) * niva


def slinga_med_svans(y, L):
    """y är en rendering som är längre än L samplingar. Svansen efter L (efterklang) läggs
    ovanpå början, så att slingan blir sömlös."""
    ut = y[:L].copy()
    svans = y[L:]
    n = min(len(svans), L)
    ut[:n] += svans[:n]
    return ut


# ======================================================================
#  Musik
# ======================================================================
def musik():
    print("Musik")
    # Ledmotivet: långsamt, i a-moll, med en ensam engelskt horn-melodi över stråkar,
    # en harpa som räknar sekunderna och en dov puka. Tänk regn mot en taxiruta.
    tempo = 63
    L_slag = 64                                     # 16 takter à 4 slag
    lat = Lat(tempo)
    lat.program(0, 48)    # stråkar
    lat.program(1, 69)    # engelskt horn
    lat.program(2, 46)    # harpa
    lat.program(3, 47)    # puka
    lat.program(4, 32)    # kontrabas (akustisk bas)
    lat.program(5, 11)    # vibrafon
    for k, v in ((0, 70), (1, 92), (2, 68), (3, 80), (4, 84), (5, 50)):
        lat.cc(k, 7, v)
    lat.cc(5, 10, 90); lat.cc(2, 10, 40)
    # Ackord per takt
    ackord = ["Am", "Am", "F", "F", "Dm", "Dm", "E", "E", "Am", "Am", "F", "Dm6", "Bb", "F", "E", "E"]
    toner = {"Am": [57, 60, 64], "F": [53, 57, 60], "Dm": [50, 53, 57], "E": [52, 56, 59],
             "Dm6": [50, 53, 59], "Bb": [46, 53, 58]}
    bas = {"Am": 33, "F": 29, "Dm": 38, "E": 28, "Dm6": 38, "Bb": 34}
    for i, a in enumerate(ackord):
        s = i * 4
        if i % 2 == 0 or a != ackord[i - 1]:
            langd = 8 if (i + 1 < len(ackord) and ackord[i + 1] == a) else 4
            for t in toner[a]:
                lat.not_(0, t, s, langd, 52)
            lat.svall(0, s, langd, 55, 85, 65)
            lat.not_(4, bas[a], s, langd * 0.9, 70)
        # harpan: brutet ackord, långsamt
        for j, t in enumerate([toner[a][0] + 12, toner[a][1] + 12, toner[a][2] + 12, toner[a][1] + 12]):
            lat.not_(2, t, s + j, 1.5, 48 if j else 58)
        # pukan: ett dovt slag var fjärde takt, som ett hjärta
        if i % 4 == 0:
            lat.not_(3, 45, s, 2, 64)
        if i % 4 == 2:
            lat.not_(3, 40, s + 2, 2, 50)
    # Melodin (engelskt horn): (ton, start i slag, längd)
    mel = [(76, 4, 3), (74, 7, 1), (72, 8, 2), (71, 10, 2), (69, 12, 6),
           (72, 20, 2), (74, 22, 1), (76, 23, 1), (77, 24, 4), (76, 28, 2), (74, 30, 2),
           (71, 32, 3), (69, 35, 1), (68, 36, 6),
           (76, 44, 2), (81, 46, 2), (79, 48, 3), (77, 51, 1), (76, 52, 2), (74, 54, 2),
           (72, 56, 2), (71, 58, 2), (68, 60, 4)]
    for t, s, l in mel:
        lat.not_(1, t, s, l, 74)
        if l >= 2:
            lat.svall(1, s, l, 60, 95, 70)
    # vibrafonen: enstaka toner, som gatlyktor
    for t, s in ((88, 14), (84, 30), (83, 46), (80, 62)):
        lat.not_(5, t, s, 3, 40)
    CACHE.mkdir(exist_ok=True)
    mid = CACHE / "orfeus_tema.mid"
    lat.spara(mid)
    wav = rendera(mid, CACHE / "orfeus_tema.wav", gain=0.6, rumstorlek=0.85, klangniva=0.6)
    y = las_wav(wav)
    L = int(L_slag * 60 / tempo * SR)
    y = slinga_med_svans(y, L)
    till_mp3(spara_wav("orfeus_tema_s", norm(y)), "tema", kbps=128, normal=-3)

    # Slutackord: stråkar som löser upp sig i A-dur (pikardisk ters), långsamt
    lat = Lat(50)
    lat.program(0, 48); lat.program(1, 69); lat.program(2, 46)
    lat.cc(0, 7, 80); lat.cc(1, 7, 88)
    for t in (45, 52, 57, 60, 65):
        lat.not_(0, t, 0, 4, 55)
    lat.svall(0, 0, 4, 50, 90, 70)
    for t in (45, 52, 57, 61, 64, 69):
        lat.not_(0, t, 4, 7, 60)
    lat.svall(0, 4, 7, 60, 95, 40)
    lat.not_(1, 73, 4.5, 6, 70); lat.svall(1, 4.5, 6, 60, 90, 40)
    for j, t in enumerate((57, 61, 64, 69, 73, 76)):
        lat.not_(2, t, 4 + j * 0.25, 4, 50)
    mid = CACHE / "orfeus_slut.mid"
    lat.spara(mid)
    wav = rendera(mid, CACHE / "orfeus_slut.wav", gain=0.6, rumstorlek=0.9, klangniva=0.65)
    t = CACHE / "orfeus_slut_t.wav"
    kor("sox", wav, t, "reverse", "silence", "1", "0.01", "-55d", "reverse")
    till_mp3(t, "slut", kbps=128, normal=-3)
    return {"tema": L}


# ======================================================================
#  Miljöslingor
# ======================================================================
def miljo():
    print("Miljöslingor")
    L = SLINGLANGD
    n = int(L * SR)
    langder = {}

    def spara(namn, st, overlapp=2.0):
        langder[namn] = gor_slinga(namn, st.astype(np.float32), overlapp=overlapp)

    # Vind ute: rosa brus genom ett bandpass som sveper långsamt, plus ett ylande som kommer och går
    def vind(sek, lo, hi, ylande=0.0, seed=1):
        r = np.random.default_rng(seed)
        m = int(sek * SR)
        st = stereo_brus(sek, lo, hi, r)
        mod = lfo(sek, 0.07, 0.6) * lfo(sek, 0.19, 0.3, fas=1.3)
        st *= mod[:, None]
        if ylande:
            f = 300 + 180 * np.sin(2 * np.pi * 0.05 * np.arange(m) / SR) + 60 * np.sin(2 * np.pi * 0.13 * np.arange(m) / SR)
            yl = filt(brus(m, r), "band", (150, 1400))
            yl = resonans(yl, 420, 6) * 0.4 + resonans(yl, 610, 8) * 0.25
            yl *= (lfo(sek, 0.045, 1.0) ** 3) * ylande
            st += np.stack([yl, yl * 0.8], axis=1) * (0.6 + 0.4 * np.sin(f / 300))[:, None] * 0.2
        return st
    spara("vind", vind(L + 2, 120, 2200, ylande=0.6, seed=3), 2.0)

    # Vind inne: dovare, som vind runt hörnet av ett hus, med ett fönster som skallrar ibland
    st = vind(L + 2, 60, 700, seed=4) * 0.8
    for t in (5.3, 5.45, 16.1, 16.22, 16.4):
        k = plus(knack(900, 10, 0.25, 0.08), knack(1500, 14, 0.12, 0.06))
        lagg(st, panorera(k, 0.3), t)
    spara("vind_inne", st)

    # Stad: avlägsen trafik och ett buller som stiger och sjunker, en bilhorn långt borta
    st = stereo_brus(L + 2, 40, 500, RNG) * (lfo(L + 2, 0.11, 0.4) * lfo(L + 2, 0.031, 0.3))[:, None]
    tut = (oscillator(np.full(int(0.5 * SR), 392.0), "saw", 6) + oscillator(np.full(int(0.5 * SR), 494.0), "saw", 6)) * hylsa(int(0.5 * SR), 0.03, 0.4)
    tut = filt(tut, "lp", 1500) * 0.05
    lagg(st, panorera(tut, -0.6), 9.0)
    spara("stad", st)

    # Sal: tyst rumston i en stor stenbyggnad, svagt nätbrum
    m = int((L + 2) * SR)
    st = stereo_brus(L + 2, 50, 900, RNG) * 0.35
    brum = (sinus(50, L + 2) * 0.05 + sinus(100, L + 2) * 0.03)
    st += np.stack([brum, brum], axis=1)
    spara("sal", st)

    # Lysrör: brum på 100 Hz med övertoner och ett knastrande som kommer och går
    m = int((L + 2) * SR)
    s = sum(sinus(100 * k, L + 2) / k ** 1.3 for k in range(1, 9)) * 0.2
    s += filt(brus(m), "band", (2000, 7000)) * 0.03 * (lfo(L + 2, 0.4, 1.0) ** 6)
    s = filt(s, "hp", 60)
    spara("lysror", np.stack([s, s * 0.95], axis=1))

    # Propeller: fyra motorer på tomgång som svävar mot varandra
    m = int((L + 2) * SR)
    s = np.zeros(m, np.float32)
    for i, f in enumerate((21.0, 21.4, 20.7, 22.1)):
        puls = oscillator(np.full(m, f), "saw", 12)
        s += filt(puls, "lp", 700) * 0.3
        s += filt(brus(m, np.random.default_rng(i)), "band", (80, 400)) * 0.1 * (0.5 + 0.5 * np.sin(2 * np.pi * f * np.arange(m) / SR))
    s = np.tanh(s * 1.5)
    spara("propeller", np.stack([s, s * 0.9], axis=1))

    # Brum: en dieselgenerator vid gränsen, låg och envis
    m = int((L + 2) * SR)
    puls = oscillator(np.full(m, 25.0), "saw", 10)
    s = filt(puls, "lp", 300) * 0.5 + filt(brus(m), "band", (40, 200)) * 0.2
    spara("brum", np.stack([s, s], axis=1))

    # Vatten: floden under bron, långsamma kluckande vågor
    st = stereo_brus(L + 2, 150, 1800, RNG) * 0.4 * lfo(L + 2, 0.23, 0.7)[:, None]
    for t in np.arange(0.5, L, 1.7):
        k = knack(RNG.uniform(250, 500), 3, 0.15, 0.2, brusighet=2)
        lagg(st, panorera(k, RNG.uniform(-0.7, 0.7)), t + RNG.uniform(0, 0.6))
    spara("vatten", st)
    return langder


# ======================================================================
#  Effekter
# ======================================================================
def effekter():
    print("Effekter")

    # Vattenkokare: ett ångande sus som stiger till en ren visselton
    sek = 3.2
    m = int(sek * SR)
    f = frekvenskurva([(0, 1400), (1.2, 1900), (2.4, 2150), (3.2, 2100)], sek)
    ton = oscillator(f, "sin") * np.clip(np.linspace(-0.3, 1.2, m), 0, 1) * hylsa(m, 0.01, 2.0, 1.0)
    ton += oscillator(f * 2, "sin") * 0.15 * np.clip(np.linspace(-0.5, 1, m), 0, 1)
    sus = filt(brus(m), "band", (1500, 6000)) * 0.25 * np.linspace(0.3, 1, m)
    x = (ton * 0.5 + sus) * np.minimum(1, (sek - np.arange(m) / SR) / 0.3)
    gor_effekt("vissla", x, rum=30, efterklang=30)

    # Skrivmaskin: tangentslag i en ojämn rytm, en klocka och vagnen som går tillbaka
    x = tyst(4.5)
    t = 0.1
    for i in range(26):
        k = plus(knack(RNG.uniform(1800, 2600), 5, 0.6, 0.06), knack(RNG.uniform(180, 260), 3, 0.5, 0.08))
        lagg(x, k, t)
        t += RNG.uniform(0.07, 0.17) + (0.25 if i in (5, 11, 19) else 0)
    lagg(x, klocka(2600, 1.0, vol=0.25), t + 0.05)
    lagg(x, friktion(0.5, 300, 150, (900, 1700), q=8, vol=0.04), t + 0.25)
    lagg(x, knack(300, 4, 0.8, 0.1), t + 0.78)
    gor_effekt("skrivmaskin", x, rum=20, efterklang=25)

    # Radio: brus som sveps över skalan, fragment av röster och musik
    sek = 2.4
    m = int(sek * SR)
    b = brus(m) * 0.4
    svep = np.zeros(m, np.float32)
    f = frekvenskurva([(0, 600), (sek, 2400)], sek)
    svep += oscillator(f, "sin") * 0.15 * (np.sin(2 * np.pi * 3 * np.arange(m) / SR) > 0.6)
    rost = filt(oscillator(frekvenskurva([(0, 140), (0.4, 180), (0.8, 120), (1.2, 160)], sek), "saw", 10), "band", (300, 2500)) * 0.4
    rost *= lfo(sek, 4.5, 1.0) * hylsa(m, 0.6, 0.6)
    x = filt(b + svep + rost, "band", (250, 3500)) * hylsa(m, 0.02, 1.6)
    gor_effekt("radio", x, rum=15, efterklang=20)

    # Sten: en tung sten som skrapar ut ur en mur och sätts tillbaka
    x = tyst(2.2)
    lagg(x, friktion(0.7, 80, 140, (300, 650, 1200), q=3, vol=0.12) + filt(brus(int(0.7 * SR)), "band", (200, 1500)) * 0.2, 0.05)
    lagg(x, knack(160, 2, 1.0, 0.25, brusighet=3), 0.85)
    lagg(x, friktion(0.5, 120, 70, (280, 600), q=3, vol=0.1), 1.3)
    lagg(x, knack(140, 2, 0.8, 0.25, brusighet=3), 1.85)
    gor_effekt("sten", x, rum=60, efterklang=50)

    # Stämpel: en gummistämpel mot papper på en träskiva
    x = tyst(0.8)
    lagg(x, plus(knack(120, 1.5, 1.0, 0.2, brusighet=2), knack(900, 3, 0.3, 0.05)), 0.02)
    lagg(x, filt(brus(int(0.05 * SR)), "band", (2000, 7000)) * hylsa(int(0.05 * SR), 0.001, 0.01) * 0.5, 0.0)
    gor_effekt("stampel", x, rum=25, efterklang=20)

    # Flyg: propellermotorer som drar upp till full kraft och försvinner
    sek = 7.0
    m = int(sek * SR)
    s = np.zeros(m, np.float32)
    for i, f0 in enumerate((20.0, 20.5, 21.2, 19.6)):
        f = frekvenskurva([(0, f0), (3.0, f0 * 2.2), (sek, f0 * 2.4)], sek)
        s += filt(oscillator(f, "saw", 12), "lp", 1200) * 0.3
    s += filt(brus(m), "band", (100, 1500)) * 0.3 * np.linspace(0.3, 1, m)
    s = np.tanh(s * 1.4) * hylsa(m, 2.5, 3.0) * np.minimum(1, (sek - np.arange(m) / SR) / 2.0)
    gor_effekt("flyg", s, rum=40, efterklang=40)

    # Bil: en motor som startar och kör iväg
    sek = 4.5
    m = int(sek * SR)
    f = frekvenskurva([(0, 9), (0.6, 9), (0.8, 28), (1.4, 18), (2.2, 34), (sek, 30)], sek)
    s = filt(oscillator(f, "saw", 14), "lp", 900) * 0.6
    s[:int(0.6 * SR)] *= (np.sin(2 * np.pi * 8 * np.arange(int(0.6 * SR)) / SR) > 0)   # startmotorn
    s = np.tanh(s * 2) * np.minimum(1, (sek - np.arange(m) / SR) / 2.0)
    gor_effekt("bil", s, rum=30, efterklang=30)

    # Taxi: dieselmotorn som tuffar, en bildörr som slår igen
    sek = 3.0
    m = int(sek * SR)
    s = filt(oscillator(np.full(m, 13.0), "saw", 12), "lp", 500) * 0.5 + filt(brus(m), "band", (60, 400)) * 0.15
    s = np.tanh(s * 2) * hylsa(m, 0.2, 2.0)
    lagg(s, plus(knack(110, 2, 1.0, 0.3, brusighet=2), knack(700, 4, 0.3, 0.08)), 1.6)
    gor_effekt("taxi", s, rum=30, efterklang=30)

    # Spårvagn: klocka, gnissel i kurvan och muller
    sek = 5.0
    m = int(sek * SR)
    s = filt(brus(m), "band", (40, 300)) * 0.5 * hylsa(m, 1.0, 3.0)
    lagg(s, klocka(1250, 1.0, vol=0.5), 0.2)
    lagg(s, klocka(1250, 1.0, vol=0.5), 0.55)
    lagg(s, friktion(1.6, 600, 900, (2400, 3300, 4100), q=20, vol=0.025), 2.0)
    for t in np.arange(1.2, 4.6, 0.55):
        lagg(s, knack(90, 2, 0.4, 0.15, brusighet=2), t)
        lagg(s, knack(95, 2, 0.35, 0.15, brusighet=2), t + 0.12)
    gor_effekt("sparvagn", s, rum=40, efterklang=40)

    # Spårvagnsklocka på avstånd
    x = tyst(1.5)
    lagg(x, klocka(1250, 1.0, vol=0.5), 0.0)
    lagg(x, klocka(1250, 1.0, vol=0.5), 0.35)
    gor_effekt("sparvagnsklocka", filt(x, "lp", 3000), rum=80, efterklang=70, normal=-8)

    # Kråka: tre hesa kraxanden
    x = tyst(2.2)
    for i, t in enumerate((0.0, 0.55, 1.15)):
        sek = 0.32
        m = int(sek * SR)
        f = frekvenskurva([(0, 520), (0.08, 600), (sek, 430)], sek)
        k = oscillator(f, "saw", 25) + brus(m) * 0.4
        k = resonans(k, 1300, 3) + resonans(k, 2200, 4) * 0.6
        k = np.tanh(k * 3) * hylsa(m, 0.02, 0.18)
        lagg(x, k * (0.9 - 0.15 * i), t)
    gor_effekt("kraka", filt(x, "band", (400, 5000)), rum=70, efterklang=60, normal=-6)

    # Poäng: två låga vibrafontoner, diskret
    x = tyst(2.0)
    for t, f in ((0.0, 440.0), (0.18, 659.25)):
        m = int(1.6 * SR)
        ton = (sinus(f, 1.6) + sinus(f * 4, 1.6) * 0.15) * hylsa(m, 0.003, 0.6) * (1 + 0.15 * np.sin(2 * np.pi * 5 * np.arange(m) / SR))
        lagg(x, ton * 0.5, t)
    gor_effekt("poang", x, rum=50, efterklang=50, normal=-6)
    return {}


DELAR = {"musik": musik, "miljo": miljo, "effekter": effekter}

if __name__ == "__main__":
    kor_delar(DELAR, sys.argv[1:])
