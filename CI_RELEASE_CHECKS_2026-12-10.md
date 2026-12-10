# CI va ichki yuklama tekshiruvlari — 2026-12-10

Keyingi kod o‘zgarishlari uchun [IR16–IR17 va yangi backend/admin CI qabuli](INTERNAL_RELEASE_AUDIT_2026-12-10.md) mavjud. Quyidagi aniq SHA, mobil paketlar va yuklama artifactlari ushbu dastlabki CI bosqichiga tegishli; keyingi commitlar natijasi bilan aralashtirilmaydi.

## Aniq manbalar

Tekshiruvlar `workflow_dispatch` orqali `codex/reconcile-release-20261210` shoxida ishga tushirildi. `main` o‘zgarmadi; backend/admin deploy sharti bu shoxda yolg‘on. Provayder integratsiyalari, server konsoli va bloklangan jonli M055 ishlatilmadi.

| Loyiha | CI manba commit | Run | Holat |
| --- | --- | --- | --- |
| Backend | `155c795d82f74c9340f1f3f2b1c370827fd5d6e0` | [48612597755](https://github.com/umar200000/momiq_backend/actions/runs/48612597755) | **Success**, deploy skipped |
| Admin | `0e5baa45828daa64c652a6069601eff45e290614` | [48611138196](https://github.com/umar200000/momiq_admin/actions/runs/48611138196) | **Success**, deploy skipped |
| Ilova | `c5f5544f6c642f1e485329aa7df8d31d82bfd9c2` | [48611147551](https://github.com/umar200000/momiq_app/actions/runs/48611147551) | **Success**, test / ios-simulator / ios-startup |

## Bajarish ro‘yxati

- [x] CI01 / M109 — uchala workflow aniq remote commit tekshirilganidan keyin ishga tushirildi.
- [x] CI02 / M109 — admin CI: maxfiy ma’lumot skani, barcha JS syntax tekshiruvlari, 130 Node va 4 asset-verifier testi; deploy skipped.
- [x] CI03 / M109, M105, M130 — backend Linux CI: **560/560 test**, 0 skip, 148,470 s; sintetik HTTP yuklama, 100 parallel qabul, 2 Gunicorn worker, Nginx TLS/origin/URL/body chegaralari va 6 worker o‘limidan keyingi moliyaviy retry o‘tdi. Deploy skipped.
- [x] CI04 / M009, M107, M131 — mobil Linux job success: 22 Python vosita testi, Pub audit, analyze, 931 Flutter testi / 1 avvalgi opt-in skip, 2 izolyatsiyalangan hosted-config testi, ARM64 debug APK va aniq `c5f5544` manba manifesti. Artifact `16437935705`; `releaseReady=false`, signing/release paketi emas.
- [x] CI05 / M009, M124, M131 — unsigned iOS simulator build va aynan shu paketni yangi iPhone 16 Pro / iOS 18.6 simulatorda birinchi ishga tushirish hamda cold restart success. Har ikkala ekranda Mijozman, Enagaman va Davom etish tasdiqlandi; saqlangan rasmlar ham ko‘rildi. [Natija](performance/ios-startup-2026-12-10/result.json), [birinchi ochilish](performance/ios-startup-2026-12-10/first-launch.png), [qayta ochilish](performance/ios-startup-2026-12-10/cold-restart.png).
- [x] CI06 / M007, M099 — yangi birlashtirilgan kodda ikkita 1 000 hisob / 100 faol mijoz lokal yuklama o‘lchovi.
- [x] CI07 / M107 — CI artifactlaridagi 3 Python va 145 Pub paketining litsenziya yozuvlari tekshirildi; lock SHA256 aynan CI commitidagi Git blob bilan mos. Windows CRLF ish nusxasi Linux LF artifacti bilan noto‘g‘ri taqqoslanmadi. [Versiya va xesh dalili](performance/ci-license-evidence-2026-12-10.json). SDK/native/provider va yuridik qabul bundan alohida qoladi.

Mobil paketlarning [CI manifestlari](performance/ci-mobile-builds-2026-12-10.json) ham saqlandi. Ikkalasi `c5f5544` manbasidan, `1.0.0+1`, `net.momiq.app`; Android minSdk 26 / targetSdk 36, iOS minimum 15.0. Paketlarning SHA256 qiymatlari CI packaging bosqichidan olindi. Bu local QA konfiguratsiyali debug/unsigned paketlar; do‘konga chiqarish yoki user tekshirayotgan 8081 emulator paketini avtomatik almashtirish bajarilmadi.

iOS startup job `149396681694`, artifact `16438238211`. Yuklab olingan ekran ZIP’ining SHA256 qiymati GitHub digestiga mos: `7309d0c8132ed69a7c47508e9b7276ba62b5c30c35d68bc8d1be6876f1c434cb`. CI artifacti 7 kun saqlanadi, ikki ekran va result.json shu repoga doimiy dalil sifatida kiritildi. Sovuq macOS runnerda simulator tayyorlanishi, o‘rnatish va render kutildi; dastlabki ekran namunalari hali tayyor bo‘lmagan, keyingi namunalarda uchala belgi tasdiqlangan. Timeout yoki test chetlab o‘tilmadi. Bu startup qabuli, jismoniy iPhone tezligi yoki barcha oqimlar testi emas.

## Topilgan va tuzatilgan CI muammosi

Backendning [birinchi yurishi](https://github.com/umar200000/momiq_backend/actions/runs/48611128266) 560/560 unittest va bevosita 100 parallel bron sinovidan o‘tdi. Keyingi ikki Gunicorn workerli sinov `Could not identify the temporary TEST instance` bilan yiqildi.

Sabab: `MOMIQ_ADMIN_DIR` faqat unittest step’ida berilgan. CI adminni `admin-fixture` ichiga yuklaydi; keyingi standalone jarayon esa mavjud bo‘lmagan yonma-yon admin katalogini qidirgan. `/api/health` admin fayllari identifikatorini o‘qishda 500 qaytargan. Mahalliy alohida process tekshiruvi noto‘g‘ri yo‘lda 500, aynan mavjud admin yo‘lida 200 qaytarganini tasdiqladi.

`155c795` tuzatishi admin yo‘lini butun `test` job’iga berdi. Testlar yoki himoya shartlari o‘chirilmadi; timeoutni oshirish bilan xato yashirilmadi. Backendning butun CI’si yangi commitda qayta ishga tushirildi. Dastur logikasi o‘zgarmadi; Android/admin CI’lari asossiz qayta boshlanmadi.

Qayta yurish muvaffaqiyatli. [CI parallel bron dalili](performance/ci-booking-contention-2026-12-10.json): 1 000 hisob, 100 qabul urinishida o‘nta joy uchun **10 accepted / 90 pending**, aynan **10 komissiya va 10 qabul hodisasi**. O‘nta muvaffaqiyatli so‘rov qaytarilganda jurnal o‘zgarmadi; hamyonlar solishtirildi, foreign-key xatosi 0. Ikki worker / har birida 4 thread orqali HTTP p95 196,89 ms; bu GitHub runner loopback o‘lchovi, Momiq VPS natijasi emas.

## M007/M099 — yangi koddagi o‘lchov

Dalil: [to‘liq JSON](performance/release-load-2026-12-10.json). Backend dastur kodi `8d87b0f`; test vaqtida HEAD `34d0146`, oradagi commit faqat hisobotlar. Har bir sinov o‘z vaqtinchalik bazasi va tasodifiy loopback portida bajarildi. Har birida 100 enaga, 900 mijoz va 167 tasdiqlangan test e’loni mavjud. Sinovlar haqiqiy server yoki foydalanuvchi bazasiga ulanmaydi.

| O‘lchov | Oddiy katalog | Sana va masofa bilan katalog |
| --- | --- | --- |
| Faol mijoz | 100 | 100 |
| So‘rov | 1 400 / 1 400 | 1 400 / 1 400 |
| HTTP xato / transport yoki format xatosi | 0 / 0 | 0 / 0 |
| Umumiy vaqt | 7,20 s | 7,85 s |
| Katalog umumiy p95 | 762,79 ms | 1 454,69 ms |
| Katalog takroriy so‘rovlari p95 | 29,63 ms | 48,67 ms |
| Yangi chat ochishning dastlabki to‘lqini p95 | 3 769,32 ms | 4 005,20 ms |
| Baza integrity / foreign-key xatosi | ok / 0 | ok / 0 |

Har sinovda katalog, profil, bronlar ro‘yxati, chatlar ro‘yxati, xabarlar, chat ochish va chat yozish sinaldi; 100 chat va 200 xabar qoldi. Bron yaratilmagan/yakunlanmagan. Sintetik boshlang‘ich balanslar jurnal bilan solishtirildi.

Bu bitta kompyuterda bir vaqtning o‘zida boshlanadigan qisqa burst o‘lchovi; uzoq muddatli yuklama yoki VPS SLA tasdig‘i emas. Ayniqsa yangi chatning dastlabki yozish to‘lqini sekinroq. O‘lchov eski boshqa kompyuter/transport natijalari bilan to‘g‘ridan-to‘g‘ri tezlashish foizi sifatida taqqoslanmaydi. M007/M099 ning VPS resurslari va haqiqiy HTTP yuklamasi bo‘yicha yakuniy qabuli ochiq.

## Chegara

Faqat to‘liq tekshirilgan ichki qismlar belgilandi. M109 serverdagi deploy lock/sozlamalar qabuli, M131 haqiqiy Galaxy A52/iPhone 13 Pro Max qabuli, provayderlar va jonli bloklangan testlar o‘z-o‘zidan yopilmaydi. CI screenshot/build natijalari barcha real funksiyalar tayyor degani emas.
