# Enaga qabuli, xizmat ekranlari va operatorlar — 2026-11-19

Faqat lokal TEST instance `8f57107916202d25`, API/admin 8081. M055 xizmatni boshlash/yakunlash, integratsiyalar, real qurilma/signing va keyinga qoldirilgan ishlar ochilmaydi. Production push/deploy yo‘q.

| Holat | ID | Tekshiruv |
| --- | --- | --- |
| [x] | C01 | Enaga ilovadagi qabul tugmasi, tasdiq dialogi, admin holati, bir martalik komissiya va testdan keyingi qaytarish |
| [x] | C02 | Uyga borib qarash va shaxsiy enaga mijoz ekranlari, narx/bron/admin mosligi |
| [x] | C03 | Support, moderation, finance, administrator alohida brauzer loginlari; UI menyulari va HTTP ruxsat chegaralari |
| [x] | C04 | Ish navbatidagi texnik status matnlarini o‘zbekchalashtirish |
| [x] | C05 | Uyga tashrif uchun noto‘g‘ri tunash/olib kelish matnini tuzatish va yangi APK’da tekshirish |

**Yakun: C01–C05 doirasi 5/5 bajarildi. 3 tekshiruv yo‘nalishi va 2 topilgan matn nuqsoni yopildi.** Ota production bandlari/M055 yopilmadi; to‘liq xizmat sikli qabuliga tenglashtirilmaydi.

## Hozirgacha tekshirilgan dalillar

- C01: `2cb0db6bfb52dc0245888b427ed7046e` pending fixture lokal API orqali yaratildi. `998000000002` TEST enaga native Android ilovasida buyurtmani ochdi, «Qabul qilish» va 10 000 UZS komissiyali tasdiq dialogini bosdi. Native detail «Qabul qilingan»; admin aynan shu ID va −10 000 so‘mlik bitta commission yozuvini ko‘rsatdi. HTTP revision=1, balans farqi=1 000 000 minor birlik. Boshlash tugmasi kelajakdagi vaqt sabab o‘chiq qoldi; bosilmadi. Sinovdan keyin mijoz API orqali bekor qildi, to‘liq komissiya qaytdi va avvalgi balans tiklandi. [Mobil](.local/c01-native-accepted.png), [admin](.local/c01-admin-accepted.png).
- C03 support: faqat «Yordam murojaatlari», «Ish navbati». TEST `6f91cc0620fb65d1e3785f6e33c88b99` murojaatiga UI’dan javob yubordi (v6) va ishni o‘ziga oldi. Administrator test biriktirishini qaytardi, ikkala amal tarixda saqlandi.
- C03 moderation: faqat e’lonlar, chat shikoyatlari, sharhlar va navbat. TEST `255a7d24717da8e21bb43427:homeVisit` e’loni UI orqali to‘xtatildi. To‘xtatilgan e’londa qayta tasdiqlash tugmasi moderatorda yo‘q, administratorda bor; administrator TEST tasdiq bilan avvalgi approved holatini tikladi. Chat shikoyati #1 dalili ochildi, sharhlar bo‘sh holati va navbat ko‘rildi; yangi sharh/bloklangan xizmat yaratilmadi.
- C03 finance: faqat balans cheklari va ko‘rsatkichlar. Asl 20 000 / tuzatish 6 000 / qoldiq 14 000 yozuvlari, asl jurnal bilan bog‘lanish va Toshkent vaqti ko‘rildi. Ko‘rsatkichlar sahifasida mijozning bevosita puli kirmasligi tushuntirilgan. Yangi moliyaviy yozish amali bu rolda UI orqali yuborilmadi; vakolat avtomatik testlarda tekshirildi.
- C03 HTTP: uch cheklangan rolga tegishli endpointlar 200; `users`, `bookings`, `disputes`, `platform-settings` o‘qish va begona user/settings yozish 403. 37 tekshiruv. Dastlabki yordam navbati so‘rovida `kind` berilmagani uchun kutilgan 200 o‘rniga 403 chiqdi; helper UI ishlatadigan `kind=support` bilan tuzatildi. Bu mahsulot nuqsoni emas.
- C04: UI’da `open` / `waiting_user` xom nomlari topildi. `workStatus(kind,value)` ro‘yxat va detail uchun o‘zbekcha nom qaytaradi, noma’lum holatni yashirmaydi. Browser reload’dan keyin «Ko‘rib chiqilmoqda» / «Javob kutilmoqda» ikkala ko‘rinishda tekshirildi. Qo‘shimcha ruxsat yoki biznes qoidasi o‘zgarmadi.
- Avtomatik: admin **127/127**, backend operator/session/work-queue **20 test**, xatosiz. Loglar: `momiq_admin/.local/c-admin-tests.log`, `.local/c-role-backend.log`.

Vaqtinchalik `test.c.support`, `test.c.moderation`, `test.c.finance` hisoblari faqat shu lokal sinov uchun yaratildi. Yakunda uchalasi disable qilindi, uchala login ham 401 bilan rad etildi (`.local/c-roles-disabled.json`). Hisoblar/audit o‘chirilmagan; egasining admin hisobi ochiq qoldi.

## C02 — ikki xizmatning mijoz UI oqimi

- Alohida `998000001818` TEST mijozga vaqtincha ikkinchi mushuk qo‘shildi. Shaxsiy enaga so‘rovida ikkala mushuk tanlanib, davom etish bosilganda ekran keyingi bosqichga o‘tmadi va «Shaxsiy enaga faqat bitta hayvon uchun» xabari chiqdi. Bir mushuk bilan davom etdi.
- **Shaxsiy enaga:** katalog filtri → profil → hayvon → sana/vaqt → ko‘rsatma → narx → yuborish → detail → sababli bekor, hammasi native UI. `24.11.2026 10:00–25.11.2026 10:00`, 1 hayvon × 1 kun = **300 000 so‘m**. Bron `0f848c81d1c2f9a35c53ee6bb450d1dc` adminda aynan shu sana, hayvon va summa bilan ko‘rindi. Mobil bekor ham admin tarixida ko‘rindi. [Mobil dalil](.local/c02-personal-request.png).
- **Uyga borib qarash:** katalog filtri → profil → ikki mushuk → sana/vaqt → mavjud TEST manzili → ko‘rsatma → narx → yuborish → detail, native UI. `24.11.2026 10:00–11:00`, 2 hayvon × 1 kun × 200 000 = **400 000 so‘m**. Bir soatligi kunlik tarifni kamaytirmadi. Bron `1e25f7edbbdd5584a1773f8c639ae747` adminda aynan shu oraliq, ikki mushuk va summa bilan ko‘rindi. [Narx dalili](.local/c02-homevisit-quote.png).
- Ikkala bronning snapshot narxlari va 1 kun hisobi HTTP orqali ham tasdiqlandi. Uyga tashrif sinovdan keyin mijoz API orqali bekor qilindi, adminda bekor tarix qayta ko‘rildi. Qabul qilinmagan bu bronlarda komissiya yechilmadi. Ikkinchi mushuk olib tashlanib, TEST mijozning avvalgi bitta hayvonli profili qaytarildi (`.local/c02-readback-cleanup.json`).
- Xaritadan yangi manzil yaratish, MyID, xizmatni boshlash/yakunlash, video/sharh/nizo sikli ochilmadi. Qamrov — katalogdan pending buyurtma va bekorgacha bo‘lgan ekranlar; barcha mumkin bo‘lgan edge-case tekshirildi degani emas.

## C05 — qo‘shimcha topilma

Uyga tashrif kartasi/profilida umumiy availability komponenti «Olib kelish/ketish» va «Tunda qolish mumkin» yozuvlarini chiqargan. Endi service=1 uchun tashrif boshlanish/tugash vaqti, enaga mijoz manziliga kelishi ko‘rsatiladi. Boarding/personal matni saqlangan, backend qoidasi/narx o‘zgarmagan. Uch til va katta matnda homeVisit tunashni va’da qilmasligi tekshirildi. Katalog/availability **28 test o‘tdi**, analyze **No issues found**. Yangi lokal APK yig‘ildi va o‘rnatildi: `f871d78-local-20261119-092312`, SHA256 `9CF4853A98F7FFB50BCCCD2CF41E9898D947233F9DF1343DEED824FD3377309E`.

Yangi APK’da katalog va enaga profili qayta ochildi: «Tashrif soati cheklanmagan; bronni enaga tasdiqlaydi. Enaga sizning manzilingizga keladi…» chiqdi, tunash haqidagi jumla yo‘q. [Yangi mobil ekran](.local/c05-homevisit-fixed.png). Admin ro‘yxat/detailda ham tarjima qayta tekshirildi; [admin dalili](.local/c04-workqueue-fixed.png). Ilova va admin ochiq qoldi. Hozir ilovada alohida TEST mijoz `998000001818` kirgan.

**Joriy tekshiruvlar jami: 175 pass** (28 Flutter + 127 admin + 20 backend), qo‘shimcha 37 lokal ruxsat HTTP tekshiruvi. Bular oldingi 870 testli suite bilan qo‘shib sanalmaydi. Build muvaffaqiyatli; SDK/Kotlin migratsiya ogohlantirishlari buildni to‘xtatmadi. Yangi backend kod o‘zgarishi yo‘q, qayta ishga tushirish talab qilinmadi. Uchala repoda `git diff --check` o‘tdi; mavjud CRLF ogohlantirishlari nuqson emas.
