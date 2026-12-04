# Case tables — جدول حالت‌های اسم

Every form below is produced by the bundled engine (`scripts/turkish_nouns.py decline <noun>`), not typed by hand. Singular, all six cases; the plural nominative is shown in the last column. Irregular nouns are marked.

## The six cases

| Case | Suffix | Persian cue |
| --- | --- | --- |
| nom | — | فاعل |
| acc | -(y)I | مفعول (را) |
| dat | -(y)A | به |
| loc | -DA | در |
| abl | -DAn | از |
| gen | -(n)In | اضافه |

## Twenty nouns, all six cases

| Noun | nom | acc | dat | loc | abl | gen | plural |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ev | ev | evi | eve | evde | evden | evin | evler |
| araba | araba | arabayı | arabaya | arabada | arabadan | arabanın | arabalar |
| kitap | kitap | kitabı | kitaba | kitapta | kitaptan | kitabın | kitaplar |
| okul | okul | okulu | okula | okulda | okuldan | okulun | okullar |
| şehir (حذف واکه) | şehir | şehri | şehre | şehirde | şehirden | şehrin | şehirler |
| vakit (حذف واکه) | vakit | vakti | vakte | vakitte | vakitten | vaktin | vakitler |
| gönül (حذف واکه) | gönül | gönlü | gönle | gönülde | gönülden | gönlün | gönüller |
| hak (نرم‌شدن/دوبرابر) | hak | hakkı | hakka | hakta | haktan | hakkın | haklar |
| su (نامنظم: su) | su | suyu | suya | suda | sudan | suyun | sular |
| saat (استثنای هماهنگی؛ بدون نرم‌شدن) | saat | saati | saate | saatte | saatten | saatin | saatler |
| şefkat (استثنای هماهنگی؛ بدون نرم‌شدن) | şefkat | şefkati | şefkate | şefkatte | şefkatten | şefkatin | şefkatler |
| İstanbul (اسم خاص) | İstanbul | İstanbul'u | İstanbul'a | İstanbul'da | İstanbul'dan | İstanbul'un | — |
| anne | anne | anneyi | anneye | annede | anneden | annenin | anneler |
| çocuk | çocuk | çocuğu | çocuğa | çocukta | çocuktan | çocuğun | çocuklar |
| restoran | restoran | restoranı | restorana | restoranda | restorandan | restoranın | restoranlar |
| yıl | yıl | yılı | yıla | yılda | yıldan | yılın | yıllar |
| ağaç | ağaç | ağacı | ağaca | ağaçta | ağaçtan | ağacın | ağaçlar |
| deniz | deniz | denizi | denize | denizde | denizden | denizin | denizler |
| öğretmen | öğretmen | öğretmeni | öğretmene | öğretmende | öğretmenden | öğretmenin | öğretmenler |
| Türkiye (اسم خاص) | Türkiye | Türkiye'yi | Türkiye'ye | Türkiye'de | Türkiye'den | Türkiye'nin | — |

## Notes

- **Vowel drop:** `şehir` → `şehri`, `vakit` → `vakti`, `gönül` → `gönlü` — the second-syllable vowel drops before a vowel-initial suffix, but stays before a consonant-initial one (`şehirde`, `vakitler`).
- **Softening / doubling:** `kitap` → `kitabı`, `ağaç` → `ağacı`, `hak` → `hakkı`, `çocuk` → `çocuğu`. Loanwords that never soften: `saat` → `saati`, `şefkat` → `şefkati`.
- **Front-harmony exceptions:** `saat` and `şefkat` take front suffixes despite a back stem vowel: `saati`, `saatte`, `saatler`. Neighbours with the same -at ending stay back: `hayat` → `hayatı`, `sanat` → `sanatı`.
- **Proper nouns:** suffixes are separated by an apostrophe and the stem never softens: `İstanbul'da`, `Türkiye'nin`, `Ankara'yı`. Proper nouns take no plural.
- **`su` is irregular:** it takes a `y` buffer everywhere a buffer is needed: `suyu`, `suya`, `suda`, `sudan`, `suyun`, `suyum`.
- **d/t rule:** after a voiceless consonant (p, ç, t, k, f, h, s, ş) the locative/ablative start with `t`: `kitapta`, `ağaçtan`, `saatte`; elsewhere `d`: `evde`, `denizden`.
