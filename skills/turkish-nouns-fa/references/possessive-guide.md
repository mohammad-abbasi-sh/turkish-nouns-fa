# Possessive guide — راهنمای مالکیت و اضافه

Every form below is produced by the bundled engine (`scripts/turkish_nouns.py decline <noun> --possessive P`), not typed by hand.

## The six possessive suffixes

| Person | Suffix | Example (ev) | Persian |
| --- | --- | --- | --- |
| 1sg | -(I)m | evim | خانهٔ من |
| 2sg | -(I)n | evin | خانهٔ تو |
| 3sg | -(s)I | evi | خانهٔ او |
| 1pl | -(I)mIz | evimiz | خانهٔ ما |
| 2pl | -(I)nIz | eviniz | خانهٔ شما |
| 3pl | -(lAr)I | evleri | خانهٔ آن‌ها |

## Four nouns, full possessive paradigm

### ev — خانه

| Person | Form | Persian |
| --- | --- | --- |
| 1sg | evim | خانه من |
| 2sg | evin | خانه تو |
| 3sg | evi | خانه او |
| 1pl | evimiz | خانه ما |
| 2pl | eviniz | خانه شما |
| 3pl | evleri | خانه آن‌ها |

### kitap — کتاب

| Person | Form | Persian |
| --- | --- | --- |
| 1sg | kitabım | کتاب من |
| 2sg | kitabın | کتاب تو |
| 3sg | kitabı | کتاب او |
| 1pl | kitabımız | کتاب ما |
| 2pl | kitabınız | کتاب شما |
| 3pl | kitapları | کتاب آن‌ها |

### araba — ماشین

| Person | Form | Persian |
| --- | --- | --- |
| 1sg | arabam | ماشین من |
| 2sg | araban | ماشین تو |
| 3sg | arabası | ماشین او |
| 1pl | arabamız | ماشین ما |
| 2pl | arabanız | ماشین شما |
| 3pl | arabaları | ماشین آن‌ها |

### şehir — شهر

| Person | Form | Persian |
| --- | --- | --- |
| 1sg | şehrim | شهر من |
| 2sg | şehrin | شهر تو |
| 3sg | şehri | شهر او |
| 1pl | şehrimiz | شهر ما |
| 2pl | şehriniz | شهر شما |
| 3pl | şehirleri | شهر آن‌ها |

## The genitive + possessive pair (the Persian ezafe)

Persian «درِ خانه» is not one suffix in Turkish — it is two: the owner takes the genitive, the owned thing takes the 3rd-person possessive.

| Turkish | Breakdown | Persian |
| --- | --- | --- |
| evin kapısı | evin (ev + gen) + kapısı (kapı + 3sg) | در خانه |
| annenin arabası | annenin (anne + gen) + arabası (araba + 3sg) | ماشین مادر |
| öğretmenin kitabı | öğretmenin (öğretmen + gen) + kitabı (kitap + 3sg) | کتاب معلم |
| çocuğun kitabı | çocuğun (çocuk + gen) + kitabı (kitap + 3sg) | کتاب بچه/کودک |
| İstanbul'un restoranı | İstanbul'un (İstanbul + gen) + restoranı (restoran + 3sg) | رستوران استانبول |

## The full possessive + case stack

Suffix order is always root + plural + possessive + case. The classic example — «از خانه‌های ما»:

| Step | Form |
| --- | --- |
| 0 | ev |
| 1 | ler |
| 2 | imiz |
| 3 | den |
| **result** | **evlerimizden** |

## Common traps for Persian speakers

1. **3sg possessive -(s)I looks like the accusative -(y)I** — `evi` can mean «خانه‌اش» (his/her house) or «خانه را» (the house, accusative). Context decides; `evin kapısı` disambiguates the possessive one.
2. **The genitive alone is not enough** — `evin kapı` is wrong; the owned noun must carry the possessive: `evin kapısı` (TNC-08).
3. **Possessive pronouns are optional** — `benim evim` and `evim` both mean «خانه‌ام»; Turkish usually drops `benim`.
4. **3pl possessive is -lArI, not -lAr + -(s)I with a buffer** — `evleri` («خانه‌هایشان»), never `*evlerisi`.
5. **No vowel drop after the plural** — `şehirlerim` («شهرهایم»), not `*şehrilerim`: the drop only happens when the vowel-initial suffix attaches directly to the stem (TNC-07).
6. **After a vowel-final stem, 3sg possessive takes the s buffer** — `araba` → `arabası` («ماشینش»), while the accusative takes y: `arabayı` («ماشین را»).
