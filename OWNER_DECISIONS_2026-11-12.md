# Egasi javoblari va yangi bajarish navbati — 2026-11-12

Bu qayd oldingi kutish sabablarini yangilaydi. Oldingi “hozir 0 kod vazifasi” xulosasi ushbu javoblardan OLDINGI auditga tegishli. Qaror qabul qilinishi texnik amalga oshirish yoki production qabuli bajarildi degani emas.

| Savol | Tasdiqlangan javob | Natija / qolgan ish |
| --- | --- | --- |
| 1 | Xato yashirilgan sharh/e’lonni qayta ochishga faqat administrator ruxsat beradi | Sharh restore va rejected/suspended e’lonni tasdiqlash server/UI’da admin bilan cheklanadi. Ommaviy matn/baho tahriri yo‘q. |
| 2 | Ikkinchi tasdiq (MFA) yo‘q | Egasi MFA talabini rad etdi; “keyin tanlanadi” emas. MFA bajarildi deb yopilmaydi. Parol, sessiya va ruxsat himoyalari saqlanadi. |
| 3 | Dastlab faqat egasi ishlaydi | Yangi xodim hisoblari kerak emas; mavjud hisoblarni o‘chirish topshirig‘i emas. |
| 4 | Audit 2 yil; faqat admin o‘qiydi; hech kim tahrirlamaydi | Baza UPDATE/DELETE/REPLACE himoyasi mavjud. Ikki yillik arxiv/expiry va server qabuli hali bajarilmagan. |
| 5 | Zarur moliya/nizo/shikoyat dalillari 2 yil, admin mas’ul | Barcha profil/video uchun umumiy 2 yil emas. Video uchun oldingi 30 kun/nizo yopilgach 30 kun saqlanadi. Dalillar kategoriyasi, muddat boshlanish nuqtasi va majburiy istisnolar huquqiy ko‘rikda yakunlanadi; avtomatik o‘chirish yoqilmadi. |
| 6 | Rekvizitlarni keyin admin kiritadi; ilk matnni yordamchi yozadi, yurist tekshiradi | Admin-only versiyali rekvizit/matn muharriri va 5 o‘zbekcha qoralama. Ommaviy nashr, tarjimalar, yurist tasdig‘i, consent va veb URL alohida ochiq. |
| 7 | Fiskal mas’ul — egasi | Mas’ul ma’lum; yozma fiskal xulosa hali taqdim etilmagan. |
| 8 | Ogohlantirish Telegram orqali egasiga | Keyingi javob: bot hali yo‘q. Bot va chat ulanishi kerak. Hali yetkazildi deb belgilanmaydi. |
| 9 | Dushanba–shanba 09:00–18:00, 3 ish kuni | Asia/Tashkent. Mobil yordam ekranida uch tilda ko‘rsatiladi. Kelmaslik nizosining maxsus 48 soati o‘zgarmaydi. Avtomatik SLA hisoblash/bayramlar qoidasi bu o‘zgarishga kirmaydi. |
| 10 | Airnet; GitHub CI/CD bor | Keyingi javob: panel manzili yoki sozlangan SSH ulanishini hozir bera olmaydi. Hosting ma’lum, vakolatli konsol kirishi mavjud emas. Deploy kaliti cheklanganligi o‘z kuchida. |
| 11 | Hozircha sinov muhiti local | Hosted staging hozir buyurtma qilinmaydi. Lokal natija hosted staging/deploy qabuli deb ko‘rsatilmaydi. |
| 12 | Oylik texnik budjet $200 | Xarajat yuqori chegarasi; hech qanday pulli xizmat avtomatik sotib olinmadi. |
| 13 | Video va cheklar VPSda; CDN va alohida backup yo‘q | Object-storage/CDN xaridi bekor. Hozirgi VPS private media himoyasi va disk nazorati tekshirilishi kerak. Cheklarning DB/Base64 hajmini boshqarish va kerak bo‘lsa VPS fayliga ko‘chirish talabi alohida qoladi. |
| 14 | Backup kerak emas | Offsite backup va unga bog‘liq restore mashqi egasi voz kechgan talablar. VPS yo‘qolganda tiklash kafolati yo‘q. Mavjud nusxalar o‘chirilmadi; deploy/migrationdagi himoya nusxalarini olib tashlash yoki jonli timerlarni o‘chirish bajarilmadi. |
| 15 | Hisoblar/kalitlar egasi faqat loyiha egasi | Qo‘shimcha recovery mas’uli yo‘q; mavjud himoyalar o‘chirilmaydi. |
| 16 | Firebase’ni egasi keyin ochadi | M014/M081–M085 provider va qurilma qabuli kutishda. |
| 17 | Xarita keyin | M042 kutishda. |
| 18 | SMS kelishuvi kutiladi | M016–M019 kutishda. Ishlayotgan server test kirishi saqlanadi. |
| 19 | Hisob MyID orqali tiklansin | M023 MyIDga bog‘landi; tayyor bo‘lmaguncha ishlaydi deb ko‘rsatilmaydi. |
| 20 | MyID kelishuvi kutiladi | M006/M038 kutishda. |
| 21 | Eski bazaning tozalangan nusxasi yo‘q | M100 eski ma’lumotli migratsiya qabuli ochiq. Sintetik migratsiya dalili mavjud, asl nusxa o‘rnini bosmaydi. |
| 22 | iPhone 13 Pro Max va Samsung Galaxy A52, aka/ustozniki | Modellar ma’lum; ulanish, OS versiyasi va amaliy sinov hali yo‘q. |
| 23 | Bloklangan test sababini ko‘rib chiqish | Oldingi qayd: live TEST bron/accept va APK install avtomatik approval tomonidan rad etilgan. Shu javob sinov o‘tdi degani emas; bu turn’da install/live M055 qayta bajarilmadi. |
| 24 | Do‘kon hisoblari ochilgan; domen olinadi | Hisoblarning kirish/egalik tafsiloti, domen, public support/privacy/delete URL kerak. Signing oxirida. |
| 25 | Pilot va yakuniy qabul mas’uli — egasi | Pilot qatnashchilari va haqiqiy oqim qabuli hali ochiq. |

## Ushbu javoblardan ochilgan aniq ishlar

- [x] D01 — 25 javobni qayd qilish; MFA, CDN/object storage va alohida backupdan voz kechishni “bajarildi”dan ajratish.
- [x] D02 — M090 sharh va cheklangan e’lonni qayta ko‘rsatish faqat administratorga tegishli; backend va UI regressiya testlari. 2026-12-10 da qayta yuborilgan e’lon orqali chetlash va apellyatsiyada asl sabab ko‘rinishi bo‘yicha ikki qo‘shimcha nuqson tuzatildi: [IR16–IR17](INTERNAL_RELEASE_AUDIT_2026-12-10.md).
- [x] D03 — M091 admin-only rekvizit va 5 qoralama muharriri: yangi versiya, eski versiyani o‘zgartirmaslik, audit, stale konflikt, qoralamani saqlab qolish va matn ko‘rinishida preview. Schema 30.
- [x] D04 — M007/M117 support jadvalini mobil ekran va qoralamalarda uch tilda/tegishli matnda ko‘rsatish; umumiy 3 ish kuni maxsus 48 soatlik nizoni almashtirmaydi.
- [ ] D05 — M097/M108 ikki yillik audit/dalil retentionni kategoriyalar va saqlash boshlanish sanasi bilan amalga oshirish; majburiy saqlash istisnolarini yurist bilan tekshirish. Mavjud yozuvlarni hozir o‘chirmaslik.
- [x] D05a — 2 kalendar yilni Toshkent vaqti bo‘yicha hisoblash; kabisa kuni, aniq chegara, yaroqsiz/kelajak sana, ochiq bron/nizo/murojaat va keyingi moliyaviy tuzatishlarni hisobga oladigan o‘qish rejimidagi tekshiruv.
- [x] D05b — Admin-only audit arxiv ko‘rinishi va 6 toifa uchun metadata hisoboti; 50 tadan sahifalash, o‘qish auditi, yozish usullarini rad etish. Asl yozuvlarni o‘chirish/tahrirlash himoyasi saqlandi.
- [x] D05c — Admin panelda **Komissiya / QR → Audit va saqlash muddatlari**; qayta yuklash, kechikkan javob, noto‘g‘ri javob va matn xavfsizligi testlari. [Qoidalar va ochiq yakuniy qismlar](RETENTION_REVIEW.md).
- [ ] D06 — M116 Telegram bot/chat konfiguratsiyasi va amaliy signal; ulanish ma’lumoti kutiladi.
- [ ] D07 — M109/M111/M113 Airnet konsoli orqali deploy, TLS, xizmat va disk huquqlarini tekshirish; ulanish kutiladi.
- [ ] D08 — M104 VPSdagi video/chek saqlash va hajm boshqaruvi; offsite/CDN xaridisiz. Amaldagi server hajmi/yo‘li/limitlarini tekshirish kerak.
- [x] D08a — Video qabul qilish/qayta ishlash/e’lon qilishdan hamda yangi chek/tahrir yozishdan oldin disk joyini tekshirish. 256 MiB texnik zaxira + yangi yozuv allowance; vaqtinchalik 503, o‘qilmagan video tanasida ulanishni yopish, dublikat chek retry’sini qayta yozmaslik. Disk to‘lishidagi qisman fayl/DB rollback va qayta urinish sinaldi.
- [x] D08b — Lokal hajm hisoboti: joriy va o‘zgarmas chek nusxalarining Base64 baytlari, hali purged bo‘lmagan video yozuvlari hajmi/soni, tozalashni kutayotganlar soni. Maxfiy mazmunsiz va o‘qish rejimida; aniq chegara/ortiqcha hajm exit kodlari sinaldi. [Amaliy chegaralar](OPERATIONS.md#vps-media-hajmini-boshqarish--lokal-tayyor-qism).
- [x] D08c — Qayta ishlash orasida disk joyi tugaganda ffmpeg xatosini buzilgan video deb ko‘rsatmaslik; playback/poster xatosida diskni qayta tekshirish, vaqtinchalik 503, qisman fayllarni tozalash va ayni so‘rovni qayta yuborish sinovi.
- [ ] D09 — M055 avvalgi blok shartini alohida ko‘rib chiqish; native/live test yopilmagan.

2026-11-12 D09 o‘rnatish sababini aniqlash: asl suhbat tool javobi topildi. 2026-10-28 18:39:51 UTC da Android debug build muvaffaqiyatli tugagan; preview manifest/hash tekshiruvi, `adb reverse`, `adb install -r` va `am start`ni o‘z ichiga olgan keyingi buyruq CreateProcess bosqichida `rejected: blocked by policy` bilan rad etilgan. Qaysi qismi sabab bo‘lgani yoki qo‘shimcha rationale berilmagan; bu Android Package Manager o‘rnatish xatosi emas. 2026-10-28 06:35 UTC dagi M055 jonli TEST bron/accept rad javobi alohida hodisa. Hozirgi tekshiruvda emulator ulangan, /data’da 5.4 GB erkin joy; unda `com.example.momiq_app` 28-oktabr nusxasi bor. Lokal tayyor APK 29-oktabr fayli, ish kodi esa `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c`; eski APK yangi kod dalili emas. Yangi install bu diagnostikada bajarilmagan. Tarixiy radni hozirgi doimiy taqiq yoki joriy Android/signature xatosi sifatida ko‘rsatmaslik; yangi x64 preview build va o‘rnatishning amaldagi natijasi hali olinmagan. M055, install va production release alohida qabul bosqichlari bo‘lib qoladi.

Hozirgi D navbatida **10 ta mustaqil qism bajarilgan**: D01–D04, D05a–D05c, D08a–D08c. **5 ta yakuniy band ochiq**: D05 (yurist/haqiqiy tozalash/server qabuli), D06 (Telegram), D07 (server konsoli), D08 (VPSning amaldagi hajmi/ruxsati/qabuli), D09 (bloklangan sinov). Bu eski 37 ta production bandining barchasi yopildi degani emas. Shu navbatda aniqlangan, yuqoridagi kutishlarga bog‘liq bo‘lmagan kod qismlari tekshirilib bajarildi.

### D09 yangi Android preview o‘rnatilishi — 2026-11-12

- [x] Egasi yangi paketni yig‘ish/o‘rnatish/ochishni alohida so‘radi. Mobil `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c` ish nusxasidan `tool/build-preview.ps1 -Port 8081` orqali Android x64 debug build muvaffaqiyatli tugadi (174,1 soniya). Foydalanuvchining `analysis_options.yaml` va `android/gradle.properties` o‘zgarishlariga tegilmadi.
- [x] Yangi `net.momiq.app` APK hajmi 254732729 bayt, SHA256 `D6919DCAB645FC7F508732E16B39840081E336D59EEFB51890A8705B417B51B1`. Manifest lokal `http://127.0.0.1:8081/api` va ishlayotgan `8f57107916202d25` backend nusxasiga mos. Build logi ilova reposidagi `.local/preview-build-latest.log`da.
- [x] Alohida `adb install -r` amali `Success` qaytardi; bu safar policy yoki Android o‘rnatish bloki kuzatilmadi. Pixel_7_Pro / emulator-5554 o‘rnatilgan vaqti 2026-11-12 20:48:04; qurilmadagi `base.apk` SHA256 yangi fayl bilan aynan bir xil.
- [x] `net.momiq.app/.MainActivity` cold start `Status: ok`; simulator oynasi oldinga chiqarildi, LOCAL belgili yangi ilovada rol tanlash ekrani vizual tekshirildi. 8081 port yo‘naltirishi va backend health tekshirildi. Eski `com.example.momiq_app` nusxasi ochilmadi, foydalanuvchi ma’lumotlari o‘chirilmadi.
- [ ] M055 jonli bron/accept, OTP va barcha native oqimlar bu ishda tekshirilmadi; D09 ota bandi to‘liq yopilmadi. Production deploy yoki signing qilinmadi. Yuqoridagi tarixiy install rad javobi amaldagi doimiy blok sifatida talqin qilinmaydi.

## Huquqiy qoralama chegarasi

`legal_drafts.json` mavjud mahsulot qoidalari va ushbu javoblardan yozildi. 2 yil egasining siyosati bo‘lib, barcha qonuniy saqlash majburiyatlari aynan 2 yil degan xulosa emas. Rekvizitlar ataylab bo‘sh; bo‘sh joyga tashkilot/STIR/manzil uydirilmagan. Qoralamalar ommaviy oferta yoki foydalanuvchi roziligi sifatida avtomatik nashr qilinmaydi. Yurist shu admin hisobida matnlarni tahrirlashi yoki egasiga tahrirni berishi mumkin; yangi alohida xodim hisobi ochilmadi.

Yurist uchun rasmiy manbalar: [Shaxsga doir ma’lumotlar to‘g‘risida, Lex.uz](https://www.lex.uz/uz/acts/-4396419?ONDATE=25.07.2026+00), [Elektron tijorat to‘g‘risida, Lex.uz](https://www.lex.uz/uz/acts/-6213382?ONDATE=25.07.2026+00). Majburiy retention, no-refund sharti, VPS joylashuvi va hisob o‘chirish istisnolari alohida tekshiriladi.

## Tekshiruv dalili

- Backend: yangi huquqiy hujjat/rol/migratsiya/readiness va API yo‘llarida 89 target test; keyin to‘liq `unittest discover` — 494 ta, 482 o‘tdi, 12 muhitga bog‘liq skip, 0 xato. Birinchi full run’da bitta eski restore testi schema 29 kutgan; schema 30 kutilishiga moslandi va butun suite qayta o‘tdi. Operatsion backup yoqilmadi; bu testlar vaqtinchalik bazalarda ishlaydi.
- Admin `64303e0457bec4f685e04e75d71eb9cd211c117d`: 120 Node testi, JS sintaksisi, secrets scan; [CI 43237484201](https://github.com/umar200000/momiq_admin/actions/runs/43237484201) muvaffaqiyatli, deploy skipped. Backend pin aynan shu nusxaga bog‘landi va release-pair tekshirildi.
- Mobil `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c`: 31 support widget/target/binding/resolution testi, Flutter analyzer — xato yo‘q. [CI 43237496298](https://github.com/umar200000/momiq_app/actions/runs/43237496298): `test` (131248665763), `ios-simulator` (131248665336) va `ios-startup` (131255756684) muvaffaqiyatli. Android ARM64 va unsigned iOS QA paketlari yig‘ildi. Startup logida aynan shu sourceSha, `net.momiq.app`, iPhone 16 Pro / iOS 18.6 simulyatori, `first-launch` va `cold-restart`da Mijozman / Enagaman / Davom etish yorliqlari tanilgani tasdiqlandi. Ikki screenshot va manifest CI artefaktida 7 kun saqlanadi. Bu haqiqiy iPhone 13 Pro Max, OTP, bron oqimi yoki signing qabuli emas.
- Lokal `http://127.0.0.1:8081/admin/`: mavjud TEST bazada schema 30, autentifikatsiyalangan administrator orqali 5 qoralama va tarix GET tekshirildi. Rekvizitlar bo‘sh, uydirma tashkilot ma’lumoti yo‘q. UI yo‘li: **Komissiya / QR → Hujjatlar va rekvizitlar**.
- Backend draft PR’da main konflikti avvaldan bor, mergeable=false qayta tekshirildi. Yangi to‘liq backend GitHub CI/deploy bajarildi deyilmaydi; lokal to‘liq sinov dalili yuqorida. M019 test kirishi production serverida o‘zgartirilmadi.

### D05 lokal tekshiruv va iOS yakuni — 2026-11-12

- [x] Avval ishlayotgan iOS startup tekshiruvi tugashi tekshirildi: yuqoridagi uchala app job success. Ilova kodi qayta o‘zgartirilmadi.
- [x] Retention bo‘yicha 15 yangi backend testi o‘tdi: sanalar, ochiq ishlar, keyingi yopilgan apellyatsiya/kredit tuzatishi, 500 ta tarix chegarasi, ruxsat, sahifalash, audit xatosida javob bermaslik va bazadagi asl yozuvlar o‘zgarmasligi.
- [x] To‘liq backend suite: 508 ta test, 496 o‘tdi, 12 muhitga bog‘liq skip, 0 xato (`.local/retention-full-backend.log`). Suite ishga tushganidan keyin qo‘shilgan bitta qo‘shimcha moliyaviy tuzatish regressiyasi ham yakuniy 15/15 retention target run’da o‘tdi (`.local/retention-final-target.log`). Bloklangan jonli M055 testi va integratsiyalar ishga tushirilmagan.
- [x] Admin `1cd73507c2d0a936ba093a0353d76777c2c50003`: 125/125 Node testi, JS sintaksisi va [CI 43242775975](https://github.com/umar200000/momiq_admin/actions/runs/43242775975) success; deploy skipped. Backend pin va release-pair tekshiruvi aynan shu commitga mos.
- [x] Lokal 8081 jarayoni tekshirilgan PID bilan yangilandi. Administrator orqali oltita retention kategoriyasi, audit arxivi va yangi panel fayli HTTP orqali tekshirildi. Yangi tushum yoki bron yaratilmagan; o‘qish auditlari yozildi. UI uchun avtomatik DOM testlari o‘tdi; vizual/qurilma qabuli deb ko‘rsatilmaydi.
- [ ] D05 yakuni: huquqiy istisnolar, jismoniy tozalash tartibi va server qabuli ochiq. Hisobot `expired_review` desa ham o‘chirish ruxsati yo‘q. Alohida arxiv nusxasi/backup yaratilmagan. Telegram va server kirishini kutadigan ishlar bajarilmadi.

### D08a–D08b lokal qismi — 2026-11-12

- Dastlab 15 ta storage/instance-report/request-logging target testi o‘tdi. So‘ng video nusxalash o‘rtasida ENOSPC regressiyasi qo‘shildi va to‘liq suite bilan tekshirildi: **517 ta test, 505 pass, 12 muhitga bog‘liq skip, 0 xato** (`.local/storage-full-backend.log`). Barcha yozuvchi ssenariylar vaqtinchalik sintetik bazalarda; bloklangan jonli M055/install bajarilmagan.
- Haqiqiy lokal 8081 bazasi uchun `instance_report` read-only yuritildi: schema 30, 256 MiB erkin joy chegarasi o‘tdi; receipt/video ma’lumoti yoki fayl yo‘li hisobotga chiqarilmadi. Bu Airnet VPS disk o‘lchovi emas.
- Backend/admin release-pair `1cd73507c2d0a936ba093a0353d76777c2c50003` bilan mos. Admin va ilova kodi bu bosqichda o‘zgarmagan.
- Rejadagi M090/M092/M097/M104/M114/M115/M117 kutish sabablari egasining javoblariga moslashtirildi. MFA/offsite/CDN voz kechilgan qismlar tugallangan deb belgilanmadi. Production kataklarining yopilish soni sun’iy kamaytirilmadi.
- Server konsoli, Telegram, integratsiyalar, jismoniy dalil o‘chirish va operatsion backup yoqish bajarilmagan. Disk preflight parallel jarayonlar uchun rezervatsiya yoki barcha disk sarfining kvotasi emas; haqiqiy VPS qabuli ochiq.

### D08c — dekoder xatosi va disk joyi, 2026-11-12

- [x] **Lokal xizmatga yuklandi, 21:09 Toshkent:** egasining alohida topshirig‘i bilan `8ad74ce` kodidagi D08c o‘zgarishi 8081da qayta ishga tushirildi. Listener PID 15580 dan 26676 ga o‘zgardi; `.local/mvp-catalog-20261111` va `instanceId=8f57107916202d25` saqlandi. Seed yoki migratsiya buyrug‘i alohida yuritilmadi. Health va admin sahifasi HTTP 200, startup error log bo‘sh. Android `net.momiq.app` PID 6790 o‘zgarmadi, 8081 reverse saqlandi, emulator ichidan TCP ulanishi exit 0; adminning mavjud ochiq formasi qayta yuklanmadi. Emulator orqali raw HTTP javobini olish diagnostikasi bo‘sh natija berdi, shuning uchun u HTTP dalili sifatida sanalmaydi. Lokal host HTTP va emulator TCP tekshiruvlari alohida qayd qilindi.
- [x] Restartdan keyin yangi kod bilan uchta D08c regressiyasi izolyatsiyalangan fayl/bazada qayta o‘tdi (3/3, 4,035 s; `.local/d08c-restart-check.log`). Ishlayotgan foydalanuvchi bazasiga sun’iy disk xatosi qo‘llanmadi. Bloklangan jonli M055, production, Telegram va qoldirilgan ishlar bajarilmadi.

- Nuqson avval regressiyada tasdiqlandi: playback va poster yaratish paytida disk bo‘sh joyi 0 bo‘lib qolsa ham `ValueError` orqali “video buzilgan” xabari qaytarilgan. ffmpeg stderr foydalanuvchiga chiqarilmaydi.
- Endi chiqish fayli yaratuvchi ffmpeg amali muvaffaqiyatsiz bo‘lsa o‘sha diskning 256 MiB zaxirasi qayta tekshiriladi. Joy yetmasa `StorageUnavailable` va mavjud HTTP 503 ishlaydi. Joy yetarli bo‘lganda buzilgan media avvalgidek rad etiladi. Bu barcha ffmpeg nosozliklari yoki disk kvotalari sababini aniqlash kafolati emas.
- `python -X utf8 -m unittest -q test_video_media test_storage_capacity test_booking_videos`: **24 test, 0 xato**, 57,543 soniya; `.local/decoder-capacity-final.log`. Haqiqiy video qayta ishlash, parallel retry, commit uzilishi, xususiy ijro va yangi uch regressiya ham bor. Yangi izolyatsiyalangan sinovda qisman fayllar tozalandi, baza aynan saqlandi, asl video va request ID bilan keyingi urinish o‘tdi.
- Foydalanuvchi sinov qilayotgan lokal xizmat/ilova qayta yoqilmadi, ma’lumotlari o‘zgartirilmadi. Kod tuzatishi ishlayotgan 8081 jarayoniga va productionga hali yuklanmagan. Bloklangan jonli M055 sinovi, integratsiyalar va qoldirilgan ishlar bajarilmadi. D08/M104 ota bandlari ochiq.
