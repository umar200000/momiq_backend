# A01–A05 lokal tuzatishlar — 2026-11-19

**Natija: auditdagi 5 ta hozir bajariladigan topilma lokal doirada yopildi.** Backend qayta ishga tushirildi, yangi Android APK o‘rnatildi, ilova va admin ekranlarida tekshirildi. Bu butun mahsulotni productionga tayyor deb qabul qilish emas. Push/deploy bajarilmadi.

## Bajarilgan ishlar

| Holat | Band | Tuzatish va tekshiruv |
| --- | --- | --- |
| [x] | A01 | Server yangi amalni aniq rad etganda bron/action/requestId bilan tasdiq qaytaradi. Mobil aynan shu yangi urinishni tozalaydi; javobi yo‘qolgan oldingi urinish va mos kelmagan tasdiq eski requestId bilan saqlanadi. Kelajakdagi bronni boshlash tugmasi vaqtigacha o‘chiq, aniq boshlanish vaqti yozilgan. Emulyatorda chat/yordam/bekor qilish ochiq. Server 409, saqlash xatosi, noma’lum natija va qayta urinish regressiyalari o‘tdi. |
| [x] | A02 | Admin bron/support ro‘yxati va tafsilotida 15 soniyalik kuzatish, oxirgi tekshiruv va «Yangi ma’lumot bor» belgisi. Forma avtomatik almashtirilmaydi. Support yangilashida qoralama saqlanadi. Mobil bron tafsiloti va mavjud yordam suhbatida xavfsiz avtomatik yangilanish. Admin javobi mobil ekranga refreshsiz keldi, «TEST A02 draft» matni saqlandi. TEST enaga bekor qilganda mobil bron holati o‘zi yangilandi, adminda yangilik belgisi chiqdi. |
| [x] | A03 | Admin bron/support vaqtlarini Asia/Tashkent bilan ko‘rsatish, holatlarni o‘zbekcha chiqarish; mobil yordam vaqtini mavjud UTC+5 ko‘rinishiga keltirish. Bron sanasi, holati, komissiya va qaytim jurnali ikki ekranda solishtirildi. Yarim tundan o‘tish testi ham o‘tdi. |
| [x] | A04 | Faqat lokal bazada mavjud TEST QR, «TEST MOMIQ — PUL YUBORMANG» oluvchi va haqiqiy pul yubormaslik matni sozlandi. Android galereyasidan sintetik 20 000 so‘mlik chek tanlandi va ilovadan yuborildi. Admin rasm/QR nusxasi/reference’ni ko‘rdi va lokal TEST tushumni tasdiqladi. Mobil qo‘lda yangilashdan keyin 20 000 so‘m, tasdiqlangan chek va bitta balans yozuvi ko‘rsatdi; HTTP qoldiq ham 2 000 000 minor birlik. Haqiqiy Xolis tushumi yoki rekvizitlari tekshirilmadi. |
| [x] | A05 | Ilovada Profil → Yordam → Ilova va ulanish: paket, build, muhit, API, instance va ulanish holati. Admin «Ilova va server holati» ham shu instance’ni ko‘rsatadi. Kontent hash’i o‘zgarganda eski admin sahifasi yangi versiya haqida xabar berdi; statik javoblar no-store. Yangi APK identifikatori emulyator ekranida tekshirildi. |

## Tekshiruv natijalari

- Flutter to‘liq suite: **869 pass, 1 mavjud opt-in integration skip, 0 fail** (`momiq_app/.local/audit-fixes-flutter-final.log`). Skip bajarildi degani emas.
- Admin to‘liq suite: **127 pass, 0 fail** (`momiq_admin/.local/audit-fixes-admin.log`); oxirgi vaqt matni o‘zgarishidan keyin 27 tegishli test ham o‘tdi.
- Backend tegishli HTTP, handover, deployment health, release pair, API va logging: **77 pass, 0 fail** (`.local/audit-fixes-backend.log`, `.local/audit-fixes-api.log`). Bu yangi backend to‘liq suite natijasi emas.
- Flutter analyze: muammo yo‘q. Uch repo `git diff --check` o‘tdi.
- Dastlabki keng Flutter testida OTP tarmoq xabarining 3 til regressiyasi topildi: xato matni allowlist’i noto‘g‘ri o‘zgargan edi. Asl tekshirilgan matn tiklandi; 7 OTP testi va qayta to‘liq suite yashil. Yakuniy APK shu tuzatishni o‘z ichiga oladi.
- Bron rad javobi belgisini keyingi yuklashda tozalash oxirgi kichik tuzatishidan so‘ng 4 tegishli test qayta o‘tdi. Yakuniy APK qayta yig‘ilib o‘rnatildi.

## Ishlayotgan lokal muhit

- API/admin: `http://127.0.0.1:8081`, `local`, instance `8f57107916202d25`.
- Baza: `.local/mvp-catalog-20261111`; avvalgi ma’lumotlar saqlandi.
- Paket: `net.momiq.app`; build `f871d78-local-20261118-192235` (vaqt identifikatori UTC).
- APK SHA256: `9AFE103C28B8B14425B9D56D125CA0B0D77D5EFB184010E02FBB25F96218D73A`.
- APK: `momiq_app/build/app/outputs/flutter-apk/app-debug.apk`; metadata `.local/preview-apk.json` (app reposida).
- TEST bron `08805682d29640dfd31c3f6bfd805ff7`: qabul qilindi, muddatidan oldingi start rad etildi, tekshiruv oxirida TEST enaga tomonidan bekor qilindi; 10 000 so‘mlik komissiya qaytdi.
- TEST chek `82562e690a5600cfbd77e7d6b0701632`, reference `TEST-A04-20261119`: tasdiqlangan. +998000000001 hisobining lokal TEST balansi 20 000 so‘m. Real pul emas.
- Support `6f91cc0620fb65d1e3785f6e33c88b99`: yangi TEST xabarlar audit dalili sifatida qoldi.

## Ekran dalillari

- `.local/a01-start-time.png`: erta start o‘chiq, bekor qilish ochiq.
- `.local/a02-mobile-refresh.png`: yangi admin javobi va saqlangan mobil qoralama.
- `.local/a02-booking-auto-refresh.png`: refreshsiz bekor holatiga o‘tgan bron.
- `.local/a04-mobile-balance.png`: tasdiq, qoldiq va balans yozuvi.
- `.local/a04-admin-approved.jpg`: adminda tasdiqlangan sintetik chek.
- `.local/a05-mobile-build.png`: yangi paket va ishlayotgan API instance.
- `.local/a05-admin-version.jpg`: eski asset uchun yangi versiya xabari.

## Saqlanadigan chegaralar

M055 bloklangan jonli boshlash/yakunlash sinovi, iOS/haqiqiy telefon qabuli, SMS/MyID/Firebase/xarita, Telegram/server konsoli, staging, signing va avval keyinga qoldirilgan ishlar bajarilmadi. Production bron gate o‘zgarmadi; M019 test kirishi saqlandi. Eski Android paket o‘chirilmadi. Haqiqiy bank tushumi va reliz QR’ini egasi kiritishi kerak. Balans sahifasi qo‘lda yangilanadi; A02 avtomatik yangilanishi bron tafsiloti va mavjud yordam suhbatiga tegishli.

Auditdagi **A01–A05 lokal tuzatish navbati: 5/5 bajarilgan, 0 ochiq**. Oldingi katta production bandlari bu beshta lokal ish hisobiga sun’iy kamaytirilmadi. To‘liq qurilma MVP qabuli uchun oldingi auditdagi qolgan tekshiruvlar hanuz alohida turadi.
