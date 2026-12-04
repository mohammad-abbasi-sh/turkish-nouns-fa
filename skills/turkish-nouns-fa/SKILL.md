---
name: turkish-nouns-fa
description: Turkish noun declension for Persian speakers — decline any noun across the six cases (nominative, accusative, dative, locative, ablative, genitive), plural -lAr and the six possessive suffixes, in the correct suffix order, with a deterministic zero-dependency tool; handle vowel harmony, consonant softening (kitap→kitabı), vowel drop (şehir→şehri), doubling (hak→hakkı), the front-harmony exceptions saat/şefkat (saati, saatte, saatler), proper nouns with apostrophe (İstanbul'da) and the irregular su (suyu); check a learner's Turkish sentence for noun-form errors, drill with quizzes, and export Anki cards. Use when writing or correcting Turkish for Persian-speaking learners, when an agent must not guess a noun form, or when building Turkish-learning features. Never guess a declension — look it up.
---

# Turkish noun declension for Persian speakers — look it up, never guess it

Persian has no noun cases and no suffixes on nouns: a Persian speaker
learning Turkish must learn, for every noun, six cases, a plural and
six possessives — and the suffixes stack in a fixed order
(root + plural + possessive + case: `evlerimizden` = ev + ler + imiz +
den, «از خانه‌های ما»). Vowels harmonize with the stem, final
consonants soften or double before vowel-initial suffixes, some stems
drop a vowel (`şehir` → `şehri`), and a few words break harmony
entirely (`saat` → `saati`, `saatte`, `saatler`). Agents answering
from memory get these forms wrong constantly, and a wrong form
memorized once is hard to unlearn. This skill makes declension
**deterministic**: a zero-dependency engine plus a hand-checked A1–B1
noun list (120 nouns — level and Persian gloss), with every
explanation in Persian.

## The six cases

| Case | Suffix | Persian cue | Example |
| --- | --- | --- | --- |
| Nominative | — | فاعل / اسم تنها | ev «خانه» |
| Accusative | -(y)I | را (مفعول مشخص) | ev**i** «خانه را» |
| Dative | -(y)A | به / برای | ev**e** «به خانه» |
| Locative | -DA | در / روی | ev**de** «در خانه» |
| Ablative | -DAn | از | ev**den** «از خانه» |
| Genitive | -(n)In | اضافه (مالک) | ev**in** «خانهٔ …» |

The possessive suffixes are -(I)m, -(I)n, -(s)I, -(I)mIz, -(I)nIz,
-(lAr)I (`evim`, `evin`, `evi`, `evimiz`, `eviniz`, `evleri`). The
genitive + possessive pair builds the Persian ezafe:
`evin kapısı` = «درِ خانه» (literally «خانهٔ + درش»).

## The contract

1. **Never guess a noun form.** When Turkish text is on the table, run
   the bundled tool (pure stdlib, no downloads, no API):

   ```bash
   python3 scripts/turkish_nouns.py decline <noun> [--case C] [--plural] [--possessive P] [--json]
   python3 scripts/turkish_nouns.py decline ev --case acc        # evi
   python3 scripts/turkish_nouns.py decline kitap --plural --possessive 1pl --case abl  # kitaplarımızdan
   python3 scripts/turkish_nouns.py lookup şehir                 # full paradigm
   python3 scripts/turkish_nouns.py list [--level A1] [--irregular]
   ```

   It prints the form with a morpheme breakdown (`evlerimizden` =
   `ev + ler + imiz + den`). If the noun is not in the curated list,
   the tool says so and suggests near matches — then check a
   dictionary. Exit codes: `0` = declined · `1` = noun not in the
   list · `2` = usage error.

2. **Check a single form.** `check-form` validates one form and, when
   it is wrong, names the rule it breaks (TNC-01..TNC-10) and gives
   the correct form:

   ```bash
   python3 scripts/turkish_nouns.py check-form ev evı   # ✗ TNC-02 → evi
   python3 scripts/turkish_nouns.py check-form kitap kitapı  # ✗ TNC-04 → kitabı
   python3 scripts/turkish_nouns.py check-form saat saatı    # ✗ TNC-02 → saati
   ```

   Exit codes: `0` = valid · `1` = invalid · `2` = usage error.

3. **Explain the pattern, honestly.** Every noun carries its level
   and its Persian gloss; the engine encodes vowel harmony (2-way e/a,
   4-way ı/i/u/ü), the d/t rule, softening, vowel drop, doubling, the
   front-harmony exceptions and the proper-noun apostrophe. Use
   `rules` to get the Persian explanation:

   ```bash
   python3 scripts/turkish_nouns.py rules şehir   # vowel drop: şehri
   python3 scripts/turkish_nouns.py rules vakit   # drop: vakti
   python3 scripts/turkish_nouns.py rules saat    # front exception: saati, saatte, saatler
   python3 scripts/turkish_nouns.py rules su      # irregular: suyu, suya, suda
   ```

   See `references/case-tables.md` for the full six-case tables and
   `references/possessive-guide.md` for possessive + genitive
   constructions with Persian translations.

4. **Check learner sentences conservatively.** The checker only flags
   what it can decide — a wrong case for the verb (`Ben ev
   gidiyorum` → `eve`), a wrong vowel harmony (`Ben evda
   oturuyorum` → `evde`), an unsoftened consonant (`Ben kitapı
   bekliyorum` → `kitabı`), a missing vowel drop (`Ben şehiri
   seviyorum` → `şehri`), a wrong suffix order (`evimler` →
   `evlerim`), a missing possessive after a genitive (`evin kapı` →
   `kapısı`), a bare specific object (`Ben kitap bekliyorum` →
   `kitabımı`):

   ```bash
   python3 scripts/turkish_nouns.py check "Ben ev gidiyorum" [--json]
   # → «ev» با «gitmek» حالت «Dative -(y)A» می‌خواهد؛ درستش «eve» است.
   ```

   Exit codes: `0` = no findings · `1` = findings · `2` = usage
   error. **No finding is not a proof of correctness** — say that
   when reporting. Word order, subordinate clauses and vocabulary
   are out of scope; the checker only judges noun forms it can
   decide, and it never flags a word it does not know.

5. **Drill and export.** `quiz [--n 5] [--level A1] [--seed N]
   [--answers a,b,c]` runs an interactive drill (seeded sets are
   reproducible); `anki [--level A1] [--out cards.tsv]` exports the
   whole list as Anki-importable TSV (front: noun + Persian gloss +
   case/possessive, back: the correct form) — 2,136 cards.

## The error codes (TNC-01..TNC-10)

| Code | What it catches | Example |
| --- | --- | --- |
| TNC-01 | wrong case for the verb | ev gidiyorum → eve |
| TNC-02 | wrong vowel harmony | evı → evi |
| TNC-03 | missing y/s/n buffer after a vowel | arabaı → arabayı |
| TNC-04 | unsoftened final consonant | kitapı → kitabı |
| TNC-05 | wrong d/t in locative/ablative | kitapda → kitapta |
| TNC-06 | missing vowel drop | şehiri → şehri |
| TNC-07 | wrong suffix order | evimler → evlerim |
| TNC-08 | genitive without possessive | evin kapı → kapısı |
| TNC-09 | bare specific object | kitap bekliyorum → kitabımı |
| TNC-10 | plural/possessive harmony | evlar → evler |

## Know the limits — and say them

- The curated list is A1–B1 core vocabulary (120 nouns, v1.0.0). It
  does not replace a dictionary or a decliner for nouns outside it.
- The sentence checker is deliberately conservative: it handles simple
  sentences (pronoun + noun + verb). Complex sentences are left alone
  rather than guessed.
- The front-harmony exception is lexical, not predictable: `saat`
  and `şefkat` take front suffixes, but neighbours with the same
  -at ending (`hayat`, `sanat`, `edebiyat`) stay back — `hayatı`,
  `sanatı`, `edebiyatı`. Never generalize the exception.
- This is a deterministic reference, not a teacher: it cannot judge
  style, word choice or whether a sentence sounds natural.

## Layout

- `scripts/turkish_nouns.py` — the engine (declension, rules,
  checker, quiz, Anki export). Loads `data/nouns.json` relative to
  itself.
- `data/nouns.json` — the hand-checked noun list. Contributions
  welcome: keep the schema (`tr`, `fa`, `level` ∈ A1/A2/B1,
  `plural_ok` = false for proper nouns, `proper` = true for names,
  `drop` = true when the second-syllable vowel drops, `stem_v` =
  the stem before vowel-initial suffixes when it differs,
  `soften` = false for loanwords that never soften, `special` =
  "su" for su, `front` = true for the front-harmony exceptions),
  and verify every form against a dictionary before adding.
- `references/case-tables.md` — the full six-case tables for twenty
  nouns, including the irregulars.
- `references/possessive-guide.md` — possessive + genitive
  constructions with Persian translations and the common traps.
