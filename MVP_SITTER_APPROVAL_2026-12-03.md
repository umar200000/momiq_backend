# Enaga arizasini tasdiqlash — 2026-12-03

Foydalanuvchi topgan nuqson: profil yuborgan enaga admin barcha ma’lumot va rasmlarni ko‘rib tasdiqlamasdan e’lon yaratishi mumkin edi. Enaga profili, foydalanuvchini bloklash va e’lon moderatsiyasi mavjud edi, lekin enaga arizasining alohida, server majburlaydigan tasdig‘i yo‘q edi.

## Tekshirilgan ishlar

- [x] **G01 — Serverdagi majburiy tasdiq.** Migration 31: alohida ariza holati, revision va ko‘rib chiqilgan profil xeshi. Tasdiqsiz faol/nofaol e’lon yaratish HTTP 403. Soxta client approval qabul qilinmaydi. Eski profillar avtomatik tasdiqlanmaydi. Profil/rasm o‘zgarsa qayta pending; eskirgan admin qarori 409. Katalog ham hozirgi tasdiqni tekshiradi. Qaror va audit bitta tranzaksiyada.
- [x] **G02 — Admin arizasi va rad etish.** Enagalar bo‘limida ariza filtri va holat. Server qayta ishga tushgach pending filtri 5 eski arizani, approved filtri faqat TEST G01 ni ko‘rsatishi ham brauzerda tekshirildi. Ism/familiya, telefon, tajriba, tavsif, uy turi, profil rasmi va barcha uy rasmlari ko‘rinadi. Administrator ko‘rib chiqqanini belgilab, sabab bilan tasdiqlaydi yoki rad etadi. Support/finance/moderation rollari enaga tasdig‘ini bera olmaydi. TEST hisob adminda rad etildi; yangi Android paketda aynan shu sabab ko‘rindi va e’lon yaratish ochilmadi.
- [x] **G03 — Ilova, qayta yuborish va tasdiqdan keyingi e’lon.** Pending/rejected holatda xizmat yaratish formalari o‘rniga tushuntirish, profilni tahrirlash va yangilash ko‘rinadi. Rad etilgan ariza ilovadan qayta yuborildi: faqat pending bo‘ldi. Admin tasdiqlagach, ilovada yangilash bilan uchala xizmat yaratish ochildi. Uyga tashrif uchun mushuk/50 000 so‘m e’lon aynan Android ekranidan yaratildi, adminda shu hisob/narx/xizmat bilan ko‘rindi. E’lonning alohida moderatsiyasi pending bo‘lib qoldi.
- [x] **G04 — Yakuniy umumiy regressiya va lokal ishga tushirish.** Backend: 527 testdan **515 pass, 12 oldingi skip**, 0 xato (279.333 soniya). Flutter: **888 pass, 1 oldingi skip**; admin: **130 pass**. Jami **1533 pass, 13 skip, 0 xato**. Backend oxirgi kod bilan qayta ishga tushirildi; mavjud instance saqlandi, ready/schema 31 tekshirildi. Yangilangan admin filtrlari qayta ishlayotgan serverda ham amalda tekshirildi. G01–G04 to‘liq yopildi.

## Muhit va UI dalillari

Faqat lokal: `http://127.0.0.1:8081`, instance `8f57107916202d25`, mavjud `.local/mvp-catalog-20261111` bazasi saqlandi. Oxirgi kod bilan server qayta ishga tushirildi; ready HTTP 200, schema 31. Admin panel va emulator ishlashda qoldi.

O‘rnatilgan Android build: `f871d78-local-20261203-114547`; SHA256 `5480D5C9D3D007228405BDB057821DC21787EA8D25B21E8A996266CF08AB845D`. `.local/preview-launch.json` (app repo) o‘rnatish, COLD launch va birinchi Flutter frame natijasini saqlaydi.

Izolyatsiyalangan UI TEST hisobi: `+998000001203`, user `a58502d311bd34b068193ea3`. Rangli sun’iy rasmlar ishlatildi; haqiqiy xizmat yoki tushum emas. Yakun: ariza approved, revision 4; audit ketma-ketligi reject → resubmit → approve. `homeVisit` e’loni pending. Shu test davomida real bron yoki balans to‘ldirish qilinmadi. Oldingi foydalanuvchi profillari o‘zgartirilmadi yoki avtomatik tasdiqlanmadi.

- [Admin rad etishi](.local/g01-admin-rejected.jpg)
- [Ilovada rad etish sababi](.local/g02-app-rejected.png)
- [Qayta yuborilgandan keyingi kutish](.local/g02-app-pending.png)
- [Tasdiqdan keyingi xizmatlar](.local/g03-app-approved.png)
- [Ilovadan yaratilgan e’lon](.local/g03-app-listing-created.png)
- [Adminda aynan shu e’lon](.local/g03-admin-listing.jpg)
- [Adminning yakuniy to‘liq ariza ko‘rinishi](.local/g04-admin-final.jpg)

## Avtomatik tekshiruv va moslashtirishlar

- Flutter: **888 pass, 1 oldingi skip**, 0 xato; `.local/sitter-app-full.log` (app repo). Analyzer: **No issues found**. Pending/rejected/draft/missing status, refresh, resubmit, session almashtirish va serverga ulanib bo‘lmaganda ruxsat bermaslik tekshirildi.
- Admin: **130 pass, 0 xato**; `.local/sitter-admin-all.log` (admin repo). Barcha 4 rasm, sabab/ko‘rib chiqish talabi, stale 409 va noto‘g‘ri server receipt tekshirildi.
- Backend to‘liq regressiya: **515 pass, 12 oldingi skip, 0 xato**; `.local/sitter-backend-final.log`.
- Backend tegishli 88 regressiya: **88 pass, 0 xato**, `.local/sitter-backend-affected.log`. HTTP ariza testlari avvalgi 73-test to‘plamida ham o‘tdi.
- Dastlab to‘liq backend regressiyasida eski TEST enagalar tasdiqsiz bo‘lgani uchun bog‘liq testlar yiqildi. Synthetic seed/load va test fixture’lari alohida TEST profil qarori bilan yangi qoidaga moslashtirildi; mahsulotdagi tekshiruv chetlab o‘tilmadi. Migration kutilgan schema 31 ga yangilandi. Admin `index.html` build identifikatori serverda almashtirilishi smoke tekshiruvida ham aynan hisoblanadigan qilindi; eski/noto‘g‘ri assetni rad etish talabi saqlandi.
- Uchala repoda `git diff --check` xatosiz.

## Chegara

Bu lokal enaga arizasi nuqsonining tuzatilishi. MyID tasdig‘i emas; SMS, Telegram, server konsoli, staging, signing va oldin bloklangan M055 jonli sinoviga tegilmadi. Izolyatsiyalangan avtomatik testlar bu bloklangan real UI oqimining qabulini anglatmaydi. Productionga push/deploy qilinmadi. Barcha mahsulot funksiyalari xatosiz yoki productionga tayyor degan xulosa chiqarilmadi.
