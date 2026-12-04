# turkish-nouns-fa — صرف اسم ترکی برای فارسی‌زبان‌ها

یک **Agent Skill** قطعی برای نیمهٔ دیگر گرامر ترکی که فارسی‌زبان‌ها
هر روز با آن گیر می‌کنند: صرف اسم. بعد از
[`turkish-verbs-fa`](https://github.com/mohammad-abbasi-sh/turkish-verbs-fa)
(صرف فعل ترکی)، این ستون اسمی آن است — *evi* در برابر *evı*،
*kitabı* در برابر *kitapı*، *şehri* در برابر *şehiri*، و ترتیب
پسوندها که ایجنت‌ها حدس می‌زنند و اشتباه می‌کنند.

فارسی حالت اسم و پسوند روی اسم ندارد: زبان‌آموز (یا ایجنت) باید حدس
بزند هر اسم کدام‌یک از شش حالت، کدام جمع و کدام مالکیت را می‌گیرد و
به چه ترتیبی روی هم می‌نشینند (`evlerimizden` = ev + ler + imiz +
den، «از خانه‌های ما»). حدس، واکه‌ها و نرم‌شدن و ترتیب را اشتباه
می‌کند و صورت اشتباه یک بار که حفظ شد، به‌سختی فراموش می‌شود.
`turkish-nouns-fa` همهٔ صورت‌ها را **قطعی** می‌کند: یک موتور پایتون
بدون وابستگی + فهرست دست‌بررسی‌شدهٔ ۱۲۰ اسم A1 تا B1 (سطح، معنی
فارسی) — با توضیح همه‌چیز به فارسی.

بدون فراخوانی مدل. بدون دانلود. بدون کلید API. فقط کتابخانهٔ استاندارد
پایتون ۳٫۸ به بالا.

## مشکل

```
زبان‌آموز می‌نویسد:  Ben ev gidiyorum.   /  Ben kitapı bekliyorum.
ایجنت (با حدس):     درست به نظر می‌رسد ✓  ← هر دو غلط‌اند و حالا
                                            زبان‌آموز هر دو را حفظ می‌کند

با turkish-nouns-fa:
$ python3 scripts/turkish_nouns.py check "Ben ev gidiyorum"
✗ حالت اشتباه برای فعل (TNC-01): «ev» با «gitmek» حالت «Dative -(y)A» می‌خواهد؛ درستش «eve» است.
  درستش: Ben eve gidiyorum

$ python3 scripts/turkish_nouns.py check "Ben kitapı bekliyorum"
✗ صامت نرم یا دوبرابر نشده (TNC-04): «kitap» قبل از پسوند واکه‌ای به «kitab» تبدیل می‌شود؛ صورت درست «kitabı» است.
  درستش: Ben kitabı bekliyorum
```

## چه کار می‌کند

| دستور | خروجی |
|---|---|
| `decline <noun> [--case C] [--plural] [--possessive P] [--json]` | یک صورت یا صرف کامل — شش حالت، جمع -lAr، شش مالکیت — با تجزیهٔ تکواژی |
| `lookup <noun>` | صرف کامل یک اسم، مفرد + جمع + مالکیت |
| `check-form <noun> <form>` | یک صورت را اعتبارسنجی می‌کند؛ اگر غلط باشد، قانونش (TNC-01 تا TNC-10) و صورت درست را می‌گوید |
| `rules <noun>` | توضیح فارسی الگوی اسم: کلاس هماهنگی، حذف واکه، نرم‌شدن، استثنای جلویی، -d/-t |
| `check "<sentence>"` | خطاهایی را که می‌تواند قطعی تشخیص دهد: حالت اشتباه برای فعل، هماهنگی اشتباه، صامت نرم‌نشده، حذف واکهٔ فراموش‌شده، ترتیب اشتباه پسوندها، مالکیتِ جاافتاده بعد از اضافه، مفعول مشخصِ بدون پسوند |
| `quiz [--n 5] [--level A1] [--seed N] [--answers …]` | تمرین تعاملی صرف اسم؛ مجموعه‌های seedدار قابل تکرارند |
| `anki [--level A1] [--out cards.tsv]` | خروجی TSV قابل واردکردن به Anki (۲٬۱۳۶ کارت در همهٔ سطح‌ها) |
| `list [--level A1] [--irregular]` | فهرست اسم‌های دست‌بررسی‌شده؛ `--irregular` فقط اسم‌های نامنظم را نشان می‌دهد |

به‌علاوه یک سرور MCP (`mcp-server/`) که همان موتور را به‌صورت هفت
ابزار (`decline`، `check_form`، `check_sentence`، `rules`، `quiz`،
`anki_export`، `list_nouns`) برای هر کلاینت MCP در دسترس می‌گذارد.

## چرا قطعی

موتور قواعد واقعی را پیاده می‌کند، نه جدول حفظی برای هر صورت:

- **هماهنگی واکه** — دوطرفه (e/a) و چهارطرفه (ı/i/u/ü)، میانجی `y`
  بعد از ریشهٔ واکه‌ای (`arabayı`)، `s` برای مالکیت سوم‌شخص
  (`arabası`)، `n` پیش از پسوند حالت (`evine`).
- **ترتیب پسوندها** — همیشه ریشه + جمع + مالکیت + حالت:
  `evlerimizden`، نه `*evimler`.
- **نرم‌شدن صامت** — *kitap → kitabı، ağaç → ağacı، renk → rengi*
  فقط پیش از پسوند واکه‌ای (*kitapta* همان `p` می‌ماند)؛
  وام‌واژه‌هایی که هرگز نرم نمی‌شوند (*saat → saati، millet →
  milleti*).
- **حذف واکه** — *şehir → şehri، vakit → vakti، gönül → gönlü*؛
  حذف به مالکیت هم می‌رسد (*vaktim*) ولی هرگز بعد از جمع
  (*şehirlerim*).
- **دوبرابر شدن** — *hak → hakkı، hat → hattı* پیش از پسوند واکه‌ای.
- **استثناهای هماهنگی جلویی** — *saat → saati، saatte، saatler* و
  *şefkat → şefkati*؛ همسایه‌های هم‌پایان -at پسین می‌مانند
  (*hayat → hayatı، sanat → sanatı*).
- **اسم‌های خاص** — پسوند با آپاستروف جدا می‌شود، ریشه هرگز نرم
  نمی‌شود، جمع نمی‌گیرند: *İstanbul'da، Türkiye'nin، Ankara'yı*.
- **نامنظم `su`** — همه‌جا میانجی `y` می‌گیرد: *suyu، suya، suda،
  sudan، suyun*.
- **قاعدهٔ d/t** — بعد از صامت بی‌صدا (FSTKÇŞ) حالت «در/از» با `t`
  شروع می‌شود: *kitapta، ağaçtan، saatte*؛ جای دیگر `d`:
  *evde، denizden*.

۱۲۰ اسم، A1 ‏۵۷ / A2 ‏۴۰ / B1 ‏۲۳. همهٔ صورت‌ها از همین قواعد
محاسبه می‌شوند؛ مجموعهٔ تست ۶۴ مورد موتور و ۱۲ مورد MCP را بررسی
می‌کند (۷۶ تست، همه سبز).

## نصب

### Claude Code

```bash
git clone https://github.com/mohammad-abbasi-sh/turkish-nouns-fa.git
cp -r turkish-nouns-fa/skills/turkish-nouns-fa ~/.claude/skills/
```

بعد بپرسید: *«kitap را در حالت ablative جمع اول‌شخص صرف کن»* یا
*«این جمله را بررسی کن: Ben ev gidiyorum»*.

### Claude.ai

فایل `dist/turkish-nouns-fa-skill.zip` را آپلود کنید (Settings →
Capabilities → Skills → Upload skill). زیپ شامل SKILL.md، موتور،
داده‌ها و مرجع‌هاست.

### Cursor

فایل `cursor/turkish-nouns-fa.mdc` را در پوشهٔ `.cursor/rules/`
پروژه (یا پوشهٔ قوانین سراسری Cursor) کپی کنید و Cursor را دوباره
باز کنید. راهنمای Windsurf و Cline و Continue در `cursor/README.md`
است.

### MCP (هر کلاینت)

```bash
python3 mcp-server/turkish_nouns_mcp_server.py
```

Stdio JSON-RPC 2.0، چرخهٔ MCP (`initialize` →
`notifications/initialized` → `tools/list` → `tools/call`).

## شروع سریع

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

## قبل / بعد

```
قبل (با حدس):
  "Ben ev gidiyorum"        ✓ درست به نظر می‌رسد
  "Ben kitapı bekliyorum"   ✓ درست به نظر می‌رسد
  "saatı"                   ✓ درست به نظر می‌رسد

بعد (قطعی):
  Ben ev gidiyorum        → Ben eve gidiyorum     (رفتن حالت «به» می‌خواهد)
  Ben kitapı bekliyorum   → Ben kitabı bekliyorum (kitap → kitab-)
  saatı                    → saati                 (saat استثنای جلویی است)
  evimler                  → evlerim               (جمع پیش از مالکیت)
  evin kapı                → evin kapısı           (اضافه مالکیت می‌خواهد)
```

## این چیست و چه نیست

- **ابزار وب صرف اسم نیست.** صرف‌کنندهٔ حالت اسم FluenTurk ابزار
  وب خوبی برای جست‌وجوی تک‌تک است، ولی اسکیل ایجنت نیست: نه CLI،
  نه MCP، نه بررسی‌کنندهٔ جمله، نه کوئیز، نه خروجی Anki، نه توضیح
  فارسی.
- **معلم عمومی نیست.** پلاگین lang-tutor بیست‌وپنج زبان را با یک
  پرامپت عمومی پوشش می‌دهد؛ ترکی فقط یک ردیف جدول در آن است — نه
  موتور صرف، نه معنی فارسی، نه بررسی قطعی.
- **بررسی‌کنندهٔ سبک نیست.** پروژهٔ turkish-native متن ترکی را از
  ترجمه‌وار بودن پاک می‌کند؛ پایان‌های حالت اشتباه را به‌عنوان یک
  گروه الگو از ۵۷ الگو لمس می‌کند، ولی موتور صرف و لایهٔ فارسی
  ندارد.

## تست‌ها

```bash
python3 -m unittest discover -s tests   # ۷۶ تست، همه سبز
```

## نقشهٔ راه

- [ ] رشد فهرست اسم (هدف ۲۵۰ اسم، واژگان روزمرهٔ A2/B1)
- [ ] اسم‌های مرکب و پسوندهای مشتق‌ساز -lik/-ci
- [ ] پوشش بیشتر بررسی‌کنندهٔ جمله (جمله‌های وابسته، ترتیب کلمات)
- [ ] ترکیب‌های مالکیت + حالت در کوئیز (جمع + مالکیت + حالت)
- [ ] یادداشت‌های توافق صفت + اسم (bu ev، şu kitap)

## مشارکت

فهرست اسم در `skills/turkish-nouns-fa/data/nouns.json` است. ساختار را
حفظ کنید (`tr`، `fa`، `level` ∈ A1/A2/B1، `plural_ok` = false برای
اسم‌های خاص، `proper` = true برای نام‌ها، `drop` = true وقتی واکهٔ
هجای دوم می‌افتد، `stem_v` = ریشه پیش از پسوند واکه‌ای وقتی فرق
می‌کند، `soften` = false برای وام‌واژه‌هایی که هرگز نرم نمی‌شوند،
`special` = "su" برای su، `front` = true برای استثناهای هماهنگی
جلویی) و پیش از اضافه‌کردن، هر صورت را با دیکشنری بررسی کنید.

## مجوز

MIT — نگاه کنید به [LICENSE](LICENSE).

مرتبط: [turkish-verbs-fa](https://github.com/mohammad-abbasi-sh/turkish-verbs-fa)
· [deutsch-fa](https://github.com/mohammad-abbasi-sh/deutsch-fa)
· [deutsch-verbs-fa](https://github.com/mohammad-abbasi-sh/deutsch-verbs-fa)
· [deutsch-prepositions-fa](https://github.com/mohammad-abbasi-sh/deutsch-prepositions-fa)
· [almanibama.ir](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
