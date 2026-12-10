# I navbati — sessiya va hisobni bloklash auditi

2026-12-03, Asia/Tashkent. Faqat mavjud lokal TEST muhiti: `127.0.0.1:8081`, instance `8f57107916202d25`. Android emulator va admin panel amalda ishlatildi. M055, tashqi integratsiyalar, staging, production va keyinga qoldirilgan ishlar ochilmadi.

## Tekshirilgan oqimlar

| Holat | ID | Tekshiruv | Natija |
| --- | --- | --- | --- |
| [x] | I01 | Ilovadan barcha qurilmalardan chiqish | Native tugma kirish ekraniga qaytardi. Shu TEST hisobining alohida ikkinchi sessiyasi oldin `/me` 200, keyin 401 qaytardi. Yangi OTP orqali profil qayta ochildi. |
| [x] | I02 | Admin hisobni bloklashi → ishlayotgan ilovaning sessiyasi → blokni ochish → yangi kirish | Dastlab nuqson takrorlandi, kod tuzatildi, yangi APKda qayta tekshirildi. Admin bloklagach bosh sahifani yangilash kirish ekraniga qaytardi. Bloklangan paytdagi yangi login HTTP 403; eski sessiya blok paytida ham, blok ochilgach ham 401. Blok ochilgach native OTP orqali ayni profil qayta ochildi. |

Qo‘shimcha admin filtri: blok paytida «Bloklangan» ro‘yxatida aynan TEST hisob va 1 ta natija ko‘rindi; blok ochilgach 0 bo‘ldi. Yakunda «Barchasi» tiklandi, 6 ta faol enaga va 0 ta bloklangan hisob ko‘rindi. Enaga arizasi tasdig‘i hisob blokidan alohida saqlanadi.

## I02 topilmasi va tuzatish

Avval server sessiyani to‘g‘ri bekor qilgan, ammo ishlayotgan ilova HTTP 401’ni umumiy yuklash xatosi sifatida qabul qilib, eski bosh sahifa va keshlangan ma’lumotni ko‘rsatishda davom etgan. Faqat ilovani qayta ochishdagi tekshiruv sessiyani tozalagan.

`CustomerApi` endi joriy sessiyaning 401 javobida, shuningdek `/me` hisob tekshiruvidagi 403 javobida mahalliy sessiyani tozalaydi va ilovaning asosiy navigatsiyasiga xabar beradi. Navigatsiya ochiq ichki sahifalarni ham chiqarib, kirish ekranini ochadi; eski himoyalangan sahifaga «orqaga» bilan qaytib bo‘lmaydi. Tozalash mavjud logout siyosatidan foydalanadi: qurilmadagi sessiya, kesh va yuborilmagan qoralamalar o‘chadi, serverdagi hisob va buyurtmalar saqlanadi.

Oddiy resursga ruxsat yo‘qligi (403), server bandligi (429/503), boshqa hisobdan kechikib qaytgan javob yangi faol loginni tozalamaydi. Startup oqimi transport allaqachon bekor qilgan ayni sessiyani keraksiz tiklash ekraniga yubormaydi.

Bu push orqali darhol chiqarish emas: server yangi so‘rovlarni darhol rad etadi, ilova navbatdagi autentifikatsiyalangan so‘rovda rad javobini olishi bilan kirish ekraniga qaytadi. Jonli sinovda shu so‘rov bosh sahifadagi yangilash tugmasi bilan yuborildi.

## Tekshiruv dalillari

- **54 Flutter testi o‘tdi**, 0 xato: `live_session_revocation_test`, `session_lifecycle_test`, `session_async_boundary_test`, `session_recovery_test`, `customer_api_redirect_test`, `login_session_races_test`, `startup_gate_test`. Shundan 7 tasi yangi regressiya; malformed 401/403 javobi, resurs 403/429/503, boshqa hisobga kechikkan 401 va ichki navigatsiya steki qamralgan. Log: ilova `.local/i02-session-tests.log`.
- **19 backend testi o‘tdi**, 0 xato: admin block/unblock, `test_inflight_auth`, `test_session_maintenance`. Log: backend `.local/i02-backend-tests.log`.
- `flutter analyze`: **No issues found**; ilova `.local/i02-analyze.log`.
- Jami shu navbatning yakuniy tegishli testlari: **73 pass**. To‘liq uch repo suite bu navbatda qayta yugurtirilmadi; oldingi suite sonlari bu hisobga qo‘shilmadi. Dastlab yangi testdagi Flutter HTTP stub va navigatsiya frame kutishi moslashtirildi; yakuniy qayta sinov o‘tdi.
- Yangi APK: `f871d78-local-20261203-130110`, SHA256 `E83E49240B26719FE9538044EB9B2B4E9F7BF3A5D630F310AB300B9A6981812A`. Build, install va qurilmadagi hash mosligi `tool/start-preview.ps1` bilan tekshirildi. Cold start `Status: ok`, Flutter birinchi frame 1613 ms; keyin native ekranlar vizual tekshirildi. Manifest: ilova `.local/preview-launch.json`.
- Build muvaffaqiyatli. Mavjud `cryptography_flutter`/`yandex_maps_mapkit` Kotlin plaginlarining kelajakdagi Flutter versiyasi haqidagi ogohlantirishi qolgan; bu navbatda dependency yangilanmadi.

| Dalil | Fayl |
| --- | --- |
| Native barcha qurilmalardan chiqish | `.local/i01-native-logout.png` |
| Ikkinchi sessiyaning 200 → 401 tekshiruvi | `.local/i01-logout-proof.json` |
| I02 tuzatishdan oldingi eski sahifa/xato | `.local/i02-native-blocked.png` |
| Yangi paketda rad javobidan keyingi kirish ekrani | `.local/i02-native-fixed.png` |
| Admin bloklangan hisob filtri | `.local/i02-admin-blocked.jpg` |
| 401/403 va unblock’dan keyingi eski token 401 | `.local/i02-block-proof.json` |
| Native qayta kirish va tiklangan admin holati | `.local/i02-native-restored.png`, `.local/i02-admin-restored.jpg` |

## Yakuniy muhit

TEST hisob `+998000001203` (`a58502d311bd34b068193ea3`) **blokdan chiqarilgan**, emulator shu hisobga yangi sessiyada kirgan. Admin egasi sessiyasi ochiq. Test sabablari auditda qoldirildi. Profil, rasmlar, 3 yil tajriba, Kvartira, tasdiqlangan ariza va 65 000 UZS lik ko‘rib chiqilayotgan e’lon saqlandi. Hamyon, bronlar va boshqa foydalanuvchilar o‘zgartirilmadi.

Bu ikki oqimning tekshiruvi va bitta nuqsonning yopilishi. Barcha funksiyalar xatosiz yoki mahsulot productionga tayyor degan xulosa emas. Katta production bandlari kamaytirilmadi; bloklangan va keyinga qoldirilgan qabul shartlari o‘z holatida.
