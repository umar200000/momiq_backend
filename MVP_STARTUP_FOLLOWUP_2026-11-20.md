# Boshlanish va qo‘shimcha funksiyalar — 2026-11-20

Faqat lokal TEST instance `8f57107916202d25`, API/admin `127.0.0.1:8081`, Android emulator. Bloklangan M055, tashqi integratsiyalar, staging, server konsoli va keyinga qoldirilgan ishlar ochilmadi. Push/deploy yo‘q.

## Bajarilgan doira

| Holat | ID | Amal va dalil |
| --- | --- | --- |
| [x] | F01 | Paketni yangilash/ochish ketma-ketligi va birinchi ekran himoyasi tuzatildi. Yangi paket install→bosh sahifa, keyin 2 cold restart→bosh sahifa vizual tekshirildi. Hisob saqlandi. Quyida sabab va isbot chegarasi ajratilgan. |
| [x] | F02 | Admin TEST javobi→mobil ichki bildirishnoma→aynan shu yordam suhbati→mobil javob→admin ko‘rishi→admin yopishi→mobil yopilgan holat. O‘qilmaganlar 17→16; o‘qish vaqti cold restartdan keyin serverda o‘zgarmadi. |
| [x] | F03 | Admin yordam tafsilotidagi texnik `general`/`reply`/`resolve` matnlari o‘zbekcha mavzu/amal nomlariga almashtirildi. Qayta yuklangan adminda «Umumiy savol», «Javob», «Yopilgan» ko‘rildi. |
| [x] | F04 | Native «Profil nusxasini saqlash»→rozilik oynasi→Android Downloads→Save→«Nusxa saqlandi». Hosil bo‘lgan 1 355 bayt JSON o‘qildi: to‘g‘ri TEST owner, profil, manzil, hayvonlar va afzalliklar. Token/parol, chat, chek, hamyon yoki surat payloadlari yo‘q. |

**4 ta lokal tekshiruv/tuzatish doirasi bajarildi.** Bu katta production bandlari yoki to‘liq xizmat sikli yopildi degani emas.

## F01 — nimalar aniqlandi

1. Oldingi APK ishlayotgan paytda `adb install -r` berilgan. 19-noyabr 15:04 logida Android `PackageUpdateActivity` ochgani va undan keyin Momiq jarayonini qayta yaratgani bor. 20-noyabr diagnostikasida shu yangilash ketma-ketligi ikki marta `am start -W` natijasida `Activity: com.android.systemui/...PackageUpdateActivity`, `LaunchState: UNKNOWN (0)` va «already running» ogohlantirishini qaytardi. Bu **Momiq ekrani muvaffaqiyatli ochildi** degan dalil emas.
2. Diagnostik buildda platforma sozlamalari aybdor deb tasdiqlanmadi: `binding 465ms`, `exports 544ms`, `language 626ms`, `first-frame 4470ms`. Android kutubxonalari/debug resurslarini yuklash va kadr chizish ham alohida vaqt olgan. Backendga ulanish muammosi deb noto‘g‘ri talqin qilinmadi.
3. Kodda haqiqiy zaiflik bor edi: `runApp`dan oldin eksport vaqtinchalik fayllarini tozalash va til sozlamalarini kutish, boshlanish xatosi/timeout uchun foydalanuvchi ekrani yo‘qligi. Android launch/normal foni ham oq rangda edi. Kechikish yoki platforma xatosida ilova oq ekranda qolishi mumkin edi.

**Isbot chegarasi:** 19-noyabrdagi PID 3835 ichida Dart bosqich markerlari bo‘lmagan; eski oq ekran holatining yagona ildiz sababini retrospektiv ravishda to‘liq isbotlab bo‘lmaydi. Takrorlangan yangilash/ochish xatosi va koddagi birinchi ekran zaifligi tuzatildi. Bu barcha qurilmada oq ekran boshqa sabab bilan hech qachon chiqmaydi degan kafolat emas.

## F01 — tuzatish

- `tool/start-preview.ps1` doim joriy koddan build qiladi. Build muvaffaqiyatsiz bo‘lsa eski APK’ni o‘rnatmaydi. Local health/instance/API va APK hashini tekshiradi.
- Eski ilova **o‘rnatishdan oldin** force-stop qilinadi; install ma’lumotlarni saqlagan holda `-r`; undan keyin `am start -S -W` bilan cold start. `PackageUpdateActivity` yoki «already running» natijasi qabul qilinmaydi.
- Androidning qisqa `am start` kutishi sekin debug emulatorda timeout bo‘lishi mumkin. Bu avtomatik muvaffaqiyatga aylantirilmaydi: yangi PID’dan 60 soniya ichida birinchi Flutter kadri markeri, jarayon o‘zgarmagani va o‘rnatilgan APK xeshi talab qilinadi. Vizual tekshiruv alohida majburiy dalil bo‘lib qoladi.
- `main.dart` darhol UI’ni ishga tushiradi. `StartupGate` platforma tayyorlashdan oldin ko‘rinadi; 15 soniyada javob bo‘lmasa xavfsiz qayta urinish taklif qiladi. Parallel retry bir xil davom etayotgan platforma operatsiyasini kutadi. Timeout yoki xato sessiya/qoralamalarni o‘chirmaydi, hali tayyor bo‘lmagan ichki sahifani ochmaydi.
- Android boshlang‘ich foniga Momiq rangi va mavjud ikonka qo‘yildi. Bu xatoni faqat rang bilan berkitish emas: tayyorlash xatosining ekrani va retry alohida testlangan.
- Debug logda faqat bosqich/vaqt yoziladi; token, telefon yoki profil yozilmaydi. Release rejimida bu markerlar chiqarilmaydi.

## Yangi paket va ishga tushirish dalili

- Build `f871d78-local-20261120-052322`, paket `net.momiq.app`.
- SHA256 `9BB9E315E9692836809857896F797F33A22BBEF24B94C7E3CF1FB4D4C56BAE1A`; o‘rnatilgan `base.apk` bilan bir xil.
- `.local/preview-launch.json` (ilova reposida) yangi PID 8495 birinchi kadrini qayd etdi: `6208ms` **Dart main boshlanganidan**. Bu butun Android cold-start vaqti emas.
- Birinchi qo‘shimcha cold restart PID 8823: `first-frame 6114ms`; ikkinchisi PID 9282: `5854ms`. Uchala holatda ham bosh sahifa CUA orqali ko‘rildi; TEST hisob qayta login qilmasdan ochildi. Android `am start` qisqa kutishi timeout qaytarganini yashirmaymiz; muvaffaqiyat keyingi marker va vizual sahifa bilan tasdiqlandi. Bu emulator/debug o‘lchovi release tezligi dalili emas.
- [Yangi o‘rnatish](.local/f01-new-install.png), [1-cold restart](.local/f01-cold-restart.png), [2-cold restart](.local/f01-cold-restart-2.png), [ilova ichidagi build/API](.local/f01-build-version.png).
- Loglar: ilova reposida `.local/f-fixed-preview-verified.log`, backendda `.local/f01-cold-restart.log`, `.local/f01-cold-restart-2.log`. Xom tizim loglari faqat lokal `.local`da; ochiq hisobotga maxfiy log mazmuni ko‘chirilmagan.

## Qo‘shimcha oqim dalillari

- TEST mijoz `998000001818`, owner `6430bf93cbcaee94aeb184e6`.
- F02 yordam `67a434546345401fca5756ce103f5e0b`, bildirishnoma `68`. Fixture lokal HTTP’da yaratildi; admin/mobil javob va yopish UI orqali bajarildi. API yaratishda 200 qaytaradi; dastlabki fixture yordamchisi xato ravishda 201 kutgan. Ikkinchi murojaat yaratilmagan, aynan muvaffaqiyatli yaratilgan obyekt ishlatildi.
- [Bildirishnomadan ochilgan suhbat](.local/f02-notice-target.png), [mobil yopilgan holat](.local/f02-support-closed.png), [adminning tarjima va yopish natijasi](.local/f03-admin-support.png). Yakuniy `resolved`, revision 4; o‘qish tasdig‘i restartdan keyin ham bir xil.
- [Eksport muvaffaqiyati](.local/f04-profile-export.png). TEST fayl emulatorda `Downloads/momiq-profile-01z5yiHLmHDasN9wFcFAbF5mFEEOK8qa.json`, lokal dalil nusxasi `.local/f04-profile-export.json`. Haqiqiy foydalanuvchi ma’lumoti yoki boshqa servisga yuborish bo‘lmadi.

## Avtomatik tekshiruvlar

- StartupGate, splash, session recovery, material locale va til: **16 pass** (8 yangi startup regressiyasi).
- Bildirishnoma lifecycle/navigation va profil eksporti: **37 pass**.
- Admin support: **20 pass**.
- **Jami 73 pass, 0 fail**. `flutter analyze --no-pub`: No issues found. `git diff --check`: xatosiz.
- Backend kodi o‘zgarmadi; butun backend suite qayta bajarildi deyilmaydi. Lokal health va F02 oqimi HTTP readback bilan tekshirildi.

## MVP chegarasi

Hozirgi tekshirilgan lokal oqimlar ishlayapti. M055 xizmatni boshlash/yakunlash va unga bog‘liq video/sharh/nizo native to‘liq sikli, tashqi SMS/MyID/Firebase/xarita, real Android/iPhone/reliz, server/Telegram, yurist/fiskal va saqlash yakuniy qabuli ochiq. Avvalgi [qolgan shartlar ro‘yxati](MVP_EXTRA_CHECKS_2026-11-19.md) o‘z kuchida. Ular bu ishda ochilmadi; ommaviy production reliziga tayyor deb belgilanmadi. Keyingi aniqlanmagan xatolar yo‘q degan da’vo qilinmaydi.
