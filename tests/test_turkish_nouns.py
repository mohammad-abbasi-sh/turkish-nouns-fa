#!/usr/bin/env python3
"""Tests for turkish-nouns-fa — run: python3 -m unittest discover -s tests -v"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "skills", "turkish-nouns-fa", "scripts",
                      "turkish_nouns.py")
DATA = os.path.join(ROOT, "skills", "turkish-nouns-fa", "data", "nouns.json")
sys.path.insert(0, os.path.join(ROOT, "skills", "turkish-nouns-fa",
                                "scripts"))
import turkish_nouns as tn


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args],
                          capture_output=True, text=True)


def form(tr, **kw):
    return tn.decline(tn.lookup(tr), **kw)["form"]


class TestHarmony(unittest.TestCase):
    def test_two_way(self):
        assert tn._two("a") == "a"
        assert tn._two("ı") == "a"
        assert tn._two("o") == "a"
        assert tn._two("u") == "a"
        assert tn._two("e") == "e"
        assert tn._two("i") == "e"
        assert tn._two("ö") == "e"
        assert tn._two("ü") == "e"

    def test_four_way(self):
        assert tn._four("a") == "ı"
        assert tn._four("ı") == "ı"
        assert tn._four("e") == "i"
        assert tn._four("i") == "i"
        assert tn._four("o") == "u"
        assert tn._four("u") == "u"
        assert tn._four("ö") == "ü"
        assert tn._four("ü") == "ü"

    def test_last_vowel(self):
        assert tn._last_vowel("kitap") == "a"
        assert tn._last_vowel("ev") == "e"
        assert tn._last_vowel("gönül") == "ü"


class TestCases(unittest.TestCase):
    def test_ev(self):
        assert form("ev", case="acc") == "evi"
        assert form("ev", case="dat") == "eve"
        assert form("ev", case="loc") == "evde"
        assert form("ev", case="abl") == "evden"
        assert form("ev", case="gen") == "evin"

    def test_araba_buffers(self):
        assert form("araba", case="acc") == "arabayı"
        assert form("araba", case="dat") == "arabaya"
        assert form("araba", case="loc") == "arabada"
        assert form("araba", case="abl") == "arabadan"
        assert form("araba", case="gen") == "arabanın"

    def test_kitap_softening(self):
        assert form("kitap", case="acc") == "kitabı"
        assert form("kitap", case="dat") == "kitaba"
        assert form("kitap", case="loc") == "kitapta"
        assert form("kitap", case="abl") == "kitaptan"
        assert form("kitap", case="gen") == "kitabın"

    def test_agac_softening(self):
        assert form("ağaç", case="acc") == "ağacı"
        assert form("ağaç", case="loc") == "ağaçta"

    def test_sokak_k_softening(self):
        assert form("sokak", case="acc") == "sokağı"
        assert form("sokak", case="loc") == "sokakta"

    def test_kopek(self):
        assert form("köpek", case="acc") == "köpeği"
        assert form("köpek", case="gen") == "köpeğin"

    def test_monosyllables_never_soften(self):
        assert form("at", case="acc") == "atı"
        assert form("ot", case="acc") == "otu"
        assert form("et", case="acc") == "eti"
        assert form("süt", case="acc") == "sütü"
        assert form("saç", case="acc") == "saçı"

    def test_monosyllable_exceptions_soften(self):
        assert form("ad", case="acc") == "adı"
        assert form("tat", case="acc") == "tadı"
        assert form("renk", case="acc") == "rengi"

    def test_locative_dt_rule(self):
        assert form("kitap", case="loc") == "kitapta"
        assert form("saat", case="loc") == "saatte"
        assert form("ev", case="loc") == "evde"
        assert form("sabah", case="loc") == "sabahta"
        assert form("akşam", case="loc") == "akşamda"
        assert form("ağaç", case="abl") == "ağaçtan"
        assert form("deniz", case="abl") == "denizden"

    def test_loanwords_no_soften(self):
        assert form("saat", case="acc") == "saati"
        assert form("millet", case="acc") == "milleti"
        assert form("hayat", case="acc") == "hayatı"
        assert form("sanat", case="acc") == "sanatı"
        assert form("devlet", case="acc") == "devleti"
        assert form("hukuk", case="acc") == "hukuku"
        assert form("merak", case="acc") == "merakı"
        assert form("ahlak", case="acc") == "ahlakı"
        assert form("evrak", case="acc") == "evrakı"
        assert form("şarkı", case="acc") == "şarkıyı"
        assert form("lezzet", case="acc") == "lezzeti"
        assert form("kuvvet", case="acc") == "kuvveti"
        assert form("şefkat", case="acc") == "şefkati"
        assert form("park", case="acc") == "parkı"
        assert form("bank", case="acc") == "bankı"
        assert form("şok", case="acc") == "şoku"
        assert form("edebiyat", case="acc") == "edebiyatı"

    def test_front_harmony_exceptions(self):
        # saat / sefkat take FRONT suffixes despite a back stem vowel
        # (saati, saatte, saatler -- never *saati/*saatta/*saatlar).
        # Neighbours with the same -at ending stay back: hayati, sanati.
        assert form("saat", case="acc") == "saati"
        assert form("saat", case="dat") == "saate"
        assert form("saat", case="loc") == "saatte"
        assert form("saat", case="abl") == "saatten"
        assert form("saat", case="gen") == "saatin"
        assert form("saat", plural=True) == "saatler"
        assert form("saat", possessive="1sg") == "saatim"
        assert form("saat", possessive="3sg") == "saati"
        assert form("saat", possessive="3pl") == "saatleri"
        assert form("saat", plural=True, possessive="1sg") == "saatlerim"
        assert form("şefkat", case="acc") == "şefkati"
        assert form("şefkat", case="gen") == "şefkatin"
        assert form("şefkat", case="loc") == "şefkatte"
        assert form("şefkat", plural=True) == "şefkatler"
        assert form("şefkat", possessive="1sg") == "şefkatim"
        assert form("şefkat", possessive="3pl") == "şefkatleri"
        assert form("hayat", case="acc") == "hayatı"
        assert form("sanat", case="acc") == "sanatı"

    def test_vowel_drop(self):
        assert form("şehir", case="acc") == "şehri"
        assert form("şehir", case="dat") == "şehre"
        assert form("şehir", case="gen") == "şehrin"
        assert form("şehir", case="loc") == "şehirde"
        assert form("gönül", case="acc") == "gönlü"
        assert form("oğul", case="acc") == "oğlu"
        assert form("isim", case="acc") == "ismi"
        assert form("ağız", case="acc") == "ağzı"
        assert form("burun", case="acc") == "burnu"
        assert form("karın", case="acc") == "karnı"
        assert form("alın", case="acc") == "alnı"
        assert form("sabır", case="acc") == "sabrı"
        assert form("omuz", case="acc") == "omzu"

    def test_vakit_drop_and_harmony(self):
        # vakit drops its i AND harmonizes from the original stem:
        # vakti, vakte, vaktin, vaktim — not *vaktı.
        assert form("vakit", case="acc") == "vakti"
        assert form("vakit", case="dat") == "vakte"
        assert form("vakit", case="gen") == "vaktin"
        assert form("vakit", case="loc") == "vakitte"
        assert form("vakit", possessive="1sg") == "vaktim"

    def test_doubling(self):
        assert form("hak", case="acc") == "hakkı"
        assert form("hat", case="acc") == "hattı"
        assert form("af", case="acc") == "affı"
        assert form("his", case="acc") == "hissi"
        assert form("sır", case="acc") == "sırrı"
        assert form("şer", case="acc") == "şerri"
        assert form("zan", case="acc") == "zannı"
        assert form("ret", case="acc") == "reddi"
        assert form("ret", case="loc") == "rette"
        assert form("hak", case="loc") == "hakta"

    def test_su_special(self):
        assert form("su", case="acc") == "suyu"
        assert form("su", case="dat") == "suya"
        assert form("su", case="loc") == "suda"
        assert form("su", case="abl") == "sudan"
        assert form("su", case="gen") == "suyun"
        assert form("su", possessive="1sg") == "suyum"
        assert form("su", possessive="2sg") == "suyun"
        assert form("su", possessive="3sg") == "suyu"
        assert form("su", possessive="1pl") == "suyumuz"
        assert form("su", possessive="3pl") == "suları"

    def test_proper_nouns(self):
        assert form("İstanbul", case="acc") == "İstanbul'u"
        assert form("İstanbul", case="dat") == "İstanbul'a"
        assert form("İstanbul", case="loc") == "İstanbul'da"
        assert form("İstanbul", case="abl") == "İstanbul'dan"
        assert form("İstanbul", case="gen") == "İstanbul'un"
        assert form("Ankara", case="acc") == "Ankara'yı"
        assert form("Ankara", case="dat") == "Ankara'ya"
        assert form("Ankara", case="gen") == "Ankara'nın"
        assert form("Ankara", possessive="3sg") == "Ankara'sı"
        assert form("İzmir", case="loc") == "İzmir'de"
        assert form("Türkiye", case="acc") == "Türkiye'yi"
        assert form("Türkiye", case="dat") == "Türkiye'ye"
        assert form("Türkiye", case="gen") == "Türkiye'nin"


class TestPluralPossessive(unittest.TestCase):
    def test_plural(self):
        assert form("ev", plural=True) == "evler"
        assert form("kitap", plural=True) == "kitaplar"
        assert form("araba", plural=True) == "arabalar"
        assert form("ev", plural=True, case="acc") == "evleri"
        assert form("ev", plural=True, case="dat") == "evlere"
        assert form("kitap", plural=True, case="loc") == "kitaplarda"

    def test_possessive_table(self):
        assert form("ev", possessive="1sg") == "evim"
        assert form("ev", possessive="2sg") == "evin"
        assert form("ev", possessive="3sg") == "evi"
        assert form("ev", possessive="1pl") == "evimiz"
        assert form("ev", possessive="2pl") == "eviniz"
        assert form("ev", possessive="3pl") == "evleri"
        assert form("araba", possessive="1sg") == "arabam"
        assert form("araba", possessive="3sg") == "arabası"
        assert form("araba", possessive="1pl") == "arabamız"
        assert form("araba", possessive="3pl") == "arabaları"

    def test_suffix_order(self):
        d = tn.decline("ev", plural=True, possessive="1pl", case="abl")
        assert d["form"] == "evlerimizden"
        assert d["breakdown"] == ["ev", "ler", "imiz", "den"]
        assert form("ev", plural=True, possessive="1pl", case="dat") == "evlerimize"
        assert form("kitap", possessive="3sg", case="dat") == "kitabına"
        assert form("kitap", possessive="3sg", case="acc") == "kitabını"
        assert form("kitap", possessive="3sg", case="gen") == "kitabının"
        assert form("kitap", possessive="1sg", case="dat") == "kitabıma"

    def test_possessive_no_drop_after_plural(self):
        assert form("şehir", plural=True, possessive="1sg") == "şehirlerim"
        assert form("şehir", possessive="1sg") == "şehrim"
        assert form("hak", plural=True, possessive="1sg") == "haklarım"

    def test_proper_no_plural(self):
        try:
            tn.decline("İstanbul", plural=True)
        except ValueError as exc:
            assert "no plural" in str(exc)
        else:
            raise AssertionError("proper noun plural must raise")


class TestAllForms(unittest.TestCase):
    def test_all_forms_ev(self):
        f = tn.all_forms("ev")
        assert f["singular"] == {"nom": "ev", "acc": "evi", "dat": "eve",
                                 "loc": "evde", "abl": "evden",
                                 "gen": "evin"}
        assert f["plural"]["nom"] == "evler"
        assert f["possessive"]["3sg"] == "evi"

    def test_all_forms_proper_has_no_plural(self):
        f = tn.all_forms("İstanbul")
        assert "plural" not in f
        assert f["possessive"]["1sg"] == "İstanbul'um"

    def test_full_sweep_no_crash_no_empty(self):
        for tr, entry in tn.NOUNS.items():
            for f, _pl, _poss, _case, _br, _buf in tn.all_surface_forms(entry):
                assert f, (tr, _pl, _poss, _case)


class TestLookup(unittest.TestCase):
    def test_counts(self):
        with open(DATA, encoding="utf-8") as f:
            data = json.load(f)
        assert len(data["nouns"]) == 120
        levels = {}
        for n in data["nouns"]:
            levels[n["level"]] = levels.get(n["level"], 0) + 1
        assert levels == {"A1": 57, "A2": 40, "B1": 23}

    def test_unknown_noun(self):
        assert tn.lookup("zıplamak") is None
        assert "kitap" in tn.suggest("kit")

    def test_irregular_flags_present(self):
        drops = {n["tr"] for n in tn.NOUNS.values() if n.get("drop")}
        assert drops == {"şehir", "gönül", "oğul", "isim", "ağız",
                         "burun", "karın", "alın", "sabır", "omuz",
                         "vakit"}
        assert tn.lookup("su").get("special") == "su"
        assert tn.lookup("İstanbul").get("proper") is True


class TestCheckForm(unittest.TestCase):
    def test_valid_forms(self):
        assert tn.check_form("ev", "evi")["valid"] is True
        assert tn.check_form("kitap", "kitabı")["valid"] is True
        assert tn.check_form("şehir", "şehri")["valid"] is True
        assert tn.check_form("ev", "evlerimizden")["valid"] is True
        assert tn.check_form("İstanbul", "İstanbul'da")["valid"] is True
        assert tn.check_form("su", "suyu")["valid"] is True

    def test_tnc02_wrong_harmony(self):
        r = tn.check_form("ev", "evda")
        assert r["valid"] is False and r["rule"] == "TNC-02"
        assert r["correct"] == "evde"
        r = tn.check_form("kitap", "kitabi")
        assert r["rule"] == "TNC-02" and r["correct"] == "kitabı"

    def test_front_exception_back_forms_are_errors(self):
        # The old back-vowel spellings of the front exceptions are errors.
        r = tn.check_form("saat", "saatı")
        assert r["rule"] == "TNC-02" and r["correct"] == "saati"
        r = tn.check_form("saat", "saatım")
        assert r["rule"] == "TNC-10" and r["correct"] == "saatim"
        r = tn.check_form("saat", "saatlar")
        assert r["rule"] == "TNC-10" and r["correct"] == "saatler"

    def test_tnc03_missing_buffer(self):
        r = tn.check_form("araba", "arabaı")
        assert r["rule"] == "TNC-03" and r["correct"] in ("arabayı", "arabası")
        r = tn.check_form("araba", "arabaın")
        assert r["rule"] == "TNC-03" and r["correct"] == "arabanın"
        r = tn.check_form("ev", "evie")
        assert r["rule"] == "TNC-03" and r["correct"] == "evine"

    def test_tnc04_unsoftened(self):
        r = tn.check_form("kitap", "kitapı")
        assert r["rule"] == "TNC-04" and r["correct"] == "kitabı"
        r = tn.check_form("hak", "hakı")
        assert r["rule"] == "TNC-04" and r["correct"] == "hakkı"
        r = tn.check_form("renk", "renki")
        assert r["rule"] == "TNC-04" and r["correct"] == "rengi"

    def test_tnc05_wrong_dt(self):
        r = tn.check_form("kitap", "kitapda")
        assert r["rule"] == "TNC-05" and r["correct"] == "kitapta"
        r = tn.check_form("ev", "evte")
        assert r["rule"] == "TNC-05" and r["correct"] == "evde"

    def test_tnc06_missing_drop(self):
        r = tn.check_form("şehir", "şehiri")
        assert r["rule"] == "TNC-06" and r["correct"] == "şehri"
        r = tn.check_form("gönül", "gönülü")
        assert r["rule"] == "TNC-06" and r["correct"] == "gönlü"
        r = tn.check_form("vakit", "vakiti")
        assert r["rule"] == "TNC-06" and r["correct"] == "vakti"

    def test_tnc07_wrong_order(self):
        r = tn.check_form("ev", "evimizler")
        assert r["rule"] == "TNC-07" and r["correct"] == "evlerimiz"
        r = tn.check_form("ev", "evdenler")
        assert r["rule"] == "TNC-07" and r["correct"] == "evlerden"

    def test_tnc10_plural_possessive_harmony(self):
        r = tn.check_form("ev", "evlar")
        assert r["rule"] == "TNC-10" and r["correct"] == "evler"
        r = tn.check_form("ev", "evım")
        assert r["rule"] == "TNC-10" and r["correct"] == "evim"

    def test_valid_wins_over_wrong_variants(self):
        # 'annen' is the valid 2sg possessive of anne — the TNC-03
        # generator must not claim the bare 'anne' is an error for it.
        assert tn.check_form("anne", "annen")["valid"] is True
        assert tn.check_form("anne", "anne")["valid"] is True
        # 'bankalar' is the valid plural of banka, not an error of bank.
        assert tn.check_form("banka", "bankalar")["valid"] is True

    def test_unknown_noun_and_form(self):
        r = tn.check_form("zzz", "zzzi")
        assert r["valid"] is False and r["rule"] is None
        r = tn.check_form("ev", "evvv")
        assert r["valid"] is False and r["rule"] is None


class TestCheckSentence(unittest.TestCase):
    def test_clean(self):
        for s in ["Ben kitabı okudum", "Ben okula gidiyorum",
                  "Ben evde oturuyorum", "Ben evden geliyorum",
                  "Ben okula geliyorum", "Anne okula gidiyor",
                  "evin kapısı", "annemin kitabı",
                  "Kitaba ihtiyacım var", "Ben kitabı bekliyorum",
                  "Ben kitabı seviyorum", "Ben evden korkuyorum",
                  "Anne geliyor", "Ben sana yardım ediyorum"]:
            assert tn.check_sentence(s) == [], s

    def test_tnc01_wrong_case_for_verb(self):
        f = tn.check_sentence("Ben ev gidiyorum")
        assert len(f) == 1 and f[0]["rule"] == "TNC-01"
        assert f[0]["want"] == "Ben eve gidiyorum"
        f = tn.check_sentence("Ben eve korkuyorum")
        assert f[0]["rule"] == "TNC-01" and f[0]["want"] == "Ben evden korkuyorum"
        f = tn.check_sentence("Ben eve oturuyorum")
        assert f[0]["rule"] == "TNC-01" and f[0]["want"] == "Ben evde oturuyorum"
        f = tn.check_sentence("Ben okul başlıyorum")
        assert f[0]["rule"] == "TNC-01" and f[0]["want"] == "Ben okula başlıyorum"

    def test_tnc01_ihtiyac(self):
        f = tn.check_sentence("Kitap ihtiyacım var")
        assert len(f) == 1 and f[0]["rule"] == "TNC-01"
        assert f[0]["want"] == "kitaba ihtiyacım var"

    def test_tnc08_genitive_without_possessive(self):
        f = tn.check_sentence("annemin kitap")
        assert len(f) == 1 and f[0]["rule"] == "TNC-08"
        assert f[0]["want"] == "annemin kitabı"
        f = tn.check_sentence("evin kapı")
        assert f[0]["rule"] == "TNC-08" and f[0]["want"] == "evin kapısı"

    def test_tnc09_specific_object_bare(self):
        f = tn.check_sentence("Ben kitabım bekliyorum")
        assert len(f) == 1 and f[0]["rule"] == "TNC-09"
        assert f[0]["want"] == "Ben kitabımı bekliyorum"
        f = tn.check_sentence("Ben İstanbul bekliyorum")
        assert f[0]["rule"] == "TNC-09"
        assert f[0]["want"] == "Ben İstanbul'u bekliyorum"

    def test_form_errors_inside_sentences(self):
        f = tn.check_sentence("Ben kitapı okudum")
        assert len(f) == 1 and f[0]["rule"] == "TNC-04"
        f = tn.check_sentence("Ben şehiri seviyorum")
        assert len(f) == 1 and f[0]["rule"] == "TNC-06"
        f = tn.check_sentence("Ben evda oturuyorum")
        assert len(f) == 1 and f[0]["rule"] == "TNC-02"

    def test_unknown_words_never_flagged(self):
        assert tn.check_sentence("Ben zıplıyorum") == []
        assert tn.check_sentence("Merhaba dünya") == []

    def test_usage_error(self):
        assert tn.check_sentence("geliyorum")[0]["error"] == "usage"


class TestQuizAnki(unittest.TestCase):
    def test_quiz_seeded(self):
        a = tn.quiz_questions(5, seed=42)
        b = tn.quiz_questions(5, seed=42)
        assert a == b
        assert len(a) == 5
        for q in a:
            want = tn.decline(tn.lookup(q["noun"]), plural=q["plural"],
                              possessive=q["possessive"],
                              case=q["case"])["form"]
            assert q["want"] == want

    def test_anki_counts(self):
        rows = tn.anki_rows()
        # 116 nouns with plural (6 sing + 6 plural + 6 poss) +
        # 4 proper nouns (6 sing + 6 poss, no plural).
        assert len(rows) == 116 * 18 + 4 * 12
        assert len(tn.anki_rows(level="A1")) == 57 * 18
        front, back = rows[0]
        assert "\t" in front + "\t" + back


class TestCLI(unittest.TestCase):
    def test_decline_ok(self):
        p = run("decline", "ev", "--case", "acc")
        assert p.returncode == 0
        assert "evi" in p.stdout
        assert "ev + i" in p.stdout

    def test_decline_all_forms(self):
        p = run("decline", "kitap")
        assert p.returncode == 0
        assert "kitabı" in p.stdout and "kitaplar" in p.stdout

    def test_decline_json(self):
        p = run("decline", "ev", "--plural", "--possessive", "1pl",
                "--case", "abl", "--json")
        assert p.returncode == 0
        data = json.loads(p.stdout)
        assert data["form"] == "evlerimizden"
        assert data["breakdown"] == ["ev", "ler", "imiz", "den"]

    def test_decline_unknown(self):
        p = run("decline", "zıplamak")
        assert p.returncode == 1
        assert "zıplamak" in p.stderr

    def test_decline_bad_case(self):
        p = run("decline", "ev", "--case", "nope")
        assert p.returncode == 2

    def test_lookup(self):
        p = run("lookup", "şehir")
        assert p.returncode == 0
        assert "şehri" in p.stdout and "şehirler" in p.stdout

    def test_check_form_cli(self):
        p = run("check-form", "kitap", "kitapı")
        assert p.returncode == 1
        assert "TNC-04" in p.stdout and "kitabı" in p.stdout
        p = run("check-form", "kitap", "kitabı")
        assert p.returncode == 0

    def test_check_cli(self):
        p = run("check", "Ben ev gidiyorum")
        assert p.returncode == 1
        assert "Ben eve gidiyorum" in p.stdout
        p = run("check", "Ben kitabı okudum")
        assert p.returncode == 0

    def test_list(self):
        p = run("list", "--level", "B1")
        assert p.returncode == 0
        assert "23 اسم" in p.stdout
        p = run("list", "--irregular")
        assert "şehir" in p.stdout
        assert "ev" not in p.stdout.splitlines()[0]

    def test_rules(self):
        p = run("rules", "şehir")
        assert p.returncode == 0
        assert "حذف واکه" in p.stdout
        assert "şehri" in p.stdout
        p = run("rules", "saat")
        assert "بدون نرم‌شدن" in p.stdout

    def test_quiz_cli(self):
        qs = tn.quiz_questions(3, seed=7)
        answers = ",".join(q["want"] for q in qs)
        p = run("quiz", "--n", "3", "--seed", "7", "--answers", answers)
        assert p.returncode == 0
        assert "نتیجه: 3 از 3" in p.stdout

    def test_anki_cli(self):
        p = run("anki", "--level", "A1")
        assert p.returncode == 0
        assert len(p.stdout.strip().splitlines()) == 57 * 18

    def test_help(self):
        p = run("--help")
        assert p.returncode == 0
        assert "decline" in p.stdout


if __name__ == "__main__":
    unittest.main()
