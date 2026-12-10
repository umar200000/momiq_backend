# Oxirgi manbadan lokal ko‘rik — 2026-12-11

Bu hisobot mavjud M bandlarining lokal qismlari; yangi production bandlari emas. Integratsiyalar, jonli bloklangan M055, server konsoli, staging, signing va jismoniy hisob o‘chirish ochilmadi. Productionga deploy qilinmadi.

## Hozir bajariladigan ichki navbat

| Holat | Ichki qism | Ota band / tekshiruv chegarasi |
| --- | --- | --- |
| [x] | Mavjud lokal bazani saqlab oxirgi backend/adminni ishga tushirish | M008/M100/M111: lokal schema va yaxlitlik; haqiqiy server migratsiyasi emas |
| [x] | Oxirgi mobil manbadan yangi APK yig‘ish, o‘rnatish va ekranda tekshirish | M009/M131: Android emulator; haqiqiy Android/iPhone qabuli emas |
| [x] | Ilovadagi mavjud buyurtmani admin javobiga solishtirish | M102/M128: ikki mavjud buyurtma; yangi bron va to‘liq xizmat sikli emas |
| [x] | Mijoz navigatsiyasi, chat, profil, hayvon va katalogni ko‘rish | M001/M123/M124: pastda aniq ko‘rilgan ekranlar; barcha tugmalar sinovi emas |
| [x] | Joriy backenddagi yangi moderatsiya javobi va panel fayllari mosligini tasdiqlash | M090/M092/M109: 6 e’lon javobi va 12 served asset; native enaga qayta yuborishi bu yurishda bajarilmadi |

Katalogdan bosh sahifaga qaytishda IR18 nuqsoni topildi; tuzatish va yakuniy dalil quyida. Keyingi ochilishi mumkin bo‘lgan ichki qism — enaga/adminning oxirgi moderatsiya tuzatishini UI orqali ko‘rish va uch xizmatning qolgan lokal ekranlarini izolyatsiyalangan test ma’lumoti bilan tekshirish. Tashqi qabul shartlari bu navbatga yashirincha qo‘shilmaydi.

## Dastlabki ko‘rik manbalari va lokal muhit

- Backend: `4c74281d5728f530c8fe6043417e8ab0af402beb` (oldingi tekshirilgan dastur kodi `2dacb73`; keyingi commit hujjatlar).
- Admin: `15d9ca0ed8cc705b1feefbfeeb8b68d1c9d840f5`; backend pin aynan shu commit.
- Ilova: `c5f5544f6c642f1e485329aa7df8d31d82bfd9c2`.
- Lokal backend `http://127.0.0.1:8081`, instance `8f57107916202d25`, mode `local`. `/api/health` va `/api/ready` muvaffaqiyatli. Admin login sahifasi in-app brauzerda ochildi.
- `verify_deployed_assets.py --origin http://127.0.0.1:8081`: **12/12 fayl** checkout bilan baytma-bayt mos. Asset version `2415c8dbd1242ff4`.
- Oldingi `.local/mvp-catalog-20261111` bazasi qayta ishlatildi, yangi seed yoki tozalash bajarilmadi. Ishga tushirishdan oldin/keyin `quick_check=ok`, schema **31**, foydalanuvchilar **10**, buyurtmalar **9**, wallet yozuvlari **18**, topup **4**, audit **4426** bir xil. Bu taqqoslash UI/admin kirishidan oldin: keyingi odatiy kirish/ko‘rish auditi o‘sishi kutiladi.
- Mahalliy development checkout `releaseSha=null` qaytaradi. Production deploy smoke’iga commit berilgan dastlabki urinish shuning uchun o‘tmadi; bu dastur xatosi sifatida sanalmadi. Soxta `.release-sha` yaratilmasdan lokal ready, manba pin va haqiqiy served fayllar bilan tekshirildi.

## Dastlabki APK va ko‘rilgan ekranlar

`tool/start-preview.ps1 -Port 8081 -Device emulator-5554` oxirgi ish nusxasidan qayta yig‘di, o‘rnatilgan paket xeshini tekshirdi:

- Build ID: `c5f5544-local-20261210-190743` (IDdagi sana UTC; foydalanuvchi sanasi Toshkentda 11-dekabr).
- Source tree SHA256: `147eed44837a7a77cb7e49c022a578d903c5694b4c49aa1db090322fbe592da8`.
- APK SHA256: `52C7DFFEE2BE59854E733745F88CB6FC42CB601CC135EB971D0677226C022CDB`.
- Gradle build 175,2 s, install muvaffaqiyatli; `first-frame 3298ms`. Android `am start -W` timeout qaytargani yakuniy muvaffaqiyat deb olinmadi: keyin Flutter frame va native ekran alohida tasdiqlandi.
- Pixel_7_Pro saqlangan ma’lumot bilan ochildi. Emulator boot paytidagi Android System UI kutish oynasida Wait tanlandi; keyin tizim tiklandi. Bu Momiq crashi deb belgilanmadi. Shrift `1.0`.

Native UI’da amalda ko‘rildi:

1. Saqlangan mijoz sessiyasi bilan bosh sahifa, uch xizmat kartasi, tavsiya qilingan test enaga.
2. Buyurtmalar ro‘yxati; `98f998c2…` muddati tugagan buyurtmaning tafsiloti, 1 kun, 100 000 UZS va holat tarixi; orqaga qaytish.
3. Chatlar ro‘yxati va `TEST A.` bilan oldingi test xabari; orqaga qaytish. Yangi xabar yuborilmadi.
4. Mijoz profili va `Mening hayvonlarim`dagi Test Momi mushugi; orqaga qaytish. Tahrirlash/arxivlash bajarilmadi. Profilning remote buyurtma soni kodi `—` ko‘rsatadi; bu sonning hisoblanishi tekshirildi deb da’vo qilinmaydi.
5. Katalogda Toshkent shahri/viloyati matni; Enaga uyida qarashda `TEST J.` va ikkita test uy rasmi. Uyga kelish va Shaxsiy enaga filtrlari tanlanib bo‘sh natija matni ko‘rildi. Bu ikki xizmatning to‘liq bron sikli sifatida sanalmaydi.

Momiq PID logida shu yurish paytida `FATAL EXCEPTION`, `Unhandled Exception`, `RenderFlex`, `EXCEPTION CAUGHT` mosligi topilmadi. Bu barcha ekran yoki barcha holatlar xatosiz degan kafolat emas.

## Admin API bilan solishtirish

Mavjud lokal admin credentiali fayldan o‘qildi; parol/token hisobotga chiqarilmadi. Alohida vaqtinchalik sessiya bilan login → o‘qish → o‘z sessiyasidan logout bajarildi.

- Admin ro‘yxati **9 buyurtma** qaytardi.
- Native ro‘yxatda ko‘rilgan `98f998c2…` = `expired`, `2cb0db6b…` = `cancelled`.
- Ikkalasi `boarding`, **100 000 UZS**, vaqtlar native UTC+5 ko‘rinishiga mos; admin detail `readOnly=true`. Narx API’da `10000000` minor birlik.
- **6 e’lon** javobida yangi `moderation.requiresAdminApproval` haqiqiy boolean sifatida mavjud.
- Bu admin API tekshiruvi; brauzerda admin buyurtma tafsilotini bosib ko‘rish deb ko‘rsatilmaydi. Tasdiqlash/rad/komissiya/qaytarish/bron holatini o‘zgartirish bajarilmadi.

Mahalliy dalillar: backend `.local/dec11-preview-before.json`, `.local/dec11-preview-after.json`, `.local/dec11-admin-read-check.json`; mobil `.local/preview-apk.json`, `.local/preview-launch.json`, `.local/dec11-preview-install.log`. Native ekranlar chatdagi computer-use natijalarida ko‘rildi.

## IR18 — katalog filtri bosh sahifa tavsiyalariga o‘tib qolishi

M001/M123/M124 ichidagi aniq topilgan ichki nuqson; yangi ota band emas.

- [x] Native yurishda avval bosh sahifada TEST J. borligi ko‘rildi. Katalogda Shaxsiy enaga filtri bo‘sh natija qaytargach, bosh sahifaga qaytilganda mavjud enaga o‘rniga «Hozircha xizmatga tayyor enagalar yo‘q» chiqdi.
- [x] Katalog va bosh sahifa bir `CustomerStore` ishlatadi. Oddiy katalog ham, Saqlangan enagalar ham shu store’ning feed/filtr/paginatsiyasini o‘zgartiradi. Qaytishda umumiy katalog qayta olinmagan.
- [x] Ikki regressiya dastlab shu sabab yiqildi: xizmat va saqlangan katalogdan qaytilganda oldingi umumiy ro‘yxat o‘rniga bo‘sh ro‘yxat qoldi. Dastlabki test fixture’dagi off-screen tap ogohlantirishlari tuzatildi; ular mahsulot nuqsonining isboti sifatida sanalmadi. Haqiqiy red dalil: `.local/dec11-catalog-return-red-fixed-fixture.log`.
- [x] `CustomerHomePage._open` katalog yopilishini kutadi va faqat o‘z sahifasi/sessiyasi faol bo‘lsa odatiy loading/error oqimi bilan umumiy feedni qayta yuklaydi. Internet xatosi filtrlangan bo‘sh natija sifatida ko‘rsatilmaydi; qayta urinish mavjud.
- [x] 5 yangi test: xizmatdan qaytish, saqlanganlardan qaytish, kech kelgan filtrlangan javob, qaytishdagi internet xatosi, sessiya tugagach eski hisobni yuklamaslik. Home lifecycle/location/design bilan **40/40 test pass**. Analyzer unused test importi olib tashlangach **No issues found**. `.local/dec11-catalog-return-tests.log`, `.local/dec11-catalog-analyze.log`.
- [x] Tuzatilgan paketda bosh sahifa TEST J. → Shaxsiy enaga bo‘sh katalogi → orqaga → TEST J. qayta ko‘rinishi native UI’da tasdiqlandi.
- [x] Profil → Saqlangan enagalar bo‘sh natijasi → orqaga → Bosh sahifa yo‘lida ham TEST J. qayta ko‘rindi. Hech bir enaga saqlanganlardan qo‘shilmadi/olib tashlanmadi.
- [x] Yangi hosted Android/test job `149441839993` success: **936 test pass / 1 mavjud skip**, 22 build vositasi testi, 2 izolyatsiyalangan hosted transport testi, analyzer toza va ARM64 APK artifacti muvaffaqiyatli. Natija aynan `97ba391` kodiga tegishli.
- [x] Shu commitning iOS simulator build jobi `149441839704` success, unsigned artifact `16445989234` yaratildi. iOS startup jobi `149450775264` ham success: yangi iPhone 16 Pro / iOS 18.6 simulatorda `first-launch` va `cold-restart` rol tanlash ekranigacha tekshirildi. Dastlabki kadrlar hali tayyor emas edi, script o‘sha ishlayotgan ilovani kutib yakuniy uch rol matnini aniqladi; bo‘sh kadr muvaffaqiyat deb olinmadi. Bu iOS’dagi bron oqimining native qabuli emas.

Mobil kod `97ba391cd3e3aee9b978621eb22d9d99c42f8be9` bilan `codex/reconcile-release-20261210` ish shoxiga push qilindi. [Flutter CI 48627417710](https://github.com/umar200000/momiq_app/actions/runs/48627417710) **completed / success**, uchala job muvaffaqiyatli. Bu main merge yoki production deploy emas. Yuqoridagi `c5f5544` paket boshlang‘ich ko‘rik dalili; emulatorga quyidagi tuzatishli `97ba391` paket o‘rnatildi va native tekshirildi.

Tuzatishli paket: `97ba391-local-20261210-192341`, APK SHA256 `C267F9D6579C9BBE4A05A4476F3E3B8D5869AA6FDCFE656FAB6AD21AA3A2B9A0`, source tree `a47632ac7eb7f408c53ed1c0c8e9f1d398c366ab20a5e82d8efc1ce01ba4b34f`. Build 96,5 s, o‘rnatilgan xesh mos; Android cold launch `Status: ok`, Flutter first-frame 2191 ms. Dastlabki o‘rnatish urinishi emulator jarayoni yo‘qligida to‘xtadi; eski APK o‘rnatilmadi. Emulator ma’lumotlari saqlanib qayta ochildi, yangi build keyin bajarildi. System UI boot kutish oynasi Wait bilan tiklandi. Ushbu hodisaning ildiz sababi tasdiqlanmagan, Momiq crashi deb yozilmadi. Dalil: mobil `.local/dec11-catalog-fixed-install.log` va yangilangan preview manifestlari.

Native tekshiruvdan keyin baza qayta o‘qildi: schema 31, quick_check ok; users 10 / bookings 9 / wallet_entries 18 / topup_requests 4 saqlangan. Audit 4437 bo‘ldi — bu yurishdagi admin kirish/ko‘rish/chiqish hodisalari yozildi. Yakuniy dalil `.local/dec11-preview-final.json`. Oxirgi native kadrda bosh sahifa va TEST J. ko‘rindi, font 1.0. Keyin CI kutilayotganda emulator jarayoni yana topilmadi: adb qurilma yo‘qligini qaytardi, emulator/qemu process ro‘yxati bo‘sh. Loglarda va so‘nggi Windows Application Error/WER ko‘rigida aniq sabab topilmadi; foydalanuvchi yopganmi yoki host to‘xtatganmi tasdiqlanmagan. Bu Momiq crashi isboti emas; emulatordagi ikki muvaffaqiyatli oqimni bekor qilmaydi, ammo oynani hozir ochiq deb da’vo qilinmaydi. Backend va admin alohida ishlashda.

**Hisob o‘zgarmadi:** masterda 139 M band, 85 yopiq / 54 ochiq katak; 53 tasi bajarish/yakuniy qabulni kutadi, M114 waived. Yuqoridagi lokal qadamlar 53 taga qo‘shiladigan yangi M bandlari emas va ota bandlarni to‘liq yopmaydi.
