# turkish-nouns-fa — Turkish noun declension for Persian speakers

A **deterministic Agent Skill** for the half of Turkish grammar that
trips Persian speakers every day: noun declension. Persian has no noun
cases and no suffixes on nouns — so a learner (or an agent) must guess
which of six cases, which plural and which possessive a noun takes,
and in which order they stack (`evlerimizden` = ev + ler + imiz +
den, «از خانه‌های ما»). Guessing gets the vowels, the softening and
the order wrong, and the wrong form memorized once is hard to unlearn.
`turkish-nouns-fa` makes every form **computable**: a zero-dependency
Python engine + a hand-checked A1–B1 noun list (120 nouns with level
and Persian gloss), with everything explained in Persian.

No model calls. No downloads. No API keys. Just Python 3.8+ stdlib.

## The problem

```
Learner writes:   Ben ev gidiyorum.   /  Ben kitapı bekliyorum.
Agent (guessing): looks fine ✓         ← both are wrong, and now the
                                        learner memorizes both

With turkish-nouns-fa:
$ python3 scripts/turkish_nouns.py check "Ben ev gidiyorum"
✗ حالت اشتباه برای فعل (TNC-01): «ev» با «gitmek» حالت «Dative -(y)A» می‌خواهد؛ درستش «eve» است.
  درستش: Ben eve gidiyorum

$ python3 scripts/turkish_nouns.py check "Ben kitapı bekliyorum"
✗ صامت نرم یا دوبرابر نشده (TNC-04): «kitap» قبل از پسوند واکه‌ای به «kitab» تبدیل می‌شود؛ صورت درست «kitabı» است.
  درستش: Ben kitabı bekliyorum
```

## What it does

| Command | What you get |
|---|---|
| `decline <noun> [--case C] [--plural] [--possessive P] [--json]` | One form or the full paradigm — six cases, plural -lAr, six possessives — with a morpheme breakdown |
| `lookup <noun>` | The full paradigm of one noun, singular + plural + possessive |
| `check-form <noun> <form>` | Validates one form; when wrong, names the rule (TNC-01..TNC-10) and gives the correct form |
| `rules <noun>` | Persian explanation of the noun's pattern: harmony class, drop, softening, the front exception, -d/-t |
| `check "<sentence>"` | Flags what it can decide: wrong case for the verb, wrong harmony, unsoftened consonant, missing vowel drop, wrong suffix order, missing possessive after a genitive, bare specific object |
| `quiz [--n 5] [--level A1] [--seed N] [--answers …]` | Interactive declension drill, seeded sets reproducible |
| `anki [--level A1] [--out cards.tsv]` | Anki-importable TSV (2,136 cards across all levels) |
| `list [--level A1] [--irregular]` | The curated noun list; `--irregular` shows only the irregular nouns |

Plus an MCP server (`mcp-server/`) exposing the same engine as
seven tools (`decline`, `check_form`, `check_sentence`, `rules`,
`quiz`, `anki_export`, `list_nouns`) for any MCP client.

## Why deterministic

The engine encodes the real rules, not a table lookup for every
form:

- **Vowel harmony** — 2-way (e/a) and 4-way (ı/i/u/ü), buffer `y`
  after vowel-final stems (`arabayı`), `s` for 3sg possessive
  (`arabası`), `n` before case suffixes (`evine`).
- **Suffix order** — always root + plural + possessive + case:
  `evlerimizden`, never `*evimler`.
- **Consonant softening** — *kitap → kitabı, ağaç → ağacı,
  renk → rengi* before vowel-initial suffixes only (*kitapta* keeps
  the `p`); loanwords that never soften (*saat → saati, millet →
  milleti*).
- **Vowel drop** — *şehir → şehri, vakit → vakti, gönül → gönlü*;
  the drop survives into the possessive (*vaktim*) but never after
  the plural (*şehirlerim*).
- **Doubling** — *hak → hakkı, hat → hattı* before vowel-initial
  suffixes.
- **Front-harmony exceptions** — *saat → saati, saatte, saatler*
  and *şefkat → şefkati*; neighbours with the same -at ending stay
  back (*hayat → hayatı, sanat → sanatı*).
- **Proper nouns** — suffixes separated by an apostrophe, stem never
  softens, no plural: *İstanbul'da, Türkiye'nin, Ankara'yı*.
- **The irregular `su`** — takes a `y` buffer everywhere: *suyu,
  suya, suda, sudan, suyun*.
- **The d/t rule** — `-t` after voiceless consonants (FSTKÇŞ):
  *kitapta, ağaçtan, saatte*; elsewhere `-d`: *evde, denizden*.

120 nouns, A1 57 / A2 40 / B1 23. Every form is computed from these
rules; the test suite checks 64 engine cases and 12 MCP cases (76
tests, all passing).

## Install

### Claude Code

```bash
git clone https://github.com/mohammad-abbasi-sh/turkish-nouns-fa.git
cp -r turkish-nouns-fa/skills/turkish-nouns-fa ~/.claude/skills/
```

Then ask: *"decline kitap in the ablative plural first-person"* or
*"check this sentence: Ben ev gidiyorum"*.

### Claude.ai

Upload `dist/turkish-nouns-fa-skill.zip` (Settings → Capabilities →
Skills → Upload skill). The zip contains the SKILL.md, the engine,
the data and the references.

### Cursor

Copy `cursor/turkish-nouns-fa.mdc` into your project's
`.cursor/rules/` directory (or your global Cursor rules folder) and
restart Cursor. See `cursor/README.md` for Windsurf, Cline and
Continue.

### MCP (any client)

```bash
python3 mcp-server/turkish_nouns_mcp_server.py
```

Stdio JSON-RPC 2.0, MCP lifecycle (`initialize` →
`notifications/initialized` → `tools/list` → `tools/call`).

## Quick start

```bash
cd skills/turkish-nouns-fa
python3 scripts/turkish_nouns.py decline ev --case acc
python3 scripts/turkish_nouns.py decline kitap --plural --possessive 1pl --case abl
python3 scripts/turkish_nouns.py lookup saat
python3 scripts/turkish_nouns.py check-form saat saatı
python3 scripts/turkish_nouns.py rules şehir
python3 scripts/turkish_nouns.py check "Ben evda oturuyorum"
python3 scripts/turkish_nouns.py quiz --n 5 --level A1 --seed 42
python3 scripts/turkish_nouns.py anki --out cards.tsv
```

## Before / after

```
Before (guessing):
  "Ben ev gidiyorum"        ✓ looks fine
  "Ben kitapı bekliyorum"   ✓ looks fine
  "saatı"                   ✓ looks fine

After (deterministic):
  Ben ev gidiyorum        → Ben eve gidiyorum     (gitmek wants dative)
  Ben kitapı bekliyorum   → Ben kitabı bekliyorum (kitap → kitab-)
  saatı                    → saati                 (saat is a front exception)
  evimler                  → evlerim               (plural before possessive)
  evin kapı                → evin kapısı           (genitive needs possessive)
```

## What this is not

- **Not a web decliner.** FluenTurk's noun-case decliner is a good
  web tool for one-off lookups, but it is not an agent skill: no
  CLI, no MCP, no sentence checker, no quiz, no Anki export, and no
  Persian explanations.
- **Not a general tutor.** hamsamilton/lang-tutor covers 25 languages
  with one generic prompt; Turkish is one table row in it — no
  declension engine, no Persian glosses, no deterministic checking.
- **Not a style checker.** oguzhankayan/turkish-native fixes
  translationese in Turkish text; it touches wrong case endings as
  one pattern group among 57, but it has no declension engine and no
  Persian layer.

## Tests

```bash
python3 -m unittest discover -s tests   # 76 tests, all passing
```

## Roadmap

- [ ] Noun list growth (target 250 nouns, A2/B1 everyday vocabulary)
- [ ] Compound nouns and -lik/-ci derivations
- [ ] More sentence-checker coverage (subordinate clauses, word order)
- [ ] Possessive + case combinations in the quiz (plural + possessive + case)
- [ ] Adjective + noun agreement notes (bu ev, şu kitap)

## Contributing

The noun list lives in `skills/turkish-nouns-fa/data/nouns.json`.
Keep the schema (`tr`, `fa`, `level` ∈ A1/A2/B1, `plural_ok` =
false for proper nouns, `proper` = true for names, `drop` = true
when the second-syllable vowel drops, `stem_v` = the stem before
vowel-initial suffixes when it differs, `soften` = false for
loanwords that never soften, `special` = "su" for su, `front` =
true for the front-harmony exceptions) and verify every form against
a dictionary before adding.

## License

MIT — see [LICENSE](LICENSE).

Related: [turkish-verbs-fa](https://github.com/mohammad-abbasi-sh/turkish-verbs-fa)
· [deutsch-fa](https://github.com/mohammad-abbasi-sh/deutsch-fa)
· [deutsch-verbs-fa](https://github.com/mohammad-abbasi-sh/deutsch-verbs-fa)
· [deutsch-prepositions-fa](https://github.com/mohammad-abbasi-sh/deutsch-prepositions-fa)
· [almanibama.ir](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
