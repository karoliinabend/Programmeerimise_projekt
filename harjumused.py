"""Harjumuste jälgija – projekti alfaversioon.

Autorid: Karoliina, Sabina
Eesmärk: jälgida harjumuste täitmist viimase seitsme päeva jooksul.

Allikad: kursuse õppematerjalid ning Pythoni standardteekide
tkinter, json, datetime, pathlib ja functools dokumentatsioon.

Tehisaru abi: ChatGPT/Codexit kasutasime uute vahendite õppimiseks
ja programmi algversiooni koostamiseks: tkinter ja ttk akna ning
nuppude loomiseks, json andmete salvestamiseks, datetime kuupäevade
leidmiseks, pathlib failitee määramiseks ning functools.partial
nuppude sidumiseks kindla harjumuse ja päevaga."""

import json
import tkinter as tk
from datetime import date, timedelta
from functools import partial
from pathlib import Path
from tkinter import messagebox, ttk


def loe_andmed(failitee):
    """Loeb harjumused failist; faili puudumisel tagastab tühja sõnastiku."""
    try:
        fail = open(failitee, "r", encoding="utf-8")
    except FileNotFoundError:
        return {}

    try:
        andmed = json.load(fail)
    finally:
        fail.close()

    # Kontroll aitab vältida vigase andmefaili kogemata ülekirjutamist.
    if not isinstance(andmed, dict):
        raise ValueError("Andmefail peab sisaldama sõnastikku.")
    for nimi in andmed:
        if not isinstance(nimi, str) or not nimi.strip():
            raise ValueError("Harjumuse nimi peab olema tekst.")
        if not isinstance(andmed[nimi], list):
            raise ValueError("Harjumuse kuupäevad peavad olema järjendis.")
        for päev in andmed[nimi]:
            date.fromisoformat(päev)
    return andmed


def salvesta_andmed(failitee, andmed):
    """Salvestab sõnastiku JSON-faili, kasutades enne ajutist faili."""
    ajutine = failitee.with_suffix(".tmp")
    fail = open(ajutine, "w", encoding="utf-8")
    try:
        json.dump(andmed, fail, ensure_ascii=False, indent=4)
    finally:
        fail.close()
    ajutine.replace(failitee)


def leia_päevad(täna):
    """Tagastab viimase seitsme päeva kuupäevad vanemast uuemani."""
    päevad = []
    for i in range(6, -1, -1):
        päevad.append(täna - timedelta(days=i))
    return päevad


def main():
    """Loob akna, loeb andmed ning ühendab nupud tegevustega."""
    aken = tk.Tk()
    aken.title("Minu harjumused · alfaversioon")
    aken.geometry("1050x570")
    aken.minsize(980, 420)
    aken.configure(bg="#f6f4f8")

    stiil = ttk.Style(aken)
    stiil.theme_use("clam")
    stiil.configure("TFrame", background="#f6f4f8")
    stiil.configure("TLabel", background="#f6f4f8", font=("Segoe UI", 10))
    stiil.configure("Pealkiri.TLabel", font=("Segoe UI", 23, "bold"), foreground="#32134f")
    stiil.configure("Päis.TLabel", font=("Segoe UI", 10, "bold"))
    stiil.configure("TButton", font=("Segoe UI", 10), padding=8)

    # Andmefail asub alati selle programmifailiga samas kaustas.
    failitee = Path(__file__).resolve().parent / "harjumused.json"
    try:
        harjumused = loe_andmed(failitee)
    except (OSError, ValueError, TypeError):
        messagebox.showerror(
            "Andmete lugemine ebaõnnestus",
            "Faili harjumused.json ei saanud lugeda. Tee failist koopia ja "
            "kontrolli selle sisu. Programm sulgub andmeid muutmata.",
            parent=aken
        )
        aken.destroy()
        return

    sisu = ttk.Frame(aken, padding=24)
    sisu.pack(fill="both", expand=True)
    ttk.Label(sisu, text="Minu harjumused", style="Pealkiri.TLabel").pack(anchor="w")
    ttk.Label(sisu, text="Märgi, millistel päevadel harjumuse täitsid.").pack(anchor="w", pady=(4, 18))

    lisamise_rida = ttk.Frame(sisu)
    lisamise_rida.pack(fill="x", pady=(0, 14))
    ttk.Label(lisamise_rida, text="Uus harjumus:").pack(side="left", padx=(0, 10))
    sisestus = ttk.Entry(lisamise_rida, width=34, font=("Segoe UI", 11))
    sisestus.pack(side="left", padx=(0, 10))
    teade = tk.StringVar(value="")

    # Keritav ala hoiab ka pikema harjumuste loendi kasutatavana.
    tabeli_ala = ttk.Frame(sisu)
    tabeli_ala.pack(fill="both", expand=True)
    lõuend = tk.Canvas(tabeli_ala, bg="#f6f4f8", highlightthickness=0)
    kerimisriba = ttk.Scrollbar(tabeli_ala, orient="vertical", command=lõuend.yview)
    lõuend.configure(yscrollcommand=kerimisriba.set)
    lõuend.pack(side="left", fill="both", expand=True)
    tabel = ttk.Frame(lõuend)
    lõuend.create_window((0, 0), window=tabel, anchor="nw")

    def uuenda_kerimisala(sündmus):
        """Näitab kerimisriba ainult siis, kui kõik read aknasse ei mahu."""
        lõuend.configure(scrollregion=lõuend.bbox("all"))
        if tabel.winfo_reqheight() > lõuend.winfo_height():
            if not kerimisriba.winfo_manager():
                kerimisriba.pack(side="right", fill="y")
        else:
            kerimisriba.pack_forget()
            lõuend.yview_moveto(0)

    tabel.bind("<Configure>", uuenda_kerimisala)
    lõuend.bind("<Configure>", uuenda_kerimisala)
    # Jätame ruudukeste muutujad alles kogu tabeli kuvamise ajaks.
    ruudud = []

    def salvesta():
        """Salvestab muudatuse ja annab kasutajale teada, kas see õnnestus."""
        try:
            salvesta_andmed(failitee, harjumused)
        except OSError:
            messagebox.showerror(
                "Salvestamine ebaõnnestus",
                "Muudatust ei salvestatud. Kontrolli, et programmi kausta saab kirjutada.",
                parent=aken
            )
            return False
        teade.set("")
        return True

    def märgi(nimi, päev, ruut):
        """Lisab või eemaldab täitmiskuupäeva vastavalt ruudukesele."""
        varasemad = harjumused[nimi].copy()
        if ruut.get():
            if päev not in harjumused[nimi]:
                harjumused[nimi].append(päev)
        elif päev in harjumused[nimi]:
            harjumused[nimi].remove(päev)

        if not salvesta():
            harjumused[nimi] = varasemad
        kuva_tabel()

    def kuva_tabel():
        """Kuvab harjumused, päeva ruudukesed ja täitmiste arvu."""
        for element in tabel.winfo_children():
            element.destroy()
        ruudud.clear()
        täna = date.today()
        päevad = leia_päevad(täna)
        ttk.Label(tabel, text="Harjumus", width=29, style="Päis.TLabel").grid(row=0, column=0, sticky="w", pady=12)

        for j in range(len(päevad)):
            pealkiri = päevad[j].strftime("%d.%m")
            if päevad[j] == täna:
                pealkiri += "\ntäna"
            ttk.Label(tabel, text=pealkiri, width=7, anchor="center", style="Päis.TLabel").grid(row=0, column=j + 1)
        ttk.Label(tabel, text="", width=10).grid(row=0, column=8)

        i = 1
        for nimi in harjumused:
            ttk.Label(tabel, text=nimi, wraplength=200).grid(row=i, column=0, sticky="w", pady=12)
            täitmisi = 0
            for j in range(len(päevad)):
                päev = päevad[j].isoformat()
                täidetud = päev in harjumused[nimi]
                if täidetud:
                    täitmisi += 1
                ruut = tk.BooleanVar(value=täidetud)
                ruudud.append(ruut)
                # partial jätab nupule meelde just selle harjumuse ja päeva.
                # Ilma indikaatorita värvub kogu ruut; X-i ega linnukest ei kuvata.
                nupp = tk.Checkbutton(
                    tabel, variable=ruut, indicatoron=False,
                    text="", width=2, height=1, font=("Segoe UI", 10),
                    background="white", selectcolor="#32134f",
                    activebackground="#e9e1f0", relief="solid",
                    offrelief="solid", borderwidth=1, highlightthickness=1,
                    highlightbackground="#d2c6df", cursor="hand2",
                    command=partial(märgi, nimi, päev, ruut)
                )
                nupp.grid(row=i, column=j + 1)

            ttk.Label(tabel, text=f"{täitmisi}/7").grid(row=i, column=8, sticky="w")
            i += 1

        if not harjumused:
            ttk.Label(tabel, text="Harjumusi pole veel lisatud.").grid(row=1, column=0, columnspan=9, sticky="w", pady=22)

    def lisa_harjumus():
        """Lisab uue harjumuse; tühja või korduvat nime ei lisa."""
        nimi = sisestus.get().strip()
        if not nimi:
            teade.set("Kirjuta kõigepealt harjumuse nimi.")
            return
        if len(nimi) > 45:
            teade.set("Harjumuse nimi võib olla kuni 45 märki pikk.")
            return
        for olemasolev in harjumused:
            if olemasolev.casefold() == nimi.casefold():
                teade.set("See harjumus on juba olemas.")
                return

        harjumused[nimi] = []
        if salvesta():
            sisestus.delete(0, tk.END)
        else:
            del harjumused[nimi]
        kuva_tabel()

    ttk.Button(lisamise_rida, text="Lisa harjumus", command=lisa_harjumus).pack(side="left")
    ttk.Label(sisu, text="Muudatused salvestuvad automaatselt.").pack(anchor="w", pady=(14, 0))
    ttk.Label(sisu, textvariable=teade, foreground="#32134f", wraplength=920).pack(anchor="w", pady=(6, 0))

    viimati_kuvatud = date.today()

    def kontrolli_kuupäeva():
        """Uuendab tabelit uuel päeval ka siis, kui aken jäi ööseks lahti."""
        nonlocal viimati_kuvatud
        if date.today() != viimati_kuvatud:
            kuva_tabel()
            viimati_kuvatud = date.today()
        aken.after(60000, kontrolli_kuupäeva)

    kuva_tabel()
    aken.after(60000, kontrolli_kuupäeva)
    sisestus.focus_set()
    aken.mainloop()


if __name__ == "__main__":
    main()
