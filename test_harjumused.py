"""
Harjumuste jälgija testid. Käivitada Thonnys samas kaustas, kus on harjumused_lopp.py.
Testifaili on vaja, et automaatselt kontrollida, kas kuupäevad arvutatakse õigesti. 
Kõige olulisem on, et nädal algaks esmaspäevast ja et kuu vahetus, aastavahetus ning eri pikkusega kuud (ka liigaasta veebruar) töötaksid.
Käsitsi testides peaks iga juhtumi jaoks ootama õiget kuupäeva või kella muutma. Testifail kontrollib kõik need juhtumid ühe klõpsuga ära.
"""

import unittest
from datetime import date

import harjumused_lopp as h


class Testid(unittest.TestCase):

    # Nädal algab alati esmaspäevast ja lõpeb pühapäeval
    def test_nädal_algab_esmaspäevast(self):
        päevad = h.leia_päevad(date(2026, 12, 16))  # kolmapäev
        self.assertEqual(päevad[0], date(2026, 12, 14))  # esmaspäev
        self.assertEqual(päevad[-1], date(2026, 12, 20))  # pühapäev
        self.assertEqual(len(päevad), 7)
        self.assertEqual(h.leia_päevad(date(2026, 12, 14))[0], date(2026, 12, 14))  # täna on esmaspäev
        self.assertEqual(h.leia_päevad(date(2026, 12, 20))[0], date(2026, 12, 14))  # täna on pühapäev

    # Nädal, mis ulatub järgmisse aastasse
    def test_nädal_üle_aastavahetuse(self):
        päevad = h.leia_päevad(date(2026, 12, 30))
        self.assertEqual(päevad[0], date(2026, 12, 28))
        self.assertEqual(päevad[-1], date(2027, 1, 3))

    # Nädal üle eri pikkusega kuude vahetuse (ka liigaasta veebruar)
    def test_nädal_üle_lühikese_ja_pika_kuu(self):
        self.assertEqual(h.leia_päevad(date(2028, 3, 1))[1], date(2028, 2, 29))  # liigaasta veebruar
        self.assertEqual(h.leia_päevad(date(2027, 3, 2))[0], date(2027, 3, 1))  # pärast 28-päevast veebruari
        self.assertEqual(h.leia_päevad(date(2027, 4, 30))[-1], date(2027, 5, 2))  # aprill 30 päeva

    # Igas kuus on õige arv päevi
    def test_kuude_pikkused(self):
        self.assertEqual(len(h.leia_kuu_päevad(2027, 1)), 31)
        self.assertEqual(len(h.leia_kuu_päevad(2027, 2)), 28)
        self.assertEqual(len(h.leia_kuu_päevad(2028, 2)), 29)
        self.assertEqual(len(h.leia_kuu_päevad(2027, 4)), 30)

    # Kuu vahetamine üle aastavahetuse
    def test_kuu_vahetus_üle_aastavahetuse(self):
        self.assertEqual(h.nihuta_kuud(2026, 12, 1), (2027, 1))
        self.assertEqual(h.nihuta_kuud(2027, 1, -1), (2026, 12))


if __name__ == "__main__":
    unittest.main(verbosity=2)
