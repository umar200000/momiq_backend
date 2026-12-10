# Qo‘shimcha ilova/admin tekshiruvi — 2026-12-03, H navbati

Faqat lokal TEST instance `8f57107916202d25`, API/admin `127.0.0.1:8081`, Android emulator. G01–G04 ariza tuzatishidan keyingi davom. M055 jonli xizmat sikli, integratsiyalar va keyinga qoldirilgan ishlar ochilmadi. Production push/deploy yo‘q.

## Bajarilgan ro‘yxat

| Holat | ID | Tekshiruv va natija |
| --- | --- | --- |
| [x] | H01 | Native e’lon off→on: adminda nofaol/qoralama→faol/pending. TEST moderatsiyasi approve; ilovada tasdiq ko‘rindi. Narx 50 000→65 000 native tahrir qilindi: adminda aynan shu summa va qayta pending, ilovada ham pending. |
| [x] | H02 | Profil tavsifi native tahrir qilindi: admin application pending va ilovadagi yaratish formasi yopildi. To‘liq arizada Hovli→Kvartira saqlandi. Qayta ochishda eski Hovli va bo‘sh tajriba maydoni chiqishi takrorlandi, tuzatildi. Yangi APK’da Kvartira/3 yil to‘g‘ri ko‘rindi; saqlashdan keyin admin profil va e’londagi uy turi bir xil. |
| [x] | H03 | Native enaga→mijoz→enaga rejimlari. Ism/rasm/profil saqlandi; adminda shu hisob Mijoz·Enaga bo‘ldi. Rejim almashtirish pending arizani tasdiqlamadi. Administrator TEST profilini qayta ko‘rib tasdiqladi; ilovada yangilashdan keyin e’lonlar ochildi. |
| [x] | H04 | Native arxivlash→adminda Arxivlangan filtri va sabab→native qayta yoqish. E’lon o‘chirilmagan; 65 000 so‘m va mushuk saqlandi. Qayta yoqish faqat pending berdi, avtomatik approve emas. Auditda archive va keyingi save saqlandi. |
| [x] | H05 | Bo‘sh admin status filtrida «Hozircha serverda saqlangan e’lon yo‘q» degan chalg‘ituvchi matn topildi. Endi «Qidiruv va filtrlarga mos natija yo‘q». Reload’dan keyin bo‘sh arxiv filtrida tekshirildi; Barchasi 5 e’lonni qayta ko‘rsatdi. |

**5 ta tanlangan lokal oqim yakunlandi; 3 topilma tuzatildi:** uy turi/profil–e’lon nomuvofiqligi, saqlangan tajriba yilining ko‘rinmasligi, filtrning chalg‘ituvchi bo‘sh holat matni. Bu katta production bandlari yoki barcha mumkin bo‘lgan funksiyalar xatosiz degan da’vo emas.

## H02 tuzatish tafsiloti

- Mobil ariza muharriri housing qiymatini eski ListingStore keshidan olib, serverdagi yangi profilni e’tiborsiz qoldirgan. Endi autentifikatsiyalangan oqimning manbasi account.sitterProfile; kech kelgan listing javobi yoki eski kesh uni bosib ketmaydi. Offline mock holati saqlangan.
- Tajriba `_years` modelida bor edi, ammo matn maydonining controlleriga yozilmagan. Endi ko‘rinadigan 3 yil model bilan bir xil. Kech kelgan server javobi foydalanuvchi yozib qo‘ygan qoralama yilni almashtirmaydi.
- Profil uy turi o‘zgarganda backend listing housingni ham shu tranzaksiyada moslashtiradi. Kvartira uchun boarding sig‘imi ko‘pi bilan 1; narx/hayvon/manzil saqlanadi, e’lon qayta tekshiruv talab qiladi. Qabul qilingan turar joy parvarishi bo‘lsa, mos kelmaydigan ko‘chish rad etiladi. Profilni qayta saqlash eski nomuvofiq yozuvni ham moslashtiradi; hech qanday tasdiq bermaydi.
- Eski housing bilan listing PUT 409; nomuvofiq profil/e’lon moderatsiyada yoki katalogda tasdiqlangan ko‘rinmaydi. Qo‘shimcha sinovlarda sig‘im, narx, revision va kelishuv snapshoti saqlanishi tekshirildi.

## Amaliy dalillar va yakuniy TEST holati

Hisob `+998000001203`, user `a58502d311bd34b068193ea3`; haqiqiy xizmat/tushum emas. Yakun: application approved revision 7; profile housing apartment, tajriba 3; customer+sitter rollari. `homeVisit` e’loni apartment, mushuk, 65 000 so‘m, active, moderatsiya pending; listing revision 10. Balans 0, yangi bron/to‘lov yaratilmagan. Boshqa foydalanuvchilar tasdiqlanmagan yoki o‘zgartirilmagan. Ilova enaga e’lonlari ekranida, admin aynan shu TEST e’lonida ochiq.

- [H01 mobil yangi narx](.local/h01-app-price.png), [admin yangi narx](.local/h01-admin-price.jpg).
- [H02 oldingi noto‘g‘ri Hovli](.local/h02-housing-before.png), [yangi paketda Kvartira va 3 yil](.local/h02-profile-fixed.png), [admin e’lonidagi Kvartira](.local/h02-admin-housing.jpg).
- [H03 mijoz rejimi](.local/h03-customer-mode.png), [enagaga qaytganda pending saqlanishi](.local/h03-sitter-mode.png).
- [H04 admin arxivi](.local/h04-admin-archived.jpg), [qayta yoqilganda pending](.local/h04-app-restored.png).
- [H05 bo‘sh filtrning tuzatilgan xabari](.local/h05-empty-filter.jpg).

Yangi build `f871d78-local-20261203-121410`, APK SHA256 `78BB69840FD869EA795579014D2D693734B1DD2C44473AF7FE712B88C9521888`. Install/current installed hash va COLD launch tasdiqlandi; first-frame marker 1457ms (Dart boshlanganidan, butun cold-start emas). Native UI’da yangi qiymatlar qayta tekshirildi. Backend joriy kod bilan qayta ishga tushdi, baza/instance saqlandi; local health 200. Admin assetlar reload qilindi.

## Test natijalari

- Yakuniy tegishli backend to‘plami: **74 pass, 0 xato** — `test_listing_commitments`, `test_catalog`, `test_booking_engine`, `test_sitter_applications`, `test_booking_http`; `.local/h02-backend-final.log`.
- Flutter tegishli 8 fayl: **45 pass, 0 xato**, `.local/h02-flutter-regression.log` (app repo). Analyzer: **No issues found**, `.local/h02-analyze.log`.
- Admin barcha testlari: **130 pass, 0 xato**, `.local/h05-admin-final.log` (admin repo).
- **Yakuniy tegishli tekshiruvlar jami: 249 pass.** Oldingi G navbatining 1533 soniga qo‘shib hisoblanmaydi.
- Qo‘shimcha to‘liq backend yugurishi: **529 test = 516 pass, 12 oldingi skip, 1 error**. Yagona error — xizmat tugagach uy turini faqat listingda almashtiradigan eski fixture yangi profil-moslik qoidasiga zid bo‘ldi. Fixture haqiqiy oqimga moslandi: profilni almashtirish→TEST profilni qayta tasdiqlash→listingni saqlash. So‘ng aynan shu test va 73 tegishli regressiya xatosiz o‘tdi. To‘liq to‘plam keyin yana bajarildi deb da’vo qilinmaydi. Loglar `.local/h02-backend-full.log`, `.local/h02-backend-final.log`.
- Adminning birinchi sinovida eski «natija yo‘q» matni asserti yangi sinonim bilan mos kelmadi. Yakuniy matn «Qidiruv va filtrlarga mos natija yo‘q» bo‘ldi; testlar chetlab o‘tilmadi, 130/130 qayta o‘tdi.
- Uchala repo `git diff --check` xatosiz o‘tdi; foydalanuvchining oldingi o‘zgarishlari saqlangan.

## Ochilmagan chegaralar

M055 real boshlash→video→yakunlash/sharh/nizo native sikli, haqiqiy SMS/MyID/Firebase/xarita/Xolis, jismoniy qurilmalar/signing, server/Telegram, yurist/fiskal va saqlashning tashqi qabuli bu navbatga kirmadi. Izolyatsiyalangan avtomatik testlar bularning jonli qabulini anglatmaydi. Dekorativ jonivor animatsiyasi vaqtincha ekran chetiga chiqishi kuzatildi; bu navbat dizayn animatsiyasini o‘zgartirmadi.
