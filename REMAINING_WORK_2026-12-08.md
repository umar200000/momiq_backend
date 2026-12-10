# Momiq — qolgan ishlarning yagona ro‘yxati va muddat bahosi

**2026-12-11 lokal qadamlar:** [oxirgi APK va amalda ko‘rilgan ekranlar](LOCAL_PREVIEW_CHECK_2026-12-11.md). Mavjud baza saqlandi, backend/admin va emulator yangilandi; ikki buyurtma admin javobiga mos, chat/profil/hayvon/katalog navigatsiyasi ko‘rildi. 54 ochiq katak / 53 yakuniy qabulni kutadigan band hisobi o‘zgarmadi.

**2026-12-10 ichki oqimlar davomi:** [IR16–IR17 moderatsiya va apellyatsiya tuzatishlari](INTERNAL_RELEASE_AUDIT_2026-12-10.md). Yangi M band qo‘shilmadi; ota bandlarni ichki tuzatish bilan to‘liq yopish da’vo qilinmaydi.

**2026-12-10 hosted CI yangilanishi:** [CI01–CI07, topilgan xato va ichki dalillar](CI_RELEASE_CHECKS_2026-12-10.md). Quyidagi eski lokal test sonlari tarixiy; yangi Linux CI, mobil paketlar va startupning joriy holati shu hisobotda. M007/M099 yuklama, M105/M130 uzilish hamda M107 litsenziya tekshiruvlarining ichki qismlari yangilandi. Ota bandlar soni o‘zgarmadi: 54 ochiq katakdan 53 tasi qabulni kutadi, M114 waived.

**2026-12-10 versiyalarni birlashtirish:** [13 konflikt yechimi va uch loyiha moslik dalillari](RELEASE_ALIGNMENT_2026-12-10.md). 13/13 konflikt yopildi, admin SHA yangilandi va uch repo ish shoxi GitHubga push qilindi. Backend 548 pass/12 skip, mobil 931 pass/1 skip + analyze toza, admin 130+4 pass; qo‘shma API shartnomalari o‘tdi. Main/production o‘zgarmadi. Quyidagi 2026-12-08 ko‘rigidagi «13 konflikt ochiq» holati tarixiy; joriy natija yangi hisobotda. Integratsiyalar, jonli bloklangan test va server qabuli alohida qoladi.

Sana: 2026-12-08. Qamrov: backend, admin, Flutter ilovasi, muhit/build/deploy kodi, amaldagi qarorlar, production checklist va oxirgi to‘liq test dalillari. Ushbu auditda funksiyalar yoki provayderlar yoqilmadi, serverga push/deploy qilinmadi, bloklangan jonli test bajarilmadi.

## Aniq hisob

- Eski master ro‘yxatda **139 noyob M band: 85 yopilgan, 54 ochiq katak**.
- Ochiq kataklardan **53 tasi bajarish/yakuniy qabul talab qiladi**, **M114 — egasi voz kechgan 1 ta talab**.
- Bu yangi yopilgan band emas: M114 avvaldan waived edi, endi bajariladigan ish sonidan ochiq ajratildi. Master kataklari bu hisobot sabab o‘zgartirilmadi.
- Quyidagi **12 guruhda jami 53 ta M band bir martadan** berilgan. Guruhlar 53 ga qo‘shiladigan yangi vazifalar emas.
- 13 merge konflikti, domen DNS muammosi va production/test-login farqi ham yangi M bandlari emas; tegishli M008/M009/M109/M110/M113 ichidagi ishlar.
- “Ochiq band” = “buzilgan funksiya” emas: kod yozish, integratsiya, real muhitdagi tekshiruv yoki egasi/mutaxassis qabulining biri qolgan bo‘lishi mumkin.

## Hozirgi xulosa

**Lokal sinov MVP bor. Haqiqiy foydalanuvchi uchun production hali tayyor emas.** Egasi hozir haqiqiy mijoz/enaga yo‘qligini tasdiqlagan. Bu test bazasini o‘chirishga ruxsat bermaydi.

Kodda aniq ko‘rilgan to‘siqlar:

1. `booking_http.route` barcha bron yo‘llarida `booking_engine.test_gate`ni chaqiradi. U runtime va bazadagi muhit ikkalasi ham local/test bo‘lmasa **503** qaytaradi. Demak production bron hali yopiq; faqat deploy qilish bu cheklovni yechmaydi.
2. `catalog.review` production e’lon tasdig‘ini MyID tayyor bo‘lmagani sabab rad etadi. Admin profil tasdig‘i MyID o‘rniga o‘tmaydi.
3. `config.Settings.load` production + umumiy test loginni rad etadi. Mobil `AppEnvironment.validateHealth` productionda `sms=true` va `testLogin=false` talab qiladi. Haqiqiy SMS kodi hali ulanmagan.
4. `notifications.py` ichki xabarlarni beradi; `push_sandbox.py` tashqi push o‘rnidagi lokal simulator. Haqiqiy Firebase/APNs yetkazish hali yo‘q.
5. Hisobni o‘chirish murojaati/navbati bor, lekin `support_tickets.py` uni oddiy resolve bilan yakunlashni rad etadi. `retention_review.py` faqat o‘qish hisobotini beradi, jismoniy o‘chirishni yoqmaydi. Bu qismlarda haqiqiy yakunlash kodi ham qolgan.
6. 2026-12-08 ko‘rigida domen DNS’da topilmadi. 2026-12-10 da backendning 13 konflikti hal qilindi, uch repo manbasi commit qilinib API mosligi tekshirildi. Main/production chiqarilishi va serverning hozirgi ishlashi hali tasdiqlanmagan.

`TODO`/ulanmagan matnlarning har biri yangi vazifa sifatida sanalmadi: Android signing TODO’si M119; MyID xabari M038. Eski `SitterProfilePage(section:4)` ichidagi yordam xabari normal menyu yo‘li emas: `SitterHomePage` bu bo‘limni mavjud `SupportPage`ga ochadi. Shu sabab uni “yordam umuman ishlamaydi” deb belgilash uchun asos yo‘q.

## Tekshiruv dalillari va chegarasi

2026-12-08 relizdan oldingi to‘liq lokal yurish:
- Backend: **534 ta test, 522 pass / 12 skip / 0 failure/error**.
- Mobil: **931 pass / 1 mavjud skip / 0 fail**, analyzer toza.
- Admin: **130 Node + 4 verifier testi pass**.
- Mobil uchta eskirgan test tuzatildi; joriy kod to‘liq qayta sinaldi.
- Bu auditda o‘zgarmagan suite yana ishga tushirilmadi; o‘sha yakuniy loglar tekshirildi. Oxirgi iOS CI eski commitniki: yangi ish nusxasining iOS qabuli sifatida olinmaydi.
- Avtomatlashtirilgan testlar barcha haqiqiy qurilma, operator, provider va server holatlarining kafolati emas.

Dalillar: [reliz ko‘rigi](RELEASE_PREFLIGHT_2026-12-08.md), [ichki tuzatishlar](INTERNAL_RELEASE_AUDIT_2026-12-08.md), [eski master](PRODUCTION_CHECKLIST.md), [arxiv/tozalash chegarasi](RETENTION_REVIEW.md).

## Barcha bajariladigan bandlar

“Kimdan/nima kerak” ustunidagi eski qarorlar qayta so‘raladigan savol emas. Integratsiya va bloklangan ishlar egasi bilan kelishilguncha ochilmaydi.

### 1. Kod, muhitlar va serverga mos chiqarish — 6 band

Texnik ish uchun dastlabki baho: **12–24 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M008 | Muhitlarni yakuniy ajratish | Local/test/production URL, baza va login rejimini moslashtirish; egasi tanlagan local sinov hisobga olinadi. | Server manzili va kirishi; test serveri rejimi bo‘yicha kelishuv. |
| M009 | To‘g‘ri mobil paket | Haqiqiy server muhiti bilan APK/iOS konfiguratsiyasi; noto‘g‘ri URL yoki test providerli production paketni rad etish. | M008 hamda domen. |
| M109 | CI/CD va versiya juftligi | 13 konflikt, uch repo commitlari va admin SHA pin bajarildi ([dalil](RELEASE_ALIGNMENT_2026-12-10.md)). 2026-12-10 hosted CI va topilgan CI muhit xatosi uchun [alohida natijalar](CI_RELEASE_CHECKS_2026-12-10.md) bor. Server deploy lock qabuli qolgan. | Konsoldagi deploy lock qabuli ochiq. Main himoyasi bo‘yicha eski «faqat qayd» qarori saqlanadi. |
| M110 | Tekshirilgan versiyani serverga chiqarish | Bir xil tekshirilgan backend/admin juftligini joylash va HTTP orqali aynan shu fayl/commitni tasdiqlash. | DNS va test login rejimi hal bo‘lishi kerak; alohida staging serveri o‘z-o‘zidan majburiy qilinmaydi. |
| M111 | Migratsiya va yangilash ketma-ketligi | Baza yangilanishi, lock va oldingi kod bilan moslikni serverda tekshirish. | Server kirishi; test bazasi ham ruxsatsiz o‘chirilmaydi. |
| M113 | VPS sozlamalari | Nginx/systemd, HTTPS, firewall, upload limit, fayl huquqlari va kerakli timerlarni o‘rnatish/tekshirish. | Airnet boshqaruvi yoki vakolatli konsol. |

### 2. Baza va eski ma’lumot bo‘yicha yakuniy qaror — 1 band

Texnik ish uchun dastlabki baho: **3–6 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M100 | Baza migratsiyasi va test ma’lumoti | Real foydalanuvchi yo‘qligi sabab eski real ma’lumot nusxasini kutish majburiyligi qayta ko‘riladi; mavjud test bazasini saqlash va schema 31 ga mos migratsiya tasdiqlanadi. | Egasi: real foydalanuvchi yo‘q. Bu bazani tozalash ruxsati emas. |

### 3. Asosiy oqimlar va haqiqiy qurilmalar — 10 band

Texnik ish uchun dastlabki baho: **16–32 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M001 | Uch xizmatning umumiy qabuli | Toshkent shahri/viloyatida uchala xizmatni Android va iOS’da ishlatish; hudud, kun va hayvon narxi qoidalarini yakuniy tekshirish. | Ikki qurilma va sinov vaqti. |
| M055 | Xizmatni boshlash/yakunlash | Topshirish/qabul, vaqt, ishtirokchi huquqi va nizoli holatni jonli tekshirish; production bron cheklovini faqat tegishli qabuldan keyin qayta ishlash. | Avval bloklangan jonli sinov; alohida ochish qarori kerak. |
| M078 | Video oqimi | Haqiqiy kamera/galereya, video yuklash/ko‘rish, bekor qilish, ruxsat rad etilishi va uzilishdan qaytish. | Android/iPhone; lokal video kod va testlar bor. |
| M102 | Hisob va rol chegaralari | Haqiqiy server/qurilmada boshqa hisob, boshqa rol, bloklangan sessiya va media huquqlarini tekshirish. | Mos hosted versiya va sinov hisoblari. |
| M123 | Uch til va qulaylik | UZ/RU/EN, katta shrift, kichik ekran, screen reader, klaviatura va ruxsat oynalarini haqiqiy telefonlarda ko‘rish. | Telefonlar; qolgan aniq UI xatolari topilsa tuzatish. |
| M124 | Internet uzilishi va qayta ochish | Offline, sekin javob, background, jarayon yopilishi, sessiya tugashi va qoralama tiklanishini to‘liq oqimlarda sinash. | Telefonlar va server. |
| M128 | Mijoz–enaga–admin to‘liq oqimi | Balans/chek → admin tasdig‘i → e’lon → bron → komissiya → chat → parvarish → yakun → sharh; ikki qurilma va admin dalili. | M055 hamda boshqa tegishli ulanishlar. |
| M129 | Muqobil oqimlar | Rad, bekor, javobsizlik, no-show, nizo, blok, hisob/telefon/rol almashishini yakuniy tekshirish. | Tasdiqlangan siyosat; telefon tiklash uchun MyID. |
| M131 | Platforma va tarmoq matritsasi | 2026-12-10 yangi `c5f5544` Android/iOS CI paketlari hamda iPhone 16 Pro / iOS 18.6 simulatorda first-launch/cold-restart o‘tdi ([dalil](CI_RELEASE_CHECKS_2026-12-10.md)). Galaxy A52/iPhone 13 Pro Max va haqiqiy mobil tarmoq qabuli qolgan. | Telefonlar; jismoniy iOS uchun yakuniy signing bosqichi. |
| M139 | QR va chekni telefonda ishlatish | QR saqlash, to‘lov ilovasiga o‘tib qaytish, kamera/galereya, chek retry va xususiy ko‘rinishni tekshirish. | Real QR/tushum operator qabuli; maxfiy ma’lumot chatga yuborilmaydi. |

### 4. Yuklama, fayllar va uzilishdan tiklanish — 6 band

Texnik ish uchun dastlabki baho: **8–16 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M007 | Tezlik va xarajat | Kelishilgan 1 000 test hisob/100 faol foydalanuvchi hajmini haqiqiy VPSda o‘lchash, video xarajati va limitlarni belgilash. | Server resurslari; $200/oy budjet avval tasdiqlangan. |
| M099 | Ma’lumot bazasi yakuni | 2026-12-10 lokal 2 800 so‘rov va Linux CI’da ikki worker orqali 100 parallel qabul tekshirildi: 10 joyga 10 qabul, 10 komissiya, dublikat yo‘q ([dalil](CI_RELEASE_CHECKS_2026-12-10.md)). Yakuniy SQLite qarori VPS o‘lchovini kutadi; avtomatik PostgreSQL ko‘chirish talab qilinmaydi. | Haqiqiy VPS yuklama dalili. |
| M104 | VPSdagi media | Video/cheklar yo‘li, maxfiy ruxsat, disk sig‘imi, yetim fayllar va chek hajmini serverda tekshirish. | CDN/object storage bekor qilingan; VPS kirishi kerak. |
| M105 | Fon ishlarining ishonchliligi | Linux CI’da 6 worker o‘limidan keyin moliyaviy retry/jurnal tekshirildi ([dalil](CI_RELEASE_CHECKS_2026-12-10.md)). Timer va fon vazifalarini haqiqiy server restartidan keyin tekshirish qolgan. | Timer/worker sozlamalari. |
| M115 | Yangilanishdan orqaga qaytish | Amaldagi serverda eski kodga xavfsiz qaytish va operator mashqi. | Offsite restore qismi bekor; deploy rollback qismi qolgan. |
| M130 | Parallel va uzilish sinovlari | Linux CI’da bevosita va 2 Gunicorn worker orqali 100 qabul urinishlari, takroriy qabul hamda topup/qabul/bekor qilishda 6 worker o‘limi o‘tdi ([dalil](CI_RELEASE_CHECKS_2026-12-10.md)). Haqiqiy deploy/DB uzilishi va VPS qabuli qolgan. | Izolyatsiyalangan VPS sinovi; real pul bilan emas. |

### 5. Hisob o‘chirish va ma’lumot saqlash — 3 band

Texnik ish uchun dastlabki baho: **10–20 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M024 | Hisobni haqiqiy o‘chirish | Ilova so‘rovidan tashqari veb yo‘l, egani qayta tasdiqlash, faol majburiyatlardan keyin hisob/media/sessiyalarni o‘chirishni yakunlash. | Hozir so‘rov/navbat bor; haqiqiy o‘chirish hali tayyor emas. Huquqiy istisnolar kerak. |
| M097 | Audit va ikki yillik saqlash | Faqat admin o‘qiydigan o‘zgarmas jurnalning server himoyasi va ikki yildan keyingi jismoniy saqlash/tozalash tartibi. | Ikki yil va admin-only allaqachon tasdiqlangan; saqlash istisnolari mutaxassis bilan. |
| M108 | Shaxsiy ma’lumotlar hayot davri | Eksport/rozilik/saqlash/o‘chirishni yagona oqimga keltirish; bog‘liq dalillar va media tartibini yakunlash. | Huquqiy ko‘rik va M024; backupga oid voz kechilgan qism qayta majburlanmaydi. |

### 6. Admin, hujjatlar va maxfiy sozlamalar — 5 band

Texnik ish uchun dastlabki baho: **6–12 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M066 | Balans va komissiya hujjatlari | Paynet Xolis tushumi/komissiya uchun talab etilgan kvitansiya va tushuntirishlarni mutaxassis xulosasiga moslash. | Buxgalter/fiskal mutaxassis xulosasi. Click/Payme birinchi relizga qo‘shilmaydi. |
| M090 | Moderatsiya va apellyatsiya qabuli | Qayta yuborilgan e’londa admin talabini chetlash va apellyatsiyada asl sabab yo‘qolishi tuzatildi ([IR16–IR17](INTERNAL_RELEASE_AUDIT_2026-12-10.md)). Haqiqiy serverdagi egasi hisobi bilan yakuniy qabul qolgan. | Qayta ko‘rsatish vakolati admin deb tasdiqlangan; qaror qayta so‘ralmaydi. |
| M091 | Yuridik qoralamalar | Admin orqali tahrirlanadigan hujjatlarga haqiqiy rekvizitlar kiritish va yurist tasdig‘ini olish. | Qoralamalar bor; egasi/yurist ko‘rigi, veb havolalar. |
| M092 | Administrator hisobi va huquqlar | Haqiqiy egasi hisobini va rollar chegarasini serverda tekshirish. | Faqat egasi admin; MFA egasi tomonidan rad etilgan, qayta talab qilinmaydi. |
| M107 | Kalitlar va kutubxonalar | Joriy CI dependency auditlari va 3 Python/145 Pub paketining lock commitiga mos litsenziya artifactlari tekshirildi ([dalil](CI_RELEASE_CHECKS_2026-12-10.md)). Native/SDK, yuridik qabul va provider kalitlari egaligi/saqlash/almashtirish yakuni alohida qoladi. | Git skan o‘tgan; haqiqiy provider sozlamalari kelgach yakuniy tekshiruv. |

### 7. SMS va haqiqiy login — 4 band

Texnik ish uchun dastlabki baho: **8–16 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M016 | SMS yuborish | Tanlangan provider bilan haqiqiy kod so‘rash, yetkazish natijasi va xato yo‘lini ulash. | Provider kelishuvi, hisob/test kirishi. |
| M017 | OTP tekshirish | Haqiqiy challenge, muddat, bir martalik ishlatish, urinish limiti va replay himoyasi. | M016 provider protokoli. |
| M018 | Qayta yuborish va limitlar | Resend taymeri, telefon/IP limiti, xarajat va suiiste’mol nazoratini haqiqiy provider bilan sinash. | SMS ulanishi. |
| M019 | Umumiy test kodini chiqarish | SMS ishlagach 111111 ni productiondan chiqarish; app/backend health va deploy shartlarini moslashtirish. | Egasi SMSgacha test kirishni saqlashni so‘ragan. Hozir o‘zgartirilmaydi. |

### 8. MyID va hisobni tiklash — 3 band

Texnik ish uchun dastlabki baho: **16–32 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M006 | Tekshirilgan enaga talabi | Haqiqiy shaxs tekshiruvi va admin profil tasdig‘ini alohida qo‘llash; TEST belgisini realga aylantirmaslik. | MyID kelishuvi. |
| M023 | Telefon almashtirish va tiklash | MyIDga bog‘langan hisobni tiklash, eski raqam/sessiyalarni boshqarish, dublikat hisobdan himoya. | Egasi tiklashni MyID orqali deb tasdiqlagan. |
| M038 | MyID integratsiyasi | SDK/API, server tasdig‘i, callback, bekor/rad/timeout/replay va hisobga bog‘lashni amalga oshirish. | Rasmiy shartnoma, test/production kirishi; keyin haqiqiy qurilmada qabul. |

### 9. Xarita va manzil qidirish — 1 band

Texnik ish uchun dastlabki baho: **6–12 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M042 | MapKit/geokodlash | Momiq hisobidagi cheklangan kalitlar, manzil qidirish, kvota va provider xatolarini tugatish. | Yandex hisob/kalitlari. Toshkent shahri/viloyati chegarasi allaqachon tasdiqlangan. |

### 10. Telefonga push xabarlari — 6 band

Texnik ish uchun dastlabki baho: **12–24 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M014 | Providerli sinov muhiti | Mavjud lokal sinovlarga haqiqiy SMS/push va qurilma yetkazish tekshiruvini qo‘shish. | Provider hisoblari; TEST ma’lumoti realdan ajratiladi. |
| M081 | Qurilma tokenlari | Firebase/APNs tokenini olish, yangilash, ko‘p qurilma va logoutda tozalash. | Firebase egasi hisobi va iOS push sozlamalari. |
| M082 | Push yuborish navbati | Ichki hodisalarni haqiqiy providerga yuborish; retry/dublikat/commit bilan moslik. | In-app xabarlar bor; tashqi dispatcher yakunlanmagan. |
| M083 | Push ruxsat va sozlamalari | OS ruxsati bilan mijoz/enaga afzalliklarini uyg‘unlashtirish. | Android/iPhone va Firebase. |
| M084 | Pushdan sahifaga kirish | Ochiq/yopiq/fon ilovada kerakli bron/chatga kirish; login va o‘chgan obyekt holatlari. | Haqiqiy pushlar bilan qurilma sinovi. |
| M085 | Yetkazish va maxfiylik | Provider xatolari, o‘qilgan holat va lock-screen matnini tekshirish. | Haqiqiy delivery va ikki hisob/qurilma. |

### 11. Monitoring va ishlatish tartibi — 2 band

Texnik ish uchun dastlabki baho: **4–8 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M116 | Telegram va xato signallari | Health/disk/worker/API/mobil xatolarni yig‘ish va egasiga haqiqiy signal yuborish. | Telegram bot hali yo‘q; egasi hisobi, bot va server sozlamasi. |
| M117 | Operator qo‘llanmasi | Nosozlik, xarajat/limit, maintenance va kalit almashtirish tartibini real mashq bilan tasdiqlash. | Mas’ul egasi, dushanba–shanba 09–18 va 3 ish kuni allaqachon kelishilgan. |

### 12. Android/iOS nashri va pilot — 6 band

Texnik ish uchun dastlabki baho: **10–20 faol soat**. Tashqi kutish bu soatlarga kirmaydi.

| Band | Qism | Aniq qolgan ish | Kimdan/nima kerak |
| --- | --- | --- | --- |
| M119 | Android signing va AAB | Egaga tegishli signing, reliz AAB va haqiqiy qurilmada sinash. | Play hisob/kirish; signing oxirida. |
| M120 | iOS signing va TestFlight | Provisioning, APNs entitlement, archive, haqiqiy iPhone/TestFlight qabuli. | Apple hisob/kirish; signing oxirida. |
| M121 | Do‘kon deklaratsiyalari | Nashr vaqtidagi talablar, Data safety/App Privacy, account deletion va yosh/kontent shakllari. | Amaldagi rasmiy talablar nashr yaqinida qayta tekshiriladi. |
| M122 | Do‘kon sahifasi | Reliz screenshot/tavsif, support/privacy/delete URL va review hisobini tayyorlash. | Domen, tasdiqlangan hujjatlar va final ekranlar. |
| M125 | Reliz paketlari | Tekshirilgan artefakt, symbol fayllari, versiya mosligi, bosqichli tarqatish/to‘xtatish. | Yakuniy signed buildlar va crash kuzatuvi. |
| M132 | Pilot va chiqarish qarori | Kichik haqiqiy guruhda to‘liq xizmatni qabul qilish; egasining yakuniy chiqarish qarori. | Yuqoridagi to‘siqlar yechilgan bo‘lishi; voz kechilgan backup talabi alohida qayd etiladi. |

## Bajarish talab qilinmaydigan eski katak

| Band | Qaror | Hisobdagi holat |
| --- | --- | --- |
| M114 | Egasi alohida operatsion backup talabidan voz kechgan. Mavjud backup/deploy himoya fayllari o‘chirilmadi. | 54 eski ochiq katak ichida, lekin 53 ta bajariladigan band ichida emas. “Bajarildi” deb belgilanmaydi. |

M115 dagi offsite restore, M104 dagi CDN/object storage va M092 dagi MFA qismlari ham avval rad etilgan; o‘sha ota bandlarda boshqa qabul mezonlari qolgani uchun bandlar to‘liq chiqarib tashlanmadi. Click/Payme va yangi xizmat/hudud birinchi relizga qo‘shilmaydi.

## Biz qanday ketma-ketlikda tugatamiz?

1. **Versiyalar va muhit:** konfliktlar, uch repo commitlari va admin pin 2026-12-10 da bajarildi; keyingi qism — aniq commitlar CI qabuli, domen/server kirishi va test login rejimini kelishish. Oldingi main himoyasi qarori o‘zgarmaydi.
2. **Integratsiyasiz sinov MVP:** uch xizmatni bir xil test muhitida mijoz/enaga/admin bilan to‘liq ishlatish, bloklangan M055 faqat alohida ochilgach; topilgan funksional xatolarni tuzatish. Test hisobi/QR/MyID holati aniq belgilangan bo‘ladi.
3. **Server va ma’lumotlar:** media, sig‘im, fon ishlar, migratsiya va rollback; hisob o‘chirish/arxivning tasdiqlanadigan qismlari.
4. **Tashqi tayyorgarlik parallel:** egasi domen/hosting, provayder hisoblari, qurilmalar va hujjatlarni tayyorlaydi. Tayyor credentialni kodga yoki chatga yozish talab qilinmaydi.
5. **Integratsiyalar:** SMS → MyID/tiklash → xarita → push/Telegram. Ulanganidan keyin tegishli oqimlar yana tekshiriladi; kalit kiritishning o‘zi “tayyor” emas.
6. **Final qabul va nashr:** Android/iOS real qurilma, yuridik/fiskal yakun, signing, do‘kon materiallari va kichik pilot. Egasi real oqimni qabul qilgach reliz.

## Qanchada bitiramiz?

Bu o‘lchangan yakuniy muddat emas, hozir ko‘rilgan hajm uchun rejalashtirish diapazoni. Provider texnik hujjati/kirishlari va server holati aniqlangach baho qayta tekshiriladi.

| Maqsad | Taxminiy faol texnik ish | Kuniga 8–10 samarali soat bo‘lsa |
| --- | --- | --- |
| Integratsiyasiz, uch xizmatni to‘liq ko‘rib tekshiradigan sinov MVP | **30–60 soat** | **4–8 ish kuni** |
| 53 bandning texnik qismlari, integratsiyalar va yakuniy tekshiruvlar | Guruhlar yig‘indisi **111–222 soat**; muammolar/qayta sinov uchun zaxira bilan **135–270 soat** | **14–34 ish kuni**, amaliy reja sifatida **3–7 hafta** |

Birinchi qator ikkinchi qatorning ichida; ularning soati qo‘shilmaydi. Bu 53 bandning har biri yangidan yozilishini anglatmaydi: mavjud kodni haqiqiy sharoitda tasdiqlash ham bahoga kirgan.

**Shartlar:** birinchi sinov MVP bahosi domen/server yoki kelishilgan lokal sinov muhiti, qurilmalar va bloklangan to‘liq oqimni ochish imkoniyati mavjud bo‘lsa. Hammasi lokal/emulatorda qolsa real server/telefon qabuli o‘rniga qo‘yilmaydi. Umumiy baho provider hujjatlari/kirishlari, mutaxassis javoblari va signing hisoblari o‘z vaqtida kelishini nazarda tutadi.

SMS/MyID kelishuvi, tashkilot tekshiruvi, yurist/buxgalter javobi, domen va do‘kon review muddatlari **bu texnik soatlardan tashqari**. Ular aniq bo‘lmaguncha ommaga chiqarish sanasiga va’da berib bo‘lmaydi. 12 soatlik sessiya 12 soat sof kod ishi emas: build/CI/qurilma sinovi va qarorlarni kutish bor.

Birgalikdagi ishda men kod/test/CI/deploy tayyorgarligini yuritaman; egasi hisob egaligi/kirishlar, biznes va huquqiy qarorlar, qurilma va yakuniy qabulni ta’minlaydi. Birinchi qisqa bosqich tugagach qolgan vaqtni real natija asosida yangilaymiz.
