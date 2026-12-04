#!/usr/bin/env python3
"""turkish-nouns-fa — Turkish noun declension for Persian speakers.

Zero-dependency (Python stdlib only). Declines a hand-checked A1-B1 noun
list (120 nouns, Persian glosses) across the six Turkish cases
(nominative, accusative -(y)I, dative -(y)A, locative -DA, ablative
-DAn, genitive -(n)In), plural -lAr and the six possessive persons, in
the fixed suffix order root + plural + possessive + case; checks a
learner's Turkish sentence for noun-form errors where deterministically
decidable; drills with quizzes; exports Anki cards.

The engine implements vowel harmony (2-way a/e, 4-way ı/i/u/ü, always
following the LAST vowel of the form built so far), buffer letters
(y before vowel-initial case suffixes, s for 3rd-person singular
possessive, n for the genitive and between a 3rd-person possessive and
a following case suffix), consonant softening before vowel-initial
suffixes (p->b, ç->c, t->d, k->ğ — never in monosyllables, never in
proper nouns, never in the curated loanword exceptions), the d->t rule
after voiceless consonants (Fıstıkçı Şahap) in -DA/-DAn, second-syllable
vowel drop (şehir->şehri) and consonant doubling (hak->hakkı) from
curated lists only, and the special noun su (y buffer everywhere).

Persian has no grammatical cases — the object is marked with را and
possession with اضافه — so Persian learners constantly get Turkish
suffixes wrong, and agents answering from memory get them wrong too.
Every form here is computed from the rules, never guessed.

Usage:
  turkish_nouns.py decline <noun> [--case C] [--plural] [--possessive P] [--json]
  turkish_nouns.py check "<sentence>" [--json]
  turkish_nouns.py check-form <noun> <form> [--json]
  turkish_nouns.py lookup <noun> [--json]
  turkish_nouns.py list [--level A1|A2|B1] [--irregular]
  turkish_nouns.py rules <noun>
  turkish_nouns.py quiz [--level A1|A2|B1] [--n N] [--seed N] [--answers a,b,c]
  turkish_nouns.py anki [--level ...] [--out file.tsv]

Exit codes: 0 = ok / no findings · 1 = noun not in list / findings ·
2 = usage error.
"""
import json
import os
import random
import sys

VOWELS = "aeıioöuü"
BACK = set("aıou")
VOICELESS = set("f s ş h p ç t k".split())
SOFTEN = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}

CASES = ["nom", "acc", "dat", "loc", "abl", "gen"]
CASE_LABELS = {
    "nom": "Nominative — حالت فاعلی (بدون پسوند)",
    "acc": "Accusative -(y)I — حالت مفعولی",
    "dat": "Dative -(y)A — حالت «به»",
    "loc": "Locative -DA — حالت «در»",
    "abl": "Ablative -DAn — حالت «از»",
    "gen": "Genitive -(n)In — حالت اضافه (مالکیت)",
}
POSSESSIVES = ["1sg", "2sg", "3sg", "1pl", "2pl", "3pl"]
POSS_LABELS = {
    "1sg": "benim (مال من)",
    "2sg": "senin (مال تو)",
    "3sg": "onun (مال او)",
    "1pl": "bizim (مال ما)",
    "2pl": "sizin (مال شما)",
    "3pl": "onların (مال آن‌ها)",
}

RULES = {
    "TNC-01": "حالت اشتباه برای فعل (wrong case for the verb frame)",
    "TNC-02": "هماهنگی واکه‌ای اشتباه (wrong vowel harmony)",
    "TNC-03": "حرف واسط (y/s/n) جا افتاده (missing buffer letter)",
    "TNC-04": "صامت قبل از پسوند واکه‌ای نرم یا دوبرابر نشده (unsoftened/undoubled consonant)",
    "TNC-05": "d/t اشتباه در -de/-den (wrong d/t in locative/ablative)",
    "TNC-06": "حذف واکهٔ هجای دوم جا افتاده (missing vowel drop)",
    "TNC-07": "ترتیب پسوندها اشتباه (wrong suffix order)",
    "TNC-08": "اسم مضاف‌الیه بدون پسوند مالکیت روی اسم دوم (genitive without possessive)",
    "TNC-09": "مفعول معین بدون حالت مفعولی (specific object without accusative)",
    "TNC-10": "هماهنگی پسوند جمع/مالکیت اشتباه (plural/possessive harmony mismatch)",
}

# Verb frames the sentence checker can decide. Each entry: the verb's
# stem prefixes as they appear in conjugated forms, the case(s) its
# complement must carry, and the infinitive for messages.
VERB_FRAMES = [
    (("gid", "git"), ("dat",), "gitmek"),
    (("gel",), ("abl", "dat"), "gelmek"),
    (("bak",), ("dat",), "bakmak"),
    (("bekle", "bekli"), ("acc",), "beklemek"),
    (("sev",), ("acc",), "sevmek"),
    (("ara",), ("acc",), "aramak"),
    (("kork",), ("abl",), "korkmak"),
    (("başla", "başlı"), ("dat",), "başlamak"),
    (("çık",), ("abl",), "çıkmak"),
    (("gir",), ("dat",), "girmek"),
    (("otur",), ("loc",), "oturmak"),
    (("kal",), ("loc",), "kalmak"),
    (("inan",), ("dat",), "inanmak"),
    (("hoşlan",), ("abl",), "hoşlanmak"),
    (("bahse",), ("abl",), "bahsetmek"),
    (("vazgeç",), ("abl",), "vazgeçmek"),
]
# Compound verbs whose frame lives on the second word (yardım/nefret +
# etmek) and the ihtiyaç construction (ihtiyacım var -> dative).
COMPOUND_FRAMES = {
    "yardım": ("dat", "yardım etmek"),
    "nefret": ("abl", "nefret etmek"),
}
PRONOUNS = {"ben", "sen", "o", "biz", "siz", "onlar"}


def _data_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "..", "data", "nouns.json")


def load_nouns():
    with open(_data_path(), encoding="utf-8") as f:
        data = json.load(f)
    return {n["tr"]: n for n in data["nouns"]}, data.get("meta", {})


NOUNS, META = load_nouns()


# ---------------------------------------------------------------- harmony helpers

def _last_vowel(s):
    for ch in reversed(s):
        if ch in VOWELS:
            return ch
    return "e"


def _two(v):
    """2-way harmony: back vowel -> a, front vowel -> e."""
    return "a" if v in BACK else "e"


def _four(v):
    """4-way harmony: a/ı -> ı, e/i -> i, o/u -> u, ö/ü -> ü."""
    return {"a": "ı", "ı": "ı", "e": "i", "i": "i",
            "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[v]


def _wrong_vowel(v):
    """The wrong-harmony counterpart, for generating learner errors."""
    return {"a": "e", "e": "a", "ı": "i", "i": "ı",
            "u": "ü", "ü": "u", "o": "ö", "ö": "o"}[v]


def _vowel_count(s):
    return sum(1 for ch in s if ch in VOWELS)


# ---------------------------------------------------------------- stem helpers

def _stem_v(entry):
    """Stem before vowel-initial suffixes: softened, dropped or doubled
    (from the curated stem_v field), or computed by the softening rule.
    Monosyllables never soften (at->atı, ot->otu, et->eti, süt->sütü,
    saç->saçı) except the curated soften:true words (ad->adı, tat->tadı,
    renk->rengi); proper nouns never soften; loanwords flagged
    soften:false never soften (saat->saati, hayat->hayatı)."""
    if entry.get("stem_v"):
        return entry["stem_v"]
    s = entry["tr"]
    if entry.get("proper") or entry.get("soften") is False:
        return s
    if s[-1] not in SOFTEN:
        return s
    if _vowel_count(s) == 1 and entry.get("soften") is not True:
        return s
    return s[:-1] + SOFTEN[s[-1]]


def lookup(tr):
    return NOUNS.get(tr)


def suggest(tr):
    cands = [k for k in NOUNS if k.startswith(tr[:3]) or tr[:3] in k]
    return sorted(cands)[:5]


# ---------------------------------------------------------------- decline

def decline(entry, plural=False, possessive=None, case="nom"):
    """Decline one noun. Returns a dict with the surface form, the
    morpheme breakdown, and the analysis. Suffix order is fixed:
    root + plural + possessive + case (ev-ler-imiz-den).

    entry may be a noun dict or its Turkish string.
    """
    if isinstance(entry, str):
        entry = lookup(entry)
    if entry is None:
        raise ValueError("noun not in list")
    if possessive is not None and possessive not in POSSESSIVES:
        raise ValueError("unknown possessive: %s" % possessive)
    if case not in CASES:
        raise ValueError("unknown case: %s" % case)
    if plural and not entry.get("plural_ok", True):
        raise ValueError("proper noun %s takes no plural" % entry["tr"])

    stem = entry["tr"]
    proper = bool(entry.get("proper"))
    is_su = entry.get("special") == "su"
    morphs = []
    buffer_positions = set()
    # The first suffix decides whether the stem changes: only a
    # vowel-initial first suffix (possessive -(I)m/-(s)I or a vowel case
    # suffix) uses the vowel-stem; plural -lAr and 3pl -lArI are
    # consonant-initial, so şehirler / kitapları keep the plain stem.
    first_is_vowel = (not plural) and (
        possessive in ("1sg", "2sg", "3sg", "1pl", "2pl")
        or (possessive is None and case in ("acc", "dat", "gen")))
    cur = _stem_v(entry) if first_is_vowel else stem
    shown_stem = cur
    first = True

    def _lv(text):
        # Front-harmony exceptions (saat, sefkat): the bare stem
        # harmonizes as if its last vowel were "e", so every suffix is
        # front: saati, saatte, saatler -- never *saati/*saatta/*saatlar.
        # Once a suffix has attached, its own vowel drives harmony.
        if entry.get("front") and text == stem:
            return "e"
        return _last_vowel(text)

    def attach(text, is_buffer=False):
        nonlocal cur, first
        if is_buffer:
            buffer_positions.add(len(morphs))
        morphs.append(("'" if proper and first else "") + text)
        cur += text
        first = False

    # plural -lAr (2-way harmony from the stem's last vowel)
    if plural:
        attach("l" + _two(_lv(cur)) + "r")

    # possessive
    if possessive:
        if possessive == "3pl":
            # -lArI: consonant-initial, attaches to the current form.
            a = _two(_lv(cur))
            attach("l" + a + "r" + _four(_lv(cur + "l" + a + "r")))
        else:
            base = cur  # stem_v already applied above when first
            # After a vowel drop the suffix vowel still harmonizes with
            # the ORIGINAL stem's last vowel (vakit -> vakti, vaktim —
            # not *vaktı), because the dropped vowel's harmony class
            # survives. For all other drop nouns both give the same.
            lv = (_lv(stem) if (first and entry.get("drop"))
                  else _lv(base))
            i = _four(lv)
            table = {
                "1sg": (i + "m", "m"),
                "2sg": (i + "n", "n"),
                "3sg": (i, "s" + i),
                "1pl": (i + "m" + i + "z", "m" + i + "z"),
                "2pl": (i + "n" + i + "z", "n" + i + "z"),
            }
            cons_form, vowel_form = table[possessive]
            if base[-1] in VOWELS:
                if is_su:
                    # su takes the y buffer everywhere: suyum, suyun,
                    # suyu, suyumuz, suyunuz.
                    attach("y", is_buffer=True)
                    attach(cons_form)
                elif possessive == "3sg":
                    # s buffer: araba -> arabası.
                    attach("s", is_buffer=True)
                    attach(i)
                else:
                    attach(vowel_form)
            else:
                attach(cons_form)

    # case
    if case == "loc":
        d = "t" if cur[-1] in VOICELESS else "d"
        attach(d + _two(_lv(cur)))
    elif case == "abl":
        d = "t" if cur[-1] in VOICELESS else "d"
        attach(d + _two(_lv(cur)) + "n")
    elif case in ("acc", "dat", "gen"):
        # Same dropped-vowel harmony rule as the possessive branch.
        lv = (_lv(stem) if (first and entry.get("drop"))
              else _lv(cur))
        if case == "acc":
            vowel = _four(lv)
            tail = ""
        elif case == "dat":
            vowel = _two(lv)
            tail = ""
        else:  # genitive -(n)In
            vowel = _four(lv)
            tail = "n"
        if cur[-1] in VOWELS:
            if possessive in ("3sg", "3pl"):
                # n buffer between a 3rd-person possessive and the case
                # suffix: evi -> evine, evini, evinin.
                buf = "n"
            elif is_su and first:
                # bare su: suyu, suya, suyun (y, not s/n).
                buf = "y"
            elif case == "gen":
                buf = "n"
            else:
                buf = "y"
            attach(buf, is_buffer=True)
            attach(vowel + tail)
        else:
            attach(vowel + tail)

    return {
        "noun": stem,
        "fa": entry["fa"],
        "level": entry["level"],
        "plural": plural,
        "possessive": possessive,
        "case": case,
        "form": shown_stem + "".join(morphs),
        "breakdown": [shown_stem] + morphs,
        "buffers": sorted(buffer_positions),
    }


def all_forms(entry):
    """All six cases singular and plural, plus the possessive table."""
    if isinstance(entry, str):
        entry = lookup(entry)
    if entry is None:
        raise ValueError("noun not in list")
    out = {
        "singular": {c: decline(entry, case=c)["form"] for c in CASES},
        "possessive": {p: decline(entry, possessive=p)["form"]
                       for p in POSSESSIVES},
    }
    if entry.get("plural_ok", True):
        out["plural"] = {c: decline(entry, plural=True, case=c)["form"]
                         for c in CASES}
    return out


def all_surface_forms(entry):
    """Every (plural, possessive, case) combination, for the form index:
    2 plurals x 7 possessives (none + 6) x 6 cases = 84 forms."""
    out = []
    for plural in (False, True):
        if plural and not entry.get("plural_ok", True):
            continue
        for poss in [None] + POSSESSIVES:
            for case in CASES:
                d = decline(entry, plural=plural, possessive=poss, case=case)
                out.append((d["form"], plural, poss, case, d["breakdown"],
                            d["buffers"]))
    return out


# ---------------------------------------------------------------- check_form

def _wrong_variants(entry, form, plural, poss, case, breakdown, buffers):
    """Plausible learner errors for one valid form, as
    (wrong_form, rule, correct_form). Generated in rule-priority order
    (TNC-04/05/06 first, then TNC-03, TNC-07, TNC-10, TNC-02)."""
    stem = entry["tr"]
    shown = breakdown[0]
    suffixes = breakdown[1:]
    out = []

    def join(stem_text, morphs):
        return stem_text + "".join(morphs)

    # TNC-04 / TNC-06: the stem did not change before a vowel-initial
    # suffix — unsoftened/undoubled (kitapı, hakkı, rengi->renki) or
    # undropped (şehiri). Same construction, different rule code.
    if shown != stem and (plural is False or True) and suffixes:
        # Only when the first suffix was vowel-initial (shown stem
        # differs because stem_v applied).
        if entry.get("drop"):
            out.append((join(stem, suffixes), "TNC-06", form))
        else:
            out.append((join(stem, suffixes), "TNC-04", form))
    # TNC-05: wrong d/t in the locative/ablative suffix.
    if case in ("loc", "abl") and suffixes:
        last = suffixes[-1]
        if last and last[0] in ("d", "t"):
            flipped = ("t" if last[0] == "d" else "d") + last[1:]
            out.append((join(shown, suffixes[:-1] + [flipped]),
                        "TNC-05", form))
    # TNC-03: a buffer letter dropped (arabayı->arabaı, arabası->arabaı,
    # evine->evie, arabanın->arabaın). Only morphemes marked as buffers
    # count — the 2sg possessive "n" (annen) is a suffix, not a buffer.
    for k in buffers:
        m = suffixes[k]
        out.append((join(shown, suffixes[:k] + suffixes[k + 1:]),
                    "TNC-03", form))
    # TNC-07: suffixes in the wrong order (possessive+plural, case+
    # plural, case+possessive).
    if not plural and poss is None and case == "nom":
        pass  # bare noun: no order to get wrong
    else:
        if poss is not None and not plural and case == "nom":
            # evimiz + ler
            a = _two(_last_vowel(form))
            if entry.get("plural_ok", True):
                out.append((form + "l" + a + "r", "TNC-07",
                            decline(entry, plural=True, possessive=poss,
                                    case="nom")["form"]))
        if case != "nom" and poss is None and not plural:
            if entry.get("plural_ok", True):
                a = _two(_last_vowel(form))
                out.append((form + "l" + a + "r", "TNC-07",
                            decline(entry, plural=True, case=case)["form"]))
            # case + possessive: evden + im
            i = _four(_last_vowel(form))
            out.append((form + i + "m", "TNC-07",
                        decline(entry, possessive="1sg",
                                case=case)["form"]))
    # TNC-10: wrong harmony in the plural/possessive suffix (the final
    # suffix is plural or possessive, i.e. case is nominative).
    if case == "nom" and suffixes:
        lv_pos = None
        for k in range(len(form) - 1, -1, -1):
            if form[k] in VOWELS:
                lv_pos = k
                break
        if lv_pos is not None:
            wrong = (form[:lv_pos] + _wrong_vowel(form[lv_pos])
                     + form[lv_pos + 1:])
            out.append((wrong, "TNC-10", form))
    # TNC-02: wrong harmony in the case suffix (final suffix is a case).
    if case != "nom":
        lv_pos = None
        for k in range(len(form) - 1, -1, -1):
            if form[k] in VOWELS:
                lv_pos = k
                break
        if lv_pos is not None:
            wrong = (form[:lv_pos] + _wrong_vowel(form[lv_pos])
                     + form[lv_pos + 1:])
            out.append((wrong, "TNC-02", form))
    return out


def _build_form_index():
    """Map every valid surface form -> list of
    (noun, plural, possessive, case)."""
    idx = {}
    for tr, entry in NOUNS.items():
        for form, plural, poss, case, _br, _buf in all_surface_forms(entry):
            idx.setdefault(form, []).append((tr, plural, poss, case))
    return idx


def _build_wrong_index():
    """Map plausible learner errors -> (noun, rule, correct form). Valid
    forms always win over wrong variants (checked first by callers)."""
    idx = {}
    for tr, entry in NOUNS.items():
        for form, plural, poss, case, br, buf in all_surface_forms(entry):
            for wrong, rule, correct in _wrong_variants(
                    entry, form, plural, poss, case, br, buf):
                if wrong == form:
                    continue
                if wrong not in idx:
                    idx[wrong] = (tr, rule, correct)
    return idx


FORM_INDEX = None
WRONG_INDEX = None


def form_index():
    global FORM_INDEX
    if FORM_INDEX is None:
        FORM_INDEX = _build_form_index()
    return FORM_INDEX


def wrong_index():
    global WRONG_INDEX
    if WRONG_INDEX is None:
        WRONG_INDEX = _build_wrong_index()
    return WRONG_INDEX


def check_form(noun, form):
    """Validate one surface form of one known noun. Returns a dict with
    valid, rule (None when valid), the correct form and a Persian
    explanation."""
    entry = lookup(noun) if isinstance(noun, str) else noun
    if entry is None:
        return {"valid": False, "noun": noun, "form": form, "rule": None,
                "correct": None,
                "message": "«%s» در فهرست ۱۲۰ اسم نیست." % noun}
    analyses = []
    for f, plural, poss, case, _br, _buf in all_surface_forms(entry):
        if f == form:
            analyses.append({"plural": plural, "possessive": poss,
                             "case": case})
    if analyses:
        return {"valid": True, "noun": entry["tr"], "form": form,
                "rule": None, "correct": form, "analyses": analyses,
                "message": "«%s» صورت درستی از «%s» است." % (form, entry["tr"])}
    for wrong, rule, correct in _wrong_variants_for(entry, form):
        return {"valid": False, "noun": entry["tr"], "form": form,
                "rule": rule, "correct": correct,
                "message": _rule_message(entry, rule, form, correct)}
    return {"valid": False, "noun": entry["tr"], "form": form,
            "rule": None, "correct": None,
            "message": "«%s» صورت شناخته‌شده‌ای از «%s» نیست؛ صورت‌های درست را با lookup ببینید."
                       % (form, entry["tr"])}


def _wrong_variants_for(entry, form):
    """All (wrong, rule, correct) triples of one noun matching `form`."""
    out = []
    for f, plural, poss, case, br, buf in all_surface_forms(entry):
        for wrong, rule, correct in _wrong_variants(entry, f, plural,
                                                    poss, case, br, buf):
            if wrong == form:
                out.append((wrong, rule, correct))
    return out


def _rule_message(entry, rule, form, correct):
    stem = entry["tr"]
    if rule == "TNC-02":
        return ("هماهنگی واکه‌ای اشتباه (TNC-02): «%s» درست نیست؛ صورت درست «%s» است."
                % (form, correct))
    if rule == "TNC-03":
        return ("حرف واسط جا افتاده (TNC-03): بعد از واکه باید y/s/n بیاید؛ صورت درست «%s» است، نه «%s»."
                % (correct, form))
    if rule == "TNC-04":
        return ("صامت نرم یا دوبرابر نشده (TNC-04): «%s» قبل از پسوند واکه‌ای به «%s» تبدیل می‌شود؛ صورت درست «%s» است."
                % (stem, _stem_v(entry), correct))
    if rule == "TNC-05":
        return ("d/t اشتباه (TNC-05): بعد از صامت بی‌صدا «-t»، بعد از بقیه «-d» می‌آید؛ صورت درست «%s» است، نه «%s»."
                % (correct, form))
    if rule == "TNC-06":
        return ("حذف واکه جا افتاده (TNC-06): واکهٔ هجای دوم «%s» قبل از پسوند واکه‌ای می‌افتد؛ صورت درست «%s» است، نه «%s»."
                % (stem, correct, form))
    if rule == "TNC-07":
        return ("ترتیب پسوندها اشتباه (TNC-07): ترتیب ثابت «ریشه + جمع + مالکیت + حالت» است؛ صورت درست «%s» است، نه «%s»."
                % (correct, form))
    if rule == "TNC-10":
        return ("هماهنگی پسوند جمع/مالکیت اشتباه (TNC-10): واکهٔ پسوند باید با آخرین واکهٔ اسم هماهنگ باشد؛ صورت درست «%s» است، نه «%s»."
                % (correct, form))
    return ("«%s» درست نیست؛ صورت درست «%s» است." % (form, correct))


# ---------------------------------------------------------------- check_sentence

def _find_verb_frame(toks):
    """Find the verb frame of a simple sentence. Returns
    (expected_cases, verb_label, verb_token_indexes) or None."""
    # ihtiyaç construction: "Kitaba ihtiyacım var" -> dative.
    for k, t in enumerate(toks):
        if t.startswith("ihtiyac"):
            return (("dat",), "ihtiyaç duymak", {k, k + 1} if k + 1 < len(toks) else {k})
    # compound verbs: yardım/nefret + etmek-form.
    for k, t in enumerate(toks):
        if t in COMPOUND_FRAMES and k + 1 < len(toks):
            cases, label = COMPOUND_FRAMES[t]
            return ((cases,), label, {k, k + 1})
    # simple verb: the last token carries the verb stem.
    last = toks[-1]
    for prefixes, cases, label in VERB_FRAMES:
        if any(last.startswith(p) for p in prefixes):
            return (cases, label, {len(toks) - 1})
    return None


def _token_variants(tok):
    """Lookup variants of a sentence token: as written, lowercased, and
    first-letter lowercased (sentence-initial capitals: 'Kitap' ->
    'kitap'; proper nouns already match as written)."""
    yield tok
    low = tok.lower()
    if low != tok:
        yield low
    first_low = tok[:1].lower() + tok[1:]
    if first_low != tok and first_low != low:
        yield first_low


def _index_lookup(idx, tok):
    for variant in _token_variants(tok):
        if variant in idx:
            return idx[variant]
    return None


def check_sentence(sentence):
    """Check a simple Turkish sentence for noun-form errors.

    Conservative: only flags what it can decide — a wrong form of a
    known noun (TNC-02..TNC-07, TNC-10), a wrong case for a known verb
    frame (TNC-01), a genitive without possessive on the possessed noun
    (TNC-08), and a specific (possessive-marked or proper) object left
    bare before an accusative verb (TNC-09). Unknown words are never
    flagged. Returns a list of finding dicts (empty = no findings).
    """
    toks = [t.strip(".!?،,") for t in sentence.strip().split()]
    if len(toks) < 2:
        return [{"error": "usage", "rule": None,
                 "message": "جمله باید دست‌کم دو کلمه داشته باشد، مثل: Ben kitabı okudum"}]
    frame = _find_verb_frame(toks)
    verb_idx = frame[2] if frame else set()
    fidx = form_index()
    widx = wrong_index()
    findings = []

    # 1. form errors on known nouns (skip pronouns and verb tokens).
    noun_tokens = {}  # token index -> (noun, analyses)
    for k, tok in enumerate(toks):
        if k in verb_idx or tok.lower() in PRONOUNS or tok == "var":
            continue
        hit = _index_lookup(fidx, tok)
        if hit is not None:
            noun_tokens[k] = hit
            continue
        wrong = _index_lookup(widx, tok)
        if wrong is not None:
            noun, rule, correct = wrong
            findings.append({
                "error": "form", "rule": rule, "got": sentence,
                "want": sentence.replace(tok, correct),
                "message": _rule_message(lookup(noun), rule, tok, correct)})

    # 2. genitive without possessive: "annemin kitap" -> "annemin kitabı".
    for k in range(len(toks) - 1):
        if k not in noun_tokens or k + 1 not in noun_tokens:
            continue
        gen_analyses = [a for a in noun_tokens[k] if a[3] == "gen"]
        next_analyses = noun_tokens[k + 1]
        bare = [a for a in next_analyses
                if a[3] == "nom" and a[2] is None and not a[1]]
        if gen_analyses and bare:
            noun2 = next_analyses[0][0]
            correct = decline(lookup(noun2), possessive="3sg",
                              case="nom")["form"]
            findings.append({
                "error": "form", "rule": "TNC-08", "got": sentence,
                "want": sentence.replace(toks[k + 1], correct),
                "message": ("مالکیت دوگانه (TNC-08): بعد از اسم مضاف‌الیه («%s») اسم دوم "
                            "باید پسوند مالکیت سوم‌شخص بگیرد؛ درستش «%s» است، نه «%s»."
                            % (toks[k], correct, toks[k + 1]))})
            break

    # 3. verb-frame case check.
    if frame:
        cases, label, _ = frame
        # Subject position: only when the sentence does NOT start with a
        # pronoun can the first noun be the subject — after a pronoun
        # (Ben, Sen, ...) the pronoun is the subject and the next noun
        # is the object/complement, so it must be checked.
        start = 0 if toks[0].lower() not in PRONOUNS else None
        # With ihtiyaç there is no finite verb for a sentence-initial
        # noun to be the subject of ("Kitap ihtiyacım var" = I need a
        # book) — a bare noun there is the thing needed, so check it.
        subject_skipped = start is None or label == "ihtiyaç duymak"
        for k in sorted(noun_tokens):
            if k in verb_idx:
                continue
            analyses = noun_tokens[k]
            if not subject_skipped and k == start:
                # A bare nominative in subject position is the subject.
                if any(a[3] == "nom" for a in analyses):
                    subject_skipped = True
                    continue
            subject_skipped = True
            have_cases = {a[3] for a in analyses}
            if have_cases & set(cases):
                continue
            # TNC-09: a specific object (possessive-marked or proper)
            # left bare before an accusative verb.
            specific = [a for a in analyses
                        if a[3] == "nom" and (a[2] is not None
                                              or lookup(a[0]).get("proper"))]
            if cases == ("acc",) and specific:
                a = specific[0]
                correct = decline(lookup(a[0]), plural=a[1],
                                  possessive=a[2], case="acc")["form"]
                findings.append({
                    "error": "form", "rule": "TNC-09", "got": sentence,
                    "want": sentence.replace(toks[k], correct),
                    "message": ("مفعول معین بدون حالت مفعولی (TNC-09): «%s» معین است "
                                "(مالکیت یا اسم خاص دارد) پس قبل از «%s» باید حالت مفعولی "
                                "بگیرد؛ درستش «%s» است." % (toks[k], label, correct))})
                continue
            # TNC-01: wrong (or missing) case for the verb frame.
            a = analyses[0]
            want_case = cases[0]
            correct = decline(lookup(a[0]), plural=a[1], possessive=a[2],
                              case=want_case)["form"]
            if len(cases) > 1:
                alt = decline(lookup(a[0]), plural=a[1], possessive=a[2],
                              case=cases[1])["form"]
                msg = ("حالت اشتباه برای فعل (TNC-01): «%s» با «%s» حالت «%s» یا «%s» "
                       "می‌خواهد؛ درستش «%s» یا «%s» است."
                       % (toks[k], label, CASE_LABELS[cases[0]].split(" — ")[0],
                          CASE_LABELS[cases[1]].split(" — ")[0], correct, alt))
            else:
                msg = ("حالت اشتباه برای فعل (TNC-01): «%s» با «%s» حالت «%s» "
                       "می‌خواهد؛ درستش «%s» است."
                       % (toks[k], label,
                          CASE_LABELS[want_case].split(" — ")[0], correct))
            findings.append({"error": "form", "rule": "TNC-01",
                             "got": sentence,
                             "want": sentence.replace(toks[k], correct),
                             "message": msg})
    return findings


# ---------------------------------------------------------------- quiz / anki

def quiz_questions(n, level=None, seed=None):
    rng = random.Random(seed)
    pool = [v for v in NOUNS.values()
            if level is None or v["level"] == level]
    pool.sort(key=lambda v: v["tr"])
    kinds = ["case", "possessive", "plural_case"]
    out = []
    for _ in range(n):
        entry = rng.choice(pool)
        kind = rng.choice(kinds)
        if kind == "case":
            case = rng.choice([c for c in CASES if c != "nom"])
            want = decline(entry, case=case)["form"]
            q = {"noun": entry["tr"], "fa": entry["fa"], "kind": kind,
                 "case": case, "plural": False, "possessive": None,
                 "want": want}
        elif kind == "possessive":
            poss = rng.choice(POSSESSIVES)
            want = decline(entry, possessive=poss)["form"]
            q = {"noun": entry["tr"], "fa": entry["fa"], "kind": kind,
                 "case": "nom", "plural": False, "possessive": poss,
                 "want": want}
        else:
            if not entry.get("plural_ok", True):
                case = rng.choice([c for c in CASES if c != "nom"])
                want = decline(entry, case=case)["form"]
                q = {"noun": entry["tr"], "fa": entry["fa"],
                     "kind": "case", "case": case, "plural": False,
                     "possessive": None, "want": want}
            else:
                case = rng.choice([c for c in CASES if c != "nom"])
                want = decline(entry, plural=True, case=case)["form"]
                q = {"noun": entry["tr"], "fa": entry["fa"], "kind": kind,
                     "case": case, "plural": True, "possessive": None,
                     "want": want}
        out.append(q)
    return out


def anki_rows(level=None):
    """One card per noun per singular case (6), plural case (6, except
    proper nouns) and possessive person (6)."""
    rows = []
    for tr in sorted(NOUNS):
        entry = NOUNS[tr]
        if level is not None and entry["level"] != level:
            continue
        for case in CASES:
            d = decline(entry, case=case)
            front = "%s (%s) — %s" % (tr, entry["fa"], CASE_LABELS[case])
            rows.append((front, "%s — %s" % (d["form"], entry["fa"])))
        if entry.get("plural_ok", True):
            for case in CASES:
                d = decline(entry, plural=True, case=case)
                front = "%s (%s) — جمع، %s" % (tr, entry["fa"],
                                               CASE_LABELS[case])
                rows.append((front, "%s — %s" % (d["form"], entry["fa"])))
        for poss in POSSESSIVES:
            d = decline(entry, possessive=poss)
            front = "%s (%s) — مالکیت %s" % (tr, entry["fa"],
                                             POSS_LABELS[poss])
            rows.append((front, "%s — %s" % (d["form"], entry["fa"])))
    return rows


# ---------------------------------------------------------------- rules

def rules_text(entry):
    if isinstance(entry, str):
        entry = lookup(entry)
    lines = []
    lines.append("%s — %s" % (entry["tr"], entry["fa"]))
    lines.append("سطح %s" % entry["level"])
    lv = _last_vowel(entry["tr"])
    if entry.get("front"):
        lines.append("استثنای هماهنگی: آخرین واکه «%s» است ولی این وام‌واژهٔ عربی پسوندهای پیشین می‌گیرد: پسوند دوواکه‌ای «-e» و چهارواکه‌ای «-i»؛ مثلاً %s، %s، %s."
                     % (lv, decline(entry, case="acc")["form"],
                        decline(entry, case="loc")["form"],
                        decline(entry, plural=True)["form"]))
    else:
        lines.append("آخرین واکه «%s» است، پس هماهنگی %s است: پسوند دوواکه‌ای «-%s» و چهارواکه‌ای «-%s» می‌گیرد."
                     % (lv, "پسین (a/ı)" if lv in BACK else "پیشین (e/i)",
                        _two(lv), _four(lv)))
    if entry.get("proper"):
        lines.append("اسم خاص است: پسوندها با آپاستروف جدا می‌شوند (İstanbul'da) و صامت نرم نمی‌شود؛ جمع نمی‌گیرد.")
    if entry.get("special") == "su":
        lines.append("نامنظم: «su» به‌جای s و n حرف واسط y می‌گیرد: suyu، suya، suda، sudan، suyun.")
    if entry.get("drop"):
        lines.append("حذف واکه: واکهٔ هجای دوم («%s») قبل از پسوند واکه‌ای می‌افتد: %s، %s — ولی قبل از پسوند صامت‌دار می‌ماند: %s، %s."
                     % (entry["tr"], decline(entry, case="acc")["form"],
                        decline(entry, possessive="1sg")["form"],
                        decline(entry, case="loc")["form"],
                        decline(entry, plural=True, case="nom")["form"]))
    elif entry.get("stem_v") and _stem_v(entry) != entry["tr"]:
        if entry["tr"][-1] in SOFTEN and _stem_v(entry)[-1] != entry["tr"][-1]:
            lines.append("نرم‌شدن صامت: «%s» قبل از پسوند واکه‌ای به «%s» تبدیل می‌شود: %s، %s — ولی قبل از پسوند صامت‌دار همان «%s» می‌ماند: %s."
                         % (entry["tr"][-1], _stem_v(entry)[-1],
                            decline(entry, case="acc")["form"],
                            decline(entry, possessive="3sg")["form"],
                            entry["tr"][-1],
                            decline(entry, case="loc")["form"]))
        else:
            lines.append("دوبرابر شدن صامت: «%s» قبل از پسوند واکه‌ای دوبرابر می‌شود: %s، %s — ولی قبل از پسوند صامت‌دار تک می‌ماند: %s."
                         % (entry["tr"], decline(entry, case="acc")["form"],
                            decline(entry, possessive="1sg")["form"],
                            decline(entry, case="loc")["form"]))
    elif entry.get("soften") is False:
        lines.append("وام‌واژه بدون نرم‌شدن: «%s» قبل از پسوند واکه‌ای همان می‌ماند: %s (نه %s)."
                     % (entry["tr"], decline(entry, case="acc")["form"],
                        entry["tr"][:-1] + SOFTEN.get(entry["tr"][-1], entry["tr"][-1]) + _four(_last_vowel(entry["tr"]))))
    if entry["tr"][-1] in VOICELESS:
        lines.append("حالت «در/از»: چون «%s» به صامت بی‌صدا («%s») ختم می‌شود، «-t» می‌آید: %s، %s."
                     % (entry["tr"], entry["tr"][-1],
                        decline(entry, case="loc")["form"],
                        decline(entry, case="abl")["form"]))
    lines.append("شش حالت مفرد: %s."
                 % "، ".join("%s (%s)" % (decline(entry, case=c)["form"], c)
                             for c in CASES))
    if entry.get("plural_ok", True):
        lines.append("جمع: %s؛ «از خانه‌های ما»: %s."
                     % (decline(entry, plural=True)["form"],
                        decline(entry, plural=True, possessive="1pl",
                                case="abl")["form"]))
    lines.append("مالکیت: %s."
                 % "، ".join("%s (%s)" % (decline(entry, possessive=p)["form"], p)
                             for p in POSSESSIVES))
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def _print_declension(entry, plural=False, possessive=None, case=None,
                      as_json=False):
    if as_json:
        if case or plural or possessive:
            d = decline(entry, plural=plural, possessive=possessive,
                        case=case or "nom")
            print(json.dumps(d, ensure_ascii=False, indent=2))
        else:
            print(json.dumps({"noun": entry["tr"], "fa": entry["fa"],
                              "level": entry["level"],
                              "forms": all_forms(entry)},
                             ensure_ascii=False, indent=2))
        return
    print("%s — %s  (سطح %s)" % (entry["tr"], entry["fa"], entry["level"]))
    if case or plural or possessive:
        d = decline(entry, plural=plural, possessive=possessive,
                    case=case or "nom")
        print("  %s" % d["form"])
        print("  تجزیه: %s" % " + ".join(d["breakdown"]))
        return
    forms = all_forms(entry)
    print("  مفرد: %s" % " | ".join("%s %s" % (c, forms["singular"][c])
                                    for c in CASES))
    if "plural" in forms:
        print("  جمع:  %s" % " | ".join("%s %s" % (c, forms["plural"][c])
                                        for c in CASES))
    print("  مالکیت: %s" % " | ".join("%s %s" % (p, forms["possessive"][p])
                                      for p in POSSESSIVES))


def _quiz_label(q):
    if q["kind"] == "possessive":
        return "مالکیت %s" % POSS_LABELS[q["possessive"]]
    if q["kind"] == "plural_case":
        return "جمع، %s" % CASE_LABELS[q["case"]]
    return CASE_LABELS[q["case"]]


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    cmd = argv[0]
    args = argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]

    if cmd == "decline":
        if not args:
            print("usage: decline <noun> [--case C] [--plural] "
                  "[--possessive P] [--json]", file=sys.stderr)
            return 2
        case, plural, poss, rest = None, False, None, []
        i = 0
        while i < len(args):
            if args[i] == "--case" and i + 1 < len(args):
                case = args[i + 1]
                i += 2
            elif args[i] == "--plural":
                plural = True
                i += 1
            elif args[i] == "--possessive" and i + 1 < len(args):
                poss = args[i + 1]
                i += 2
            else:
                rest.append(args[i])
                i += 1
        if not rest:
            print("usage: decline <noun> [--case C] [--plural] "
                  "[--possessive P] [--json]", file=sys.stderr)
            return 2
        entry = lookup(rest[0])
        if entry is None:
            print("«%s» در فهرست ۱۲۰ اسم نیست." % rest[0], file=sys.stderr)
            sug = suggest(rest[0])
            if sug:
                print("شاید منظورتان این‌هاست: %s" % ", ".join(sug),
                      file=sys.stderr)
            return 1
        if case and case not in CASES:
            print("case باید یکی از این‌ها باشد: %s" % ", ".join(CASES),
                  file=sys.stderr)
            return 2
        if poss and poss not in POSSESSIVES:
            print("possessive باید یکی از این‌ها باشد: %s"
                  % ", ".join(POSSESSIVES), file=sys.stderr)
            return 2
        try:
            _print_declension(entry, plural, poss, case, as_json)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        return 0

    if cmd == "lookup":
        if not args:
            print("usage: lookup <noun> [--json]", file=sys.stderr)
            return 2
        entry = lookup(args[0])
        if entry is None:
            print("«%s» در فهرست ۱۲۰ اسم نیست." % args[0], file=sys.stderr)
            return 1
        _print_declension(entry, as_json=as_json)
        return 0

    if cmd == "check-form":
        if len(args) < 2:
            print("usage: check-form <noun> <form> [--json]",
                  file=sys.stderr)
            return 2
        res = check_form(args[0], args[1])
        if as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(("✓ " if res["valid"] else "✗ ") + res["message"])
            if not res["valid"] and res.get("correct"):
                print("  درستش: %s" % res["correct"])
            if res.get("rule"):
                print("  قانون: %s — %s" % (res["rule"], RULES[res["rule"]]))
        return 0 if res["valid"] else 1

    if cmd == "check":
        if not args:
            print('usage: check "<sentence>" [--json]', file=sys.stderr)
            return 2
        findings = check_sentence(" ".join(args))
        if as_json:
            print(json.dumps({"sentence": " ".join(args),
                              "findings": findings},
                             ensure_ascii=False, indent=2))
        else:
            if not findings:
                print("✓ مشکلی پیدا نشد (یا جمله قابل تصمیم‌گیری قطعی نبود).")
            for f in findings:
                print("✗ %s" % f.get("message", ""))
                if "want" in f:
                    print("  درستش: %s" % f["want"])
        return 1 if findings else 0

    if cmd == "list":
        level, irregular = None, False
        i = 0
        while i < len(args):
            if args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--irregular":
                irregular = True
                i += 1
            else:
                i += 1

        def is_irregular(v):
            return bool(v.get("drop") or v.get("stem_v")
                        or v.get("soften") is False
                        or v.get("proper") or v.get("special"))

        rows = [v for v in sorted(NOUNS.values(), key=lambda x: x["tr"])
                if (level is None or v["level"] == level)
                and (not irregular or is_irregular(v))]
        for v in rows:
            tag = ""
            if v.get("drop"):
                tag = "حذف واکه"
            elif v.get("stem_v"):
                tag = "دوبرابر/نرم‌شدن: %s" % _stem_v(v)
            elif v.get("soften") is False:
                tag = "بدون نرم‌شدن"
            elif v.get("proper"):
                tag = "اسم خاص"
            elif v.get("special"):
                tag = "نامنظم (su)"
            print("%-12s %-8s %-30s %s" % (v["tr"], v["level"], v["fa"], tag))
        print("%d اسم" % len(rows))
        return 0

    if cmd == "rules":
        if not args:
            print("usage: rules <noun>", file=sys.stderr)
            return 2
        entry = lookup(args[0])
        if entry is None:
            print("«%s» در فهرست نیست." % args[0], file=sys.stderr)
            return 1
        print(rules_text(entry))
        return 0

    if cmd == "quiz":
        n, level, seed, answers = 5, None, None, None
        i = 0
        while i < len(args):
            if args[i] == "--n" and i + 1 < len(args):
                n = int(args[i + 1])
                i += 2
            elif args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--seed" and i + 1 < len(args):
                seed = int(args[i + 1])
                i += 2
            elif args[i] == "--answers" and i + 1 < len(args):
                answers = args[i + 1].split(",")
                i += 2
            else:
                i += 1
        qs = quiz_questions(n, level, seed)
        score = 0
        for k, q in enumerate(qs):
            print("سؤال %d: %s (%s) — %s؟"
                  % (k + 1, q["noun"], q["fa"], _quiz_label(q)))
            if answers is not None:
                ans = answers[k].strip() if k < len(answers) else ""
                print("  پاسخ شما: %s" % ans)
            else:
                ans = input("  پاسخ: ").strip()
            if ans == q["want"]:
                print("  ✓ درست!")
                score += 1
            else:
                print("  ✗ درستش: %s" % q["want"])
        print("نتیجه: %d از %d" % (score, len(qs)))
        return 0 if score == len(qs) else 1

    if cmd == "anki":
        level, out = None, None
        i = 0
        while i < len(args):
            if args[i] == "--level" and i + 1 < len(args):
                level = args[i + 1]
                i += 2
            elif args[i] == "--out" and i + 1 < len(args):
                out = args[i + 1]
                i += 2
            else:
                i += 1
        rows = anki_rows(level)
        text = "\n".join("%s\t%s" % r for r in rows) + "\n"
        if out:
            with open(out, "w", encoding="utf-8") as f:
                f.write(text)
            print("%d کارت در %s نوشته شد." % (len(rows), out))
        else:
            sys.stdout.write(text)
        return 0

    print("دستور ناشناخته: %s" % cmd, file=sys.stderr)
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
