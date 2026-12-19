"""Tests voor scripts/bijwerken.py en voor de samenhang van de gegevens in data/."""
import csv
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("bijwerken", ROOT / "scripts" / "bijwerken.py")
bw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bw)

PAGINA = """<html><head><script>var betaal = "PayPal Skrill";</script><style>.ideal{}</style></head><body>
<footer><img src="/img/Trustly_logo.svg" alt="Trustly"><img src="/x/visa-logo.svg" alt="">
<p>Storten kan met iDEAL, Mastercard of Wero.</p><p>Een revolutionaire ideale bonus voor nieuwe spelers.</p>
<p>%s</p></footer></body></html>""" % ("woord " * 200)


class Lezen(unittest.TestCase):
    def test_logo_en_tekst(self):
        g, woorden = bw.zoek_methoden(PAGINA)
        self.assertEqual(g["Trustly"]["bewijs"], "logo")
        self.assertEqual(g["Visa"]["bewijs"], "logo")
        self.assertEqual(g["iDEAL"]["bewijs"], "tekst")
        self.assertIn("Mastercard", g)
        self.assertIn("Wero", g)
        self.assertGreater(woorden, 150)

    def test_script_en_stijl_tellen_niet(self):
        g, _ = bw.zoek_methoden(PAGINA)
        self.assertNotIn("PayPal", g)
        self.assertNotIn("Skrill", g)

    def test_losse_woorden_zijn_geen_methode(self):
        g, _ = bw.zoek_methoden(PAGINA)
        self.assertNotIn("Revolut", g)  # 'revolutionaire'

    def test_ideale_is_geen_ideal(self):
        g, _ = bw.zoek_methoden("<p>Een ideale start</p>")
        self.assertNotIn("iDEAL", g)

    def test_crypto_telt_alleen_als_logo(self):
        g, _ = bw.zoek_methoden("<p>Betaal met Bitcoin</p><img alt=\"Litecoin\">")
        self.assertNotIn("Bitcoin", g)
        self.assertIn("Litecoin", g)

    def test_fragment_hoogstens_twaalf_woorden_voor_tekst(self):
        g, _ = bw.zoek_methoden("<p>" + "a " * 30 + "Wero " + "b " * 30 + "</p>")
        self.assertLessEqual(len(g["Wero"]["fragment"].split()), 12)


class Bouwen(unittest.TestCase):
    def test_statussen(self):
        casinos = [
            {"casino": "A", "domein": "a.nl", "paginas": ["https://a.nl/"]},
            {"casino": "B", "domein": "b.nl", "paginas": ["https://b.nl/"]},
            {"casino": "C", "domein": "c.nl", "paginas": ["https://c.nl/"]},
            {"casino": "D", "domein": "d.nl", "paginas": [], "uitgesloten": True, "reden": "robots"},
        ]
        pagina = {"https://a.nl/": (200, PAGINA), "https://b.nl/": (200, "<p>kort</p>"), "https://c.nl/": (403, "")}
        rijen, uit = bw.bouw(casinos, lambda u: pagina[u], "2026-12-15")
        st = {c["domein"]: c["status"] for c in uit}
        self.assertEqual(st, {"a.nl": "gelezen", "b.nl": "niet gelezen", "c.nl": "niet gelezen", "d.nl": "niet gelezen"})
        self.assertEqual({r["domein"] for r in rijen}, {"a.nl"})
        self.assertEqual([c for c in uit if c["domein"] == "c.nl"][0]["reden"], "HTTP 403")

    def test_mislukte_lezing_houdt_regels_en_stand(self):
        oud = [{"casino": "A", "domein": "a.nl", "methode": "iDEAL", "gelezen_op": "2026-12-16"},
               {"casino": "B", "domein": "b.nl", "methode": "Visa", "gelezen_op": "2026-12-16"}]
        casinos = [{"casino": "A", "domein": "a.nl", "paginas": ["https://a.nl/"], "status": "gelezen", "gelezen_op": "2026-12-16"},
                   {"casino": "B", "domein": "b.nl", "paginas": ["https://b.nl/"], "status": "gelezen", "gelezen_op": "2026-12-16"}]
        pagina = {"https://a.nl/": (200, "<p>kort</p>"), "https://b.nl/": (503, "")}
        rijen, uit = bw.bouw(casinos, lambda u: pagina[u], "2026-12-18", oud)
        self.assertEqual(rijen, oud)
        self.assertEqual({c["domein"]: (c["status"], c["gelezen_op"], c["niet_nagelezen_op"]) for c in uit},
                         {"a.nl": ("gelezen", "2026-12-16", "2026-12-18"), "b.nl": ("gelezen", "2026-12-16", "2026-12-18")})
        self.assertEqual(bw.verschil(oud, rijen), {"erbij": [], "weg": []})

    def test_verschil(self):
        oud = [{"domein": "a.nl", "methode": "iDEAL"}, {"domein": "a.nl", "methode": "Visa"}]
        nieuw = [{"domein": "a.nl", "methode": "iDEAL"}, {"domein": "a.nl", "methode": "Wero"}]
        self.assertEqual(bw.verschil(oud, nieuw), {"erbij": ["a.nl: Wero"], "weg": ["a.nl: Visa"]})


class Gegevens(unittest.TestCase):
    def setUp(self):
        self.rijen = json.loads((ROOT / "data" / "betaalmethoden.json").read_text(encoding="utf-8"))
        self.casinos = json.loads((ROOT / "data" / "casinos.json").read_text(encoding="utf-8"))

    def test_elke_regel_heeft_bron_en_datum(self):
        domeinen = {c["domein"] for c in self.casinos}
        for r in self.rijen:
            self.assertIn(r["domein"], domeinen)
            self.assertIn(r["methode"], bw.METHODEN)
            self.assertIn(r["bewijs"], ("logo", "tekst"))
            self.assertTrue(r["bron_url"].startswith("https://" + r["domein"]), r)
            self.assertRegex(r["gelezen_op"], r"^\d{4}-\d{2}-\d{2}$")

    def test_geen_dubbele_regels(self):
        sleutels = [(r["domein"], r["methode"]) for r in self.rijen]
        self.assertEqual(len(sleutels), len(set(sleutels)))

    def test_regels_alleen_van_gelezen_casinos(self):
        gelezen = {c["domein"] for c in self.casinos if c["status"] == "gelezen"}
        self.assertEqual({r["domein"] for r in self.rijen}, gelezen)

    def test_uitgesloten_casinos_hebben_geen_regels(self):
        uit = {c["domein"] for c in self.casinos if c.get("uitgesloten")}
        self.assertTrue(uit)
        self.assertFalse({r["domein"] for r in self.rijen} & uit)

    def test_csv_hoort_bij_json(self):
        with open(ROOT / "data" / "betaalmethoden.csv", encoding="utf-8", newline="") as f:
            rijen = list(csv.DictReader(f))
        self.assertEqual(len(rijen), len(self.rijen))
        self.assertEqual(list(rijen[0]), bw.VELDEN)


if __name__ == "__main__":
    unittest.main()
