# J04 — katalogdan native bron: mijoz → enaga → admin

2026-12-04, Toshkent vaqti. Lokal backend `127.0.0.1:8081`, instance `8f57107916202d25`. Android emulator `emulator-5554`, `net.momiq.app`, oxirgi J03 paketi `f871d78-local-20261203-185612`.

## Natija va bajarilgan ro‘yxat

- [x] Alohida `TEST J04 Enaga` hisobi, sun’iy profil va ikkita uy rasmi tayyorlandi. Profil standart admin ko‘rigi endpointi orqali tasdiqlandi; boshqa hisoblarning tasdig‘i o‘zgartirilmadi.
- [x] Uyda qarash e’loni, mushuk uchun kunlik 100 000 so‘m, sig‘im 3, `testOnly=true` qilib standart moderatsiya orqali katalogga chiqarildi. MyID tasdig‘i deb belgilanmadi.
- [x] Sun’iy chek bilan lokal test balansi 100 000 so‘mga to‘ldirildi. Haqiqiy bank tushumi yoki to‘lov yo‘q.
- [x] Mijoz emulatorida katalog → TEST J. → So‘rov yuborish → Test Momi mushugi → sana → izoh → yakuniy narx → yuborish bajarildi. Bron API orqali sun’iy yaratilmagan: yuborish tugmasi native ilovada bosildi.
- [x] 06.12.2026 10:00 — 07.12.2026 10:00 (Toshkent), 1 hayvon × 1 kun = 100 000 so‘m taklifi ko‘rildi. Natija: «Javob kutilmoqda».
- [x] Admin panelning Buyurtmalar ro‘yxati va tafsilotida aynan shu bron ko‘rildi: Hojakbar s. → TEST J., Test Momi, xizmat/sana/summa mos.
- [x] Emulator orqali test enaga hisobiga kirildi. Bosh sahifada «Yangi so‘rovlar: 1»; Buyurtmalar ro‘yxatida `#98f998c2`; tafsilotda mijoz, hayvon, sanalar, test izohi, 100 000 so‘m va 10% / 10 000 so‘m komissiya ko‘rindi.
- [x] Lokal HTTP tekshiruvi: 7/7 kutilgan javob. Enaga ro‘yxati/detaili va admin ro‘yxati/detailida ID/status mos; asosiy snapshot qiymatlari teng. Hayvonning umumiy ma’lumotlari teng; enaga javobida admin ko‘radigan emergency kontakt maydonlari yo‘q. Komissiya jurnali bo‘sh, balans o‘zgarmagan — so‘rov hali qabul qilinmagan.

Tekshirilgan oqimda yangi mahsulot nuqsoni topilmadi, shu sabab kod o‘zgartirish/yangi APK yig‘ish talab qilinmadi. To‘liq avtomatik suite qayta yugurtirilmadi. Oldingi J03 testlari yangi sinov sifatida qayta sanalmadi.

## Qoldirilgan test holati

- Buyurtma: `98f998c232a84992103b410f59f37188`.
- Test enaga: `4f6651c27345e807f2cf1a35`; e’lon: `4f6651c27345e807f2cf1a35:boarding`.
- Lokal test login: `+998000001204`, OTP `111111` (haqiqiy SMS integratsiyasi emas).
- Emulator enaganing shu buyurtma tafsilotida, admin panel ham shu bron tafsilotida ochiq qoldirildi.
- So‘rov `pending`. Javob muddati 04.12.2026 02:10 (Toshkent); keyinchalik muddat tugashi tabiiy. Qabul/start/video/finish amallari bosilmadi.

## Dalillar

Lokal, repoga kiritilmaydigan dalillar `.local/` ichida:

- `j04-native-listing.png`, `j04-native-quote.png`, `j04-native-created.png`.
- `j04-native-sitter-list.png`, `j04-native-sitter-detail.png`, `j04-admin-ui.txt`.
- `j04-http.json`: test fixture yaratish javoblari.
- `j04-verification-http.json`: 7 ta yakuniy HTTP tekshiruvi; `j04_verify.py`: status/ID/narx/balans assertionlari.

M055 bloklangan lifecycle testi, integratsiyalar, staging, server kirishi va boshqa keyinga qoldirilgan ishlar bajarilmadi/yopilmadi. Productionga push yoki deploy qilinmadi. J04 faqat shu lokal bron yaratish va ikki tomon/admin ko‘rinishini tasdiqlaydi; butun mahsulot xatosiz yoki production tayyor degan xulosa emas.
