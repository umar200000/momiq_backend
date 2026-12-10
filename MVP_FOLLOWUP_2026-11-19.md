# MVP qo‘shimcha amaliy tekshiruvi — 2026-11-19

A01–A05 tuzatishlaridan keyingi alohida navbat. Faqat lokal TEST yozuvlar. Xizmatni boshlash/yakunlashga bog‘liq M055, haqiqiy qurilma/provayder, staging va keyinga qoldirilgan ishlar bu navbatga kiritilmaydi. Sinab ko‘rilmagan qism yopilmaydi.

| Holat | ID | Hozirgi amaliy tekshiruv |
| --- | --- | --- |
| [x] | B01 | Yordamga galereyadan rasm yuborish, ikkala tomonda ochish, admin sabab bilan yopishi va mijoz holati. |
| [x] | B02 | Mijoz profil/hayvon tahririni mobil UI’dan saqlash, qayta ochish va admin bilan solishtirish. |
| [x] | B03 | Uyga kelib qarash e’lonini ilovadan yaratish, admin moderatsiyasi va mobil holat. Xarita/MyID ulanmaydi. |
| [x] | B04 | TEST chek uchun aniqlashtirish/rad javobi, mobil qayta yuborish va tarix. |
| [x] | B05 | Tasdiqlangan TEST tushumga sababli tuzatish, mobil qoldiq va audit tarixi. |
| [x] | B06 | Ish jadvali va yopiq sanani mobil UI’dan saqlash/qayta ochish, API readback va avvalgi holatga qaytarish. |

**Natija: 6/6 tanlangan lokal oqim tekshirildi, 2 yangi tasdiqlangan nuqson tuzatildi.** Bu jadval mahsulotdagi barcha funksiyalar yoki katta production bandlarining o‘rnini bosmaydi. Faqat ushbu tekshiruv doirasi yopildi; katta release bandlari yopilmadi.

## Tuzatilgan ikki nuqson

1. **B01: yangi yordam murojaatidan orqaga qaytganda eski status.** Admin yopgan suhbat ichida «Yopilgan» ko‘rinsa ham ro‘yxat «Ko‘rib chiqilmoqda» bo‘lib qolardi. `Navigator.pushReplacement` ota sahifaning kutishini juda erta tugatayotgan edi. Yangi suhbatdan qaytishni kutish, undan keyin yaratish sahifasini yopish va ro‘yxatni qayta yuklash tuzatildi. Regressiya testi va yangi APK’dagi native qaytish sinovi o‘tdi.
2. **B05: tushum tuzatish vaqti raw UTC, kartada browser vaqti.** Admin `wallet.js` tushum kartasi, qayta yuborish tarixi va tuzatish tarixida umumiy `adminTime` ishlatadi. Tuzatish tarixida `19/11/2026, 00:44 (Toshkent)` tekshirildi; UTC → Toshkent avtomatik regressiyasi qo‘shildi.

## Amaliy dalillar

- **B01:** `6729e168eeca473d43f2fa5ce8d4b6ee` rasmli TEST murojaat native UI’dan yuborildi; xususiy rasm ilova va adminda ochildi. Admin sabab bilan yopdi. Tuzatishdan keyingi `6c8dadac94483cce6b6fb3e4c5af06e8` murojaati yangi APK’da yaratildi/yopildi; suhbatdan bir marta qaytganda ro‘yxat ham «Yopilgan». [Mobil dalil](.local/b01-fixed-list.png), [admin dalili](.local/b01-admin-closed-final.png).
- **B02:** lokal `998000000001` hisobining ismi mobil UI’da `Abdulloh`, mavjud mushugi `TEST Momi B02` bo‘ldi. Admin mijoz kartasi aynan shu qiymatlarni ko‘rsatdi, pet ID o‘zgarmadi (`532c371833c342f885fbfbbd`). Kamera/manzil o‘zgartirilmagan. Avvalgi bo‘shga o‘xshash hayvon rasmi 1×1 TEST fixture; yangi render nuqsoni sifatida qayd etilmadi.
- **B03:** mobil UI’dan mushuk uchun uyga kelib qarash e’loni, 80 000 so‘m/hayvon/kun. Admin explicit TEST moderatsiyasi bilan tasdiqladi, mobil status «Tasdiqlangan» bo‘ldi. Listing `255a7d24717da8e21bb43427:homeVisit` balans 20 000 paytida katalogda borligi HTTP bilan solishtirildi. MyID integratsiyasi bajarilmadi. [Mobil dalil](.local/b03-listing-approved.png).
- **B04:** `b07beb92ed4c2abc52ccc2239f05b628`, 5 000 so‘mlik sof TEST chek. Boshlang‘ich fixture lokal HTTP’da yaratildi (ilk mobil chek yaratish A04’da tekshirilgan). Admin aniqlashtirish so‘radi; ilovada sabab ko‘rindi. Mobil UI’dan reference `TEST-B04-20261119-R` qilib qayta yuborildi, admin uni ko‘rib sabab bilan rad etdi. Mobil qoldiq 14 000 bo‘lib qoldi. Ikkala tarixda v0 yuborish, v1 aniqlashtirish, v2 qayta yuborish, v3 rad etish bor. [Mobil tarix](.local/b04-mobile-history.png), [admin tarix](.local/b04-admin-history.jpg).
- **B05:** avval tasdiqlangan TEST tushum `82562e690a5600cfbd77e7d6b0701632` uchun admin UI’dan 6 000 so‘mlik sababli tuzatish. Ilovada 20 000 → 14 000, −6 000 va asl +20 000 jurnal yozuvlari ko‘rindi. Asl jurnal `a736afe516a9f791676e80af13f2e75f`, tuzatish `0f1dfc278bb0a473ddf9f69b01d21f47`. 15 000 chegarasidan past bo‘lgani uchun yuqoridagi listing katalogdan chiqarildi; boshqa 3 TEST enaga qoldi. Haqiqiy bank to‘lovi yoki qaytarim bo‘lmadi.
- **B06:** native UI’da dushanba–juma 09:00–18:00 va `2026-11-25` yopiq sana saqlandi. Qayta ochilgan UI hamda server javobi mos: `days=[true,true,true,true,true,false,false]`, `start=540`, `end=1080`, `timezone=Asia/Tashkent`. [Dalil](.local/b06-schedule-saved.png). So‘ng UI orqali avvalgi cheklovsiz jadval/yopiq sanasiz holat qaytarildi, HTTP readback tasdiqladi. Adminning alohida jadval muharriri bor deb da’vo qilinmaydi.

## Test va paket

- Flutter: **870 pass, 1 mavjud opt-in skip, 0 fail** (`momiq_app/.local/b-followup-flutter.log`). Bloklangan test yoqilmadi.
- Support regressiya to‘plami: **48 pass** (`b01-support-final.log`); yuqoridagi 870 ichiga kiradi.
- Admin: **127 pass, 0 fail** (`momiq_admin/.local/b-followup-admin.log`).
- Backend jadval: **5 pass** — `python -m unittest test_sitter_availability -q`.
- Flutter analyze: **No issues found** (`b-followup-analyze-final.log`). Dastlabki testda ekran animatsiyasi settle bo‘lmagan; chegaralangan pump bilan test tuzatildi. Analyzer ko‘rsatgan mounted/braces talablari ham tuzatildi, yakuniy tekshiruvlar o‘tdi.
- Oxirgi lokal koddan APK yig‘ildi va emulatorga o‘rnatildi: `net.momiq.app`, build `f871d78-local-20261118-194526`.
- APK SHA256: `98D518483E0E02446AC5477376F5937A7B7D6446F772A9BA2C1EB689204237EB`.
- Lokal instance `8f57107916202d25`, API/admin `http://127.0.0.1:8081`. Production push/deploy qilinmadi. Backend jarayoniga restart kerak bo‘ladigan yangi kod o‘zgartirilmadi; admin assetlari reload qilindi. Eski Android paket o‘chirilmagan.

## MVP uchun hali yopilmagan qabul

- **M055 bloklangan to‘liq xizmat sikli**: real boshlash/yakunlash hamda unga bog‘liq parvarish, video, tugallangan bron sharhi va vaqtli nizo to‘liq native UI orqali yakunlanmagan. Avtomatik testlarning o‘tishi bu qabulni almashtirmaydi. Ular bu navbatda ochilmadi.
- **B navbati yakunidagi qamrov chegarasi (keyin C navbatida kengaytirildi):** enaganing qabul tugmasi, homeVisit/personal katalogdan pending bron va bekorgacha bo‘lgan ekranlar, to‘rtta operator rolining alohida login/menyulari keyingi [C01–C05 auditida](MVP_ROLES_SERVICES_2026-11-19.md) tekshirildi. Barcha edge-case, barcha operator yozish amallari va to‘liq xizmat sikli UI’da bajarilgan degani emas; C hisobotida aniq amallar ajratilgan.
- **Keyinga qoldirilganlar:** SMS/MyID/Firebase/Yandex, haqiqiy Xolis rekvizit/tushum qabuli, jismoniy Android/iOS ruxsat va media sinovi, signing, server/Telegram/hosted qabul, yurist va saqlash/tozalash yakuniy qabuli. Bu ishlar ochilmadi.
- **Production bron cheklovi** (`booking_engine.test_gate`) o‘zgarmadi. Lokal demo ishlashi ommaviy relizga tayyor degani emas.

Demo holati: profil/hayvon nomlari yuqoridagicha; yangi TEST e’lon tasdiqlangan, ammo 14 000 so‘mlik balans sabab katalogga chiqmaydi. Jadval avvalgi cheklovsiz holatga qaytarilgan. Ikki TEST support yopilgan, TEST chek rad etilgan. Pul va xizmatlar haqiqiy emas.
