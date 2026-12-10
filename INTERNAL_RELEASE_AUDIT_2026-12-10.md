# CI’dan keyingi ichki ishlar — 2026-12-10

Qamrov: M090/M092/M102 moderatsiya ruxsatlari va M090/M097 apellyatsiya dalili. Barcha amaliy so‘rovlar vaqtinchalik lokal TEST bazalarida bajarildi. Ishlayotgan 8081 bazasi, integratsiyalar, server konsoli va bloklangan jonli M055 ochilmadi.

Tekshiriladigan manbalar: backend `2dacb73d4c4a1183bcf21c4bfbec27f909709bf1`, admin `15d9ca0ed8cc705b1feefbfeeb8b68d1c9d840f5`. O‘zgarmagan ilova `c5f5544f6c642f1e485329aa7df8d31d82bfd9c2`; mobil paket qayta yig‘ilmadi, tegishli mavjud testlar bajarildi. Hammasi `codex/reconcile-release-20261210` ish shoxida; `main` va production o‘zgarmadi. Keyingi hisobot commiti dastur kodini almashtirmaydi.

## IR16 — e’lonni qayta yuborish orqali admin talabini chetlab o‘tish

- [x] Eski xatti-harakat testda qayta hosil qilindi: moderator rad etgan e’lonni enaga yana saqlasa `pending` holati paydo bo‘lib, moderatorning tasdiqlashi muvaffaqiyatli o‘tgan. Avvalgi tekshiruv faqat joriy `rejected/suspended` holatini ko‘rgan.
- [x] Endi oxirgi o‘zgarmas `listing-reject/listing-suspend` qarori administratorning keyingi tasdig‘igacha kuchda qoladi. Server `requiresAdminApproval` qiymatini o‘zi hisoblaydi; mijoz bu ruxsatni belgilamaydi. Sxema va mobil API’dagi mavjud maydonlar almashtirilmadi.
- [x] Qayta saqlash, narxni tahrirlash, pauza, arxivlash, ro‘yxatdan olib qayta qo‘shish — har biri rad va to‘xtatish qarori bilan tekshirildi. Moderatorga 403, administratorga ruxsat. Rad etilgan urinish revision, moderatsiya, audit va xabarlarni o‘zgartirmadi.
- [x] Cheklov aynan shu xizmatga tegishli: boshqa xizmatning oddiy tasdig‘i ishlaydi. Admin qayta ko‘rsatgach keyingi oddiy tahrir moderator orqali ko‘rilishi mumkin. JSON bo‘lmagan eski audit satri xato keltirmaydi.
- [x] Admin panel `pending` bo‘lib qaytgan cheklangan e’londa ham moderatorga Tasdiqlash tugmasini bermaydi; sababini tushuntiradi. Soxta submit hodisasi ham so‘rov yubormaydi. Administrator tugmasi mavjud. HTTP’da serverning o‘zi ham huquqni tekshiradi.

Dalillar: `.local/dec10-moderation-red.log` — dastlabki haqiqiy rad-gate nuqsoni; keyingi subtestlarda revision siljishi muvaffaqiyat sifatida sanalmadi. `test_catalog.py` qayta yuborish va xizmat chegarasini, `test_work_queue.py` mijoz/enaga/admin HTTP yo‘llarini, admin `test_operator_access.cjs` tugmalarni tekshiradi. Brauzer yoki yangi native paket sinovi deb ko‘rsatilmaydi.

## IR17 — apellyatsiyada asl qaror sababi saqlanishi

- [x] Eski xatti-harakat testda takrorlandi: enaga e’lonni qayta saqlagach support ko‘rigidagi avvalgi rad qarori `pending` va bo‘sh sababga aylanib ko‘ringan.
- [x] Amaldagi e’lon holati bilan oxirgi xodim qarori ajratildi. Qaror turi, sababi, vaqti va revisioni o‘zgarmas audit hodisasidan olinadi. Enaga qayta yuborishi asl rad sababini almashtirmaydi.
- [x] Eski ko‘rik versiyasi bilan murojaatni yopish 409; yangilangan kontekst bilan yopish asl sabab va audit bog‘lanishini saqlaydi. Yopish e’lonni avtomatik qayta ko‘rsatmaydi.

Dalillar: `.local/dec10-appeal-red.log`; `test_appeal_resolutions.py`, `test_support_targets.py`, `test_work_escalation.py` — 23 test o‘tdi.

## Tekshiruvlar

- [x] Tegishli katalog/operator to‘plami: 26 test o‘tdi (keyingi xizmat-chegarasi regressiyasi to‘liq to‘plamga qo‘shildi).
- [x] Admin: 131 Node testi, 4 deployed-asset testi va `node --check app.js` o‘tdi.
- [x] Backend/admin javob mosligi: 14 vaqtinchalik HTTP fixture testi + 20 Node shartnoma testi o‘tdi.
- [x] O‘zgarmagan mobil kod: listing server/store/session/UI to‘plamida 19 test o‘tdi. Dastlab ikki test fayli nomi noto‘g‘ri berilgan run tuzatildi; bu ilova xatosi yoki muvaffaqiyatli run sifatida sanalmaydi.
- [x] Backend to‘liq lokal to‘plami: 564 test, **552 pass / 12 mavjud platforma skip / 0 xato**, 393,121 s. Dalil: `.local/dec10-internal-full.log`.
- [x] Yangilangan admin `15d9ca0ed8cc705b1feefbfeeb8b68d1c9d840f5` uchun [GitHub CI 48620406226](https://github.com/umar200000/momiq_admin/actions/runs/48620406226) success, deploy skipped. Backend pin aynan shu commitga yangilandi; contractVersion 1 tekshirildi.
- [x] Backend `2dacb73` uchun [GitHub CI 48620916247](https://github.com/umar200000/momiq_backend/actions/runs/48620916247) success: **564/564 test, 0 skip**, 148,742 s; yangi admin SHA tekshiruvi, sintetik HTTP yuklama, 100 parallel bron (bevosita va 2 Gunicorn worker), Nginx TLS/origin/limit tekshiruvlari va 6 worker o‘limidan keyingi moliyaviy retry/jurnal tekshiruvi o‘tdi. Deploy skipped.

## Chegara va keyingi qabul

IR16–IR17 aniq ichki kamchiliklar; yangi M bandlari emas. M090/M092/M097/M102 haqiqiy server va egasi hisobidagi yakuniy qabulni kutadi. Master ro‘yxatdagi 85 yopiq / 54 ochiq katak (M114 waived) o‘zgarmaydi. Provayder, jismoniy qurilma, yuridik/tozalash va bloklangan qabul shartlari shu testlar bilan yopilmaydi.

Shu ko‘rikda topilgan ikki ichki nuqson tekshirilib yopildi. Keyingi yakuniy qabulning server/egasi hisobi, haqiqiy qurilma, provider yoki huquqiy qarorga bog‘liq qismlari ochilmadi. Bu barcha kelajak holatlarda xato qolmagan degani emas. Ishlayotgan lokal preview yoki emulatordagi paket avtomatik yangilanmadi; tekshirilgan manbalar GitHub ish shoxida saqlandi.
