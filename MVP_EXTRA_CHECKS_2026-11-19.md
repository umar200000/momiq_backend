# Qo‘shimcha funksiyalar tekshiruvi — 2026-11-19, E navbati

Faqat lokal TEST muhit: `http://127.0.0.1:8081`, instance `8f57107916202d25`. Android emulator va admin panel. M055, tashqi integratsiyalar, staging, server konsoli va keyinga qoldirilgan ishlar ochilmadi. Push/deploy yo‘q.

## Bajarilganlar

| Holat | ID | Tekshiruv va natija |
| --- | --- | --- |
| [x] | E01 | Native profil/katalogda enagani saqlash: yurak belgisi, bosh sahifa va saqlanganlar ro‘yxati bir xil. Olib tashlangach ro‘yxat bo‘sh va profil soni 0. Serverdagi `favorites=[]` bilan tasdiqlandi. |
| [x] | E02 | Native homeVisit katalogida maksimum 150 000 so‘m: 200 000 so‘mlik TEST enaga chiqmaydi, tushunarli bo‘sh holat bor. Qidiruv/filtrlarni tozalash xizmatni Barchasiga qaytarib, enagani yana ko‘rsatadi. Matnli qidiruv, sahifalash va qolgan chegaralar shu navbatda avtomatik testlarda tekshirildi; barchasi native’da qayta bajarildi deyilmaydi. |
| [x] | E03 | Native til uz→en→ru→uz va chat bildirishnoma afzalligi true→false→true. Qayta ochilgan sozlamada tanlov saqlandi; backendda en/false oraliq holat va yakuniy asl uz/barcha true tekshirildi. Bu push yetkazish sinovi emas. |
| [x] | E04 | Alohida moliya roli bilan admin UI’dan TEST chekni aniqlashtirish, qayta yuborilganini rad qilish, v0–v3 tarix va amal egasini ko‘rish. Yaratish/qayta yuborish fixture HTTP’da; mobil qayta yuborish B04’da tekshirilgan. Balans 14 000 so‘m o‘zgarmadi. Bir xil eski chekni qayta yaratish 409 bilan rad etildi. |
| [x] | E05 | Topilgan profil tarjima nuqsoni tuzatildi: Mening profilim, Hayvonlar, Saqlangan va Shaxsiy ma’lumotlar va sozlamalar en/ru’da o‘zbekcha qolayotgan edi. `customer_widgets.dart` lug‘atiga tarjimalar qo‘shildi. Yangi APK’da inglizcha/ruscha profil vizual tekshirildi, o‘zbekcha tiklandi. |
| [x] | E06 | C02’dan qolgan qo‘shimcha `TEST Second Cat C02` native hayvonlar sahifasidan arxivlandi. Faol ro‘yxatda bitta hayvon, arxiv bo‘limi mavjud; serverda ikkinchi hayvon `archived=true`. Tarix o‘chirilmadi. |

**Yakun: ushbu 6 lokal qism bajarildi; 1 tasdiqlangan tarjima nuqsoni tuzatildi.** Katta production bandlari soni shu subtekshiruvlar bilan kamaytirilmaydi.

## Dalillar

- E01 TEST mijoz `998000001818`, listing `4396a8880b0a9236c147f30f:homeVisit`. Sevimlilar asl bo‘sh holatga qaytdi.
- E04 topup `19ee7bc07a476106396dc5ecf732125d`, 5 000 so‘m, sof sun’iy rasm: `TEST E04 / NO REAL PAYMENT`. `pending(v0) → needs_info(v1) → pending(v2) → rejected(v3)`. Moliya amallari egasi `test.c.finance`. Haqiqiy pul kiritilmadi/yechilmadi.
- Vaqtinchalik moliya hisobi yakunda disable qilindi, qayta login 401. Brauzer egasining admin hisobiga qaytarildi. Ilova TEST mijoz hisobida, o‘zbek tilida qoldi.
- [Moliya natijasi va tarix](.local/e04-admin-final.png), [inglizcha profil](.local/e05-profile-en.png), [ruscha profil](.local/e05-profile-ru.png).
- HTTP dalillar: `.local/e-fixture-http.json`, `e-amend-http.json`, `e-settings-readback.json`, `e-role-cleanup-http.json`, `e-final-http.json`. Boshlang‘ich `e-setup-http.json`dagi 409 — eski rasm bilan fixture yaratishga urinish, chek deduplikatsiyasining kutilgan himoyasi; undan keyin yangi sun’iy rasm ishlatildi.

## Tekshiruv va paket

- `flutter test test/language_test.dart test/settings_session_boundary_test.dart test/catalog_discovery_test.dart test/catalog_lifecycle_test.dart test/catalog_paging_test.dart`: **60 pass, 0 fail**.
- `flutter analyze --no-pub`: **No issues found**. `git diff --check`: xatosiz.
- `tool/build-preview.ps1`: yangi Android x64 debug APK muvaffaqiyatli yig‘ildi; install `Success`.
- Build: `f871d78-local-20261119-100254`; paket `net.momiq.app`.
- APK SHA256 va emulatorga o‘rnatilgan `base.apk` SHA256 bir xil: `CE1046A68C453D461C1AC542E965DDAFAF9C8BFEEBAE2F6854F619EF72F5DD97`.
- O‘rnatishdan keyingi birinchi ochilishda oq ekran kuzatildi. Ilovani to‘liq to‘xtatib cold-start qilish bilan tiklandi (`Status: ok`, 7 642 ms), keyin yangi profil va sozlamalar ishladi. Oq ekran uchun mustaqil ildiz sabab aniqlanmadi; uni tasdiqlangan kod tuzatishi deb sanamaymiz. Yangilashdan keyingi startup barqarorligi takroriy qurilma qabuli doirasida qoladi.
- Foydalanuvchining `analysis_options.yaml` va `android/gradle.properties` o‘zgarishlariga tegilmadi.

## MVP uchun nima ochiq

1. **To‘liq xizmat sikli:** boshlash → parvarish/video → tugatish → sharh/nizo bo‘yicha native qabul. Bu M055 va unga bog‘liq hozir ochilmagan sinovlar; ushbu navbat ularni bajarmadi.
2. **Haqiqiy xizmatlar:** SMS, MyID/tiklash, Firebase push, xarita; Xolisning haqiqiy rekvizit va tushum qabuli. Lokal OTP va TEST ma’lumot production tasdig‘i emas.
3. **Qurilma/reliz:** Samsung/iPhone’da media, OS ruxsatlari, fon/uzilishdan tiklanish, yangilash/startup, iOS native to‘liq oqimi va signing. Oldingi iOS CI build/startup buning o‘rnini bosmaydi.
4. **Server va ekspluatatsiya:** vakolatli Airnet tekshiruvi, media/disk/ruxsatlar va Telegram signalining amaliy qabuli. Hosted staging hozir egasi talab qilmayotgan, local tanlangan.
5. **Yakuniy biznes qabuli:** yurist/fiskal xulosa, rekvizit va ommaviy privacy/support/delete sahifalari, saqlash/tozalashning yakuniy qoidalari va pilot. Alohida backup/CDN/MFA egasi rad etgan talablar; ularni yangi kutayotgan vazifa deb qayta qo‘shmaymiz.

**Hozirgi xulosa:** tekshirilgan lokal MVP oqimlari ishlayapti; foydalanuvchi emulator va admin panelda sinashni davom ettira oladi. To‘liq xizmat sikli va yuqoridagi qabul shartlarisiz ommaviy relizga tayyor deb aytilmaydi. Bu audit barcha mumkin bo‘lgan edge-case va operatorning barcha yozish amallari tekshirildi degani emas.
