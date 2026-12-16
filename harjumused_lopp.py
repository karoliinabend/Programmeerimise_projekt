"""Harjumuste jälgija – projekti lõppversioon.

Autorid: Karoliina Bend, Sabina Sumštšenko
Eesmärk: jälgida harjumuste täitmist käesoleva nädala või terve kuu jooksul.

Allikad: kursuse õppematerjalid ning Pythoni standardteekide tkinter
(sh messagebox ja simpledialog), json, datetime, calendar, pathlib ja
unittest dokumentatsioon.

Tehisaru abi: ChatGPT/Codexit kasutasime uute vahendite õppimiseks
ja programmi algversiooni koostamiseks (tkinteri aken ja nupud, json,
datetime, pathlib). Lõppversioonis kasutasime Claude'i abi kuuvaate
(leia_kuu_päevad, nihuta_kuud), esmaspäevast algava nädalavaate
(leia_päevad), harjumuse kustutamise ja nime muutmise, kasutusjuhendi
akna, ümarate nuppude ja ruutude (ümar_kast, ümar_nupp), tabeli
joonistamise (kuva_tabel) ning testifaili (test_harjumused.py) loomiseks.

Pidime muutma/parandama: Lisasime kuuvaate ja kasutusjuhendi.
Muutsime värve, fonti, teksti, nuppude ja kastide kuju.
Muutsime nädalavaate algama esmaspäevast ja kuuvaate algama esimesest kuupäevast.

Õppisime: kuidas teha kuuvaadet calendar-mooduliga, kuidas joonistada
tkinteri lõuendile ümarate nurkadega nuppe ning kuidas kirjutada unittest-teste.
"""

import calendar
import json
import tkinter as tk
from datetime import date, timedelta
from pathlib import Path
from tkinter import messagebox, simpledialog

# Värvid ja font
TAUST = "#f3e9eb"
PEAMINE = "#8a5a68"
HELE = "#e7d5da"
PIIR = "#c9adb5"
TEKST = "#3d2b31"
NÕRK = "#8c7a7f"
TULEVIK = "#f8f2f3"
FONT = "Times New Roman"

KUUD = ["Jaanuar", "Veebruar", "Märts", "Aprill", "Mai", "Juuni", "Juuli",
        "August", "September", "Oktoober", "November", "Detsember"]
NÄDALAPÄEVAD = ["E", "T", "K", "N", "R", "L", "P"]

JUHEND = (
    "1. Kirjuta uue harjumuse nimi lahtrisse ja vajuta „Lisa harjumus“ (või Enter).\n\n"
    "2. Klõpsa ruudul, kui täitsid harjumuse sel päeval. Uus klõps eemaldab märgi.\n"
    "Tulevikus olevaid päevi märkida ei saa.\n\n"
    "3. „Nädal“ näitab käesolevat nädalat (E–P), „Kuu“ terve kuu päevi.\n"
    "Kuuvaates saad nooltega ‹ › liikuda eelmistesse kuudesse.\n\n"
    "4. „Kokku“ näitab, mitmel möödunud päeval harjumus täideti.\n\n"
    "5. „Muuda“ muudab nime, „Kustuta“ eemaldab harjumuse.\n\n"
    "Muudatused salvestuvad automaatselt."
)

# JSON-faili asukoht: programmiga samas kaustas
FAIL = Path(__file__).resolve().parent / "harjumused.json"



def loe_andmed():
    """Loeb harjumused failist; kui faili pole, tagastab tühja sõnastiku."""
    if not FAIL.exists():
        return {}
    with open(FAIL, encoding="utf-8") as fail:
        return json.load(fail)


def salvesta_andmed(andmed):
    """Salvestab harjumused faili."""
    with open(FAIL, "w", encoding="utf-8") as fail:
        json.dump(andmed, fail, ensure_ascii=False, indent=4)


def leia_päevad(täna):
    """Tagastab selle nädala päevad esmaspäevast pühapäevani."""
    esmaspäev = täna - timedelta(days=täna.weekday())
    return [esmaspäev + timedelta(days=i) for i in range(7)]


def leia_kuu_päevad(aasta, kuu):
    """Tagastab antud kuu kõik kuupäevad (28–31 päeva)."""
    päevi = calendar.monthrange(aasta, kuu)[1]
    return [date(aasta, kuu, päev) for päev in range(1, päevi + 1)]


# Vahetab kuud edasi või tagasi (ka üle aastavahetuse)
def nihuta_kuud(aasta, kuu, samm):
    """Liigub samm kuu võrra edasi (+) või tagasi (-), arvestades aastavahetust."""
    indeks = aasta * 12 + (kuu - 1) + samm
    return indeks // 12, indeks % 12 + 1


def ümar_kast(lõuend, x1, y1, x2, y2, **valikud):
    """Joonistab õrnalt ümarate nurkadega kasti."""
    r = 6
    punktid = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return lõuend.create_polygon(punktid, smooth=True, **valikud)


def ümar_nupp(vanem, tekst, käsk, laius=100, tume=False):
    """Loob ümarate nurkadega nupu."""
    nupp = tk.Canvas(vanem, width=laius, height=32, bg=TAUST, highlightthickness=0, cursor="hand2")
    ümar_kast(nupp, 1, 1, laius - 1, 31, fill=PEAMINE if tume else TAUST, outline=PIIR, tags="kast")
    nupp.create_text(laius / 2, 16, text=tekst, font=(FONT, 12), fill="white" if tume else TEKST,
                     tags="tekst")
    nupp.bind("<Button-1>", lambda sündmus: käsk())
    return nupp


def värvi_nupp(nupp, tume):
    """Teeb nupu tumedaks (valitud) või heledaks."""
    nupp.itemconfigure("kast", fill=PEAMINE if tume else TAUST)
    nupp.itemconfigure("tekst", fill="white" if tume else TEKST)


# Programmi põhifunktsioon
def main():
    # Loeme andmed ja jätame meelde valitud vaate ning kuu
    harjumused = loe_andmed()
    olek = {"vaade": "nädal", "aasta": date.today().year, "kuu": date.today().month}

    # Loome akna ja määrame selle suuruse ning tausta
    aken = tk.Tk()
    aken.title("Minu harjumused")
    aken.geometry("1080x640")
    aken.resizable(False, False)
    aken.configure(bg=TAUST, padx=24, pady=20)
        
    # Pealkiri ja sissejuhatav lause
    päis = tk.Frame(aken, bg=TAUST)
    päis.pack(fill="x")
    tk.Label(päis, text="Minu harjumused", font=(FONT, 26, "bold"), fg=PEAMINE, bg=TAUST).pack(side="left")
    tk.Label(aken, text="Lisa endale soovitud harjumus ja märgi, millistel päevadel selle täitsid.",
             font=(FONT, 12), fg=NÕRK, bg=TAUST).pack(anchor="w", pady=(10, 20))

    # Uue harjumuse lahter (ümara äärega) ja teade
    lisamise_rida = tk.Frame(aken, bg=TAUST)
    lisamise_rida.pack(fill="x")
    tk.Label(lisamise_rida, text="Uus harjumus:", font=(FONT, 12), fg=TEKST, bg=TAUST).pack(side="left")
    lahter = tk.Canvas(lisamise_rida, width=330, height=34, bg=TAUST, highlightthickness=0)
    lahter.pack(side="left", padx=10)
    ümar_kast(lahter, 1, 1, 329, 33, fill=TAUST, outline=PIIR)
    sisestus = tk.Entry(lahter, relief="flat", bg=TAUST, fg=TEKST, font=(FONT, 13), highlightthickness=0)
    lahter.create_window(12, 17, window=sisestus, anchor="w", width=306)
    teade = tk.Label(lisamise_rida, text="", font=(FONT, 12), fg=PEAMINE, bg=TAUST)

    # Vaate rida: silt "Vaade:" ning koht kuu noolte ja kuu nime jaoks
    vaate_rida = tk.Frame(aken, bg=TAUST)
    vaate_rida.pack(fill="x", pady=12)
    tk.Label(vaate_rida, text="Vaade:", font=(FONT, 12), fg=TEKST, bg=TAUST).pack(side="left", padx=(0, 10))
    kuu_rida = tk.Frame(vaate_rida, bg=TAUST)
    kuu_silt = tk.Label(kuu_rida, font=(FONT, 14, "bold"), fg=PEAMINE, bg=TAUST, width=16)

    # Lõuend, kuhu kogu tabel joonistatakse
    tabel = tk.Canvas(aken, bg=TAUST, highlightthickness=0)
    tabel.pack(fill="both", expand=True)

    # Salvestab andmed ja joonistab tabeli uuesti
    def salvesta_ja_kuva():
        salvesta_andmed(harjumused)
        kuva_tabel()

    def märgi(nimi, päev):
        """Klõps ruudul lisab märke või eemaldab selle."""
        if päev in harjumused[nimi]:
            harjumused[nimi].remove(päev)
        else:
            harjumused[nimi].append(päev)
        salvesta_ja_kuva()

    # Muudab harjumuse nime
    def muuda_nime(nimi):
        # Küsime uut nime ja kontrollime, et see sobib
        uus = simpledialog.askstring("Muuda nime", "Harjumuse uus nimi:", initialvalue=nimi, parent=aken)
        if not uus or not uus.strip() or uus.strip() in harjumused:
            return
        # Uus sõnastik, et harjumuste järjekord jääks samaks
        uued = {(uus.strip() if vana == nimi else vana): päevad for vana, päevad in harjumused.items()}
        harjumused.clear()
        harjumused.update(uued)
        salvesta_ja_kuva()

    # Kustutab harjumuse pärast kinnitust
    def kustuta(nimi):
        if messagebox.askyesno("Kustuta harjumus", f"Kas kustutada harjumus „{nimi}“?", parent=aken):
            del harjumused[nimi]
            salvesta_ja_kuva()

    def nupp_tabelis(x, y, tekst, käsk):
        """Joonistab tabelisse väikese ümara nupu (Muuda/Kustuta)."""
        silt = f"nupp{x}_{y}"
        ümar_kast(tabel, x, y, x + 66, y + 26, fill=TAUST, outline=PIIR, tags=silt)
        tabel.create_text(x + 33, y + 13, text=tekst, font=(FONT, 11), fill=TEKST, tags=silt)
        tabel.tag_bind(silt, "<Button-1>", lambda sündmus: käsk())

    def kuva_tabel():
        """Joonistab tabeli: päis, harjumuste read, ruudud ja kokkuvõte."""
        tabel.delete("all")
        täna = date.today()
        kuuvaade = olek["vaade"] == "kuu"
        värvi_nupp(nädala_nupp, not kuuvaade)
        värvi_nupp(kuu_nupp, kuuvaade)

        # Valime vaate järgi päevad ja ruutude suuruse
        if kuuvaade:
            päevad = leia_kuu_päevad(olek["aasta"], olek["kuu"])
            kuu_silt.configure(text=f"{KUUD[olek['kuu'] - 1]} {olek['aasta']}")
            kuu_rida.pack(side="left", padx=20)
            samm, laius, x0 = 22, 18, 150
        else:
            päevad = leia_päevad(täna)
            kuu_rida.pack_forget()
            samm, laius, x0 = 48, 36, 220

        # Päiserida: kuupäevad ja nädalapäevad, tänane päev esile tõstetud
        tabel.create_text(0, 20, text="Harjumus", anchor="w", font=(FONT, 11, "bold"), fill=NÕRK)
        for j, päev in enumerate(päevad):
            x = x0 + j * samm
            pealkiri = str(päev.day) if kuuvaade else päev.strftime("%d.%m")
            if päev == täna:
                ümar_kast(tabel, x - 2, 0, x + laius + 2, 40, fill=HELE, outline=HELE)
            tabel.create_text(x + laius / 2, 20, text=f"{pealkiri}\n{NÄDALAPÄEVAD[päev.weekday()]}",
                              font=(FONT, 11, "bold"), fill=PEAMINE if päev == täna else NÕRK,
                              justify="center")
        x_kokku = x0 + len(päevad) * samm + 10
        tabel.create_text(x_kokku, 20, text="Kokku", anchor="w", font=(FONT, 11, "bold"), fill=NÕRK)

        # Iga harjumuse rida
        for i, nimi in enumerate(harjumused):
            y = 64 + i * 50
            tabel.create_text(0, y + 12, text=nimi, anchor="w", font=(FONT, 13), fill=TEKST,
                              width=x0 - 10)
            # Päevaruudud: märgitud on tume, tulevikupäeva ei saa klõpsata
            täidetud = 0
            for j, päev in enumerate(päevad):
                x = x0 + j * samm
                märgitud = päev.isoformat() in harjumused[nimi]
                täidetud += märgitud
                if päev > täna:  # tulevikus olevaid päevi märkida ei saa
                    ümar_kast(tabel, x, y, x + laius, y + 24, fill=TULEVIK, outline=HELE)
                    continue
                ruut = ümar_kast(tabel, x, y, x + laius, y + 24, outline=PIIR,
                                 fill=PEAMINE if märgitud else TAUST)
                tabel.tag_bind(ruut, "<Button-1>",
                               lambda sündmus, n=nimi, p=päev.isoformat(): märgi(n, p))
            möödunud = len([päev for päev in päevad if päev <= täna])
            tabel.create_text(x_kokku, y + 12, text=f"{täidetud}/{möödunud}", anchor="w",
                              font=(FONT, 12, "bold"), fill=PEAMINE)
            nupp_tabelis(x_kokku + 50, y - 1, "Muuda", lambda n=nimi: muuda_nime(n))
            nupp_tabelis(x_kokku + 122, y - 1, "Kustuta", lambda n=nimi: kustuta(n))

        # Vihje, kui harjumusi veel pole
        if not harjumused:
            tabel.create_text(0, 70, text="Harjumusi pole veel lisatud.", anchor="w",
                              font=(FONT, 12), fill=NÕRK)
                
    # Lisab uue harjumuse (nupu või Enteriga)
    def lisa_harjumus(sündmus=None):
        # Kontrollime nime ja lisame harjumuse
        nimi = sisestus.get().strip()
        if not nimi:
            teade.configure(text="Kirjuta kõigepealt harjumuse nimi.")
        elif nimi in harjumused:
            teade.configure(text="See harjumus on juba olemas.")
        else:
            harjumused[nimi] = []
            sisestus.delete(0, tk.END)
            teade.configure(text="")
            salvesta_ja_kuva()
        # Näitame teadet nupu kõrval
        teade.pack(side="left", padx=10)

    # Vahetab nädala- ja kuuvaate vahel
    def vali_vaade(vaade):
        olek["vaade"] = vaade
        kuva_tabel()

    # Liigub eelmisse või järgmisse kuusse, aga mitte tulevikku
    def muuda_kuud(samm):
        aasta, kuu = nihuta_kuud(olek["aasta"], olek["kuu"], samm)
        if (aasta, kuu) <= (date.today().year, date.today().month):  # tulevikku ei lähe
            olek["aasta"], olek["kuu"] = aasta, kuu
            kuva_tabel()
                
    # Avab juhendiakna
    def näita_juhendit():
        juhend = tk.Toplevel(aken, bg=TAUST, padx=24, pady=20)
        juhend.title("Kasutusjuhend")
        tk.Label(juhend, text="Kasutusjuhend", font=(FONT, 14, "bold"), fg=PEAMINE, bg=TAUST).pack(anchor="w")
        tk.Label(juhend, text=JUHEND, font=(FONT, 12), fg=TEKST, bg=TAUST, justify="left").pack(pady=12)
        ümar_nupp(juhend, "OK", juhend.destroy, 90).pack()

    # Juhendi ja lisamise nupp; Enter lisab samuti harjumuse
    ümar_nupp(päis, "Juhend", näita_juhendit, 90).pack(side="right")
    ümar_nupp(lisamise_rida, "Lisa harjumus", lisa_harjumus, 130, tume=True).pack(side="left")
    sisestus.bind("<Return>", lisa_harjumus)
    # Nädal/Kuu nupud
    nädala_nupp = ümar_nupp(vaate_rida, "Nädal", lambda: vali_vaade("nädal"), 80)
    nädala_nupp.pack(side="left")
    kuu_nupp = ümar_nupp(vaate_rida, "Kuu", lambda: vali_vaade("kuu"), 80)
    kuu_nupp.pack(side="left", padx=6)
    # Kuu nooled ja kuu nimi
    ümar_nupp(kuu_rida, "‹", lambda: muuda_kuud(-1), 36).pack(side="left")
    kuu_silt.pack(side="left")
    ümar_nupp(kuu_rida, "›", lambda: muuda_kuud(1), 36).pack(side="left")
    # Märkus akna allosas
    tk.Label(aken, text="Muudatused salvestuvad automaatselt.", font=(FONT, 12), fg=NÕRK,
             bg=TAUST).pack(anchor="w")

    # Joonistame tabeli, paneme kursori lahtrisse ja käivitame akna
    kuva_tabel()
    sisestus.focus_set()
    aken.mainloop()


# Programm käivitub ainult siis, kui faili avatakse otse (mitte testifailist)
if __name__ == "__main__":
    main()
