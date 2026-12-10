# Ichki reliz tayyorgarligi — 2026-12-08

Doira: RELEASE_SEQUENCE bosqichlari 1–3 ning tashqi provaydersiz tekshiriladigan qismlari. Integratsiyalar, M055 jonli sinovi, staging, signing, haqiqiy ma’lumotlarni o‘chirish va server konsoli ishlatilmadi. Oldingi ish nusxalari saqlandi.

## Tekshirilib bajarilgan qismlar

- [x] **IR01 / M109–M110 — sahifa talab qilgan admin fayli yo‘qligini deploy tekshiruvi aniqlamasdi.** `view_state.js` yangi sahifada bor, eski qat’iy ASSETS ro‘yxatida yo‘q edi. Oldingi kodda ikkita yangi regressiya muvaffaqiyatsiz chiqdi: kandidat papkada fayl yo‘q va HTTP 404 bo‘lsa ham tekshiruv o‘tardi. Endi kandidat `index.html` va xizmat qilinayotgan HTML’dagi script/stylesheet manbalari ham tekshiriladi. Eski majburiy fayllar ro‘yxati saqlangan, eski pinning sahifasida yo‘q yangi dependency majburan talab qilinmaydi. Tashqi URL, traversal, query va noto‘g‘ri yo‘l rad etiladi. Qo‘shimcha skriptning HTTP 200 bilan eski bayt qaytarishi ham rad etilishi tekshirildi.
- [x] **IR02 / M109–M110 — admin CI to‘g‘ri renderlangan HTML’ni xato deb baholashi mumkin edi.** Server `__ADMIN_BUILD__`ni barcha HTML/JS/CSS baytlaridan hisoblangan versiyaga almashtiradi; eski CI xom `index.html` bilan `cmp` qilardi va faqat uch faylni ko‘rardi. Endi `verify_deployed_assets.py` serverning versiya almashtirishini hisobga olib, barcha statik fayllarni taqqoslaydi. Redirect kuzatilmaydi, kam/ortiqcha/eski baytlar xato. CI test bosqichiga verifier regressiyalari qo‘shildi.
- [x] **IR03 / M109/M125 — versiya va dalillar inventari.** Backend HEAD `5a6abe08fc5f0f6d022bf1badc69ee3d6a46063c`, admin HEAD va backend admin pin `1cd73507c2d0a936ba093a0353d76777c2c50003`, mobil HEAD `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c`. Uchala repoda commit qilinmagan ishlar bor. Pin HEADga mos, ammo lokal yangi admin o‘zgarishlarini qamramaydi. Relizdan oldin sinovdan o‘tgan ish nusxalarini commit/artefaktga mahkamlab, juft pinni yangilash zarur. Ushbu inventar build yoki deploy tugadi degani emas.
- [x] **IR04 / M090/M102/M124 — 12 admin yozish amalining hozirgi backend javoblariga mosligi.** Mavjud allowlistli vosita 14 vaqtinchalik HTTP testidan 53 javobni oldi, admin 20/20 tekshiruv bilan qabul qildi. Profil bloklash, legacy xabar, e’lon/sharh/chat moderatsiyasi, QR/komissiya, tushum/tuzatish, nizo/istisno va navbat/escalation qamralgan. Yangi nuqson topilmadi; eski K01–K12 yangi production bandlari sifatida qayta sanalmadi.
- [x] **IR05 / M097/M104/M105/M108 — saqlash va uzilishdan tiklanishning lokal qismi.** 25 test: ikki kalendar yil, vaqt chegaralari, ochiq majburiyatlar, o‘zgarmas audit, faqat admin o‘qishi, audit yozilmasa javobni bermaslik, disk kamligida chek/video retry, qisman fayllar va sessiya tozalash. Faqat vaqtinchalik bazalar/fayllar; joriy foydalanuvchi ma’lumotlari o‘chirilmadi. Yangi nuqson yo‘q.
- [x] README holati moslashtirildi: backend schema 31; egasi rad etgan MFA, object storage/CDN va operatsion backup endi kutilayotgan integratsiya sifatida ko‘rsatilmaydi. Admin verifier ishlatish ko‘rsatmasi qo‘shildi.

IR raqamlari shu auditning bajarilgan kichik qismlari, yangi M production bandlari emas. Ota bandlar hali yakuniy server/qurilma/huquqiy qabulni kutadi.

## Davomi — IR06–IR08

- [x] **IR06 / M109/M125 — preview paketining manba nusxasi.** APK hashiga qo‘shimcha ravishda to‘liq commit va buildga kiradigan tracked/untracked fayllarning SHA-256 yig‘indisi yoziladi. Lokal maps override ham hisoblanadi, fayl mazmuni/maxfiy qiymatlar eksport qilinmaydi. Build paytida kod yoki generatsiya qilingan config o‘zgarsa yangi manifest yozilmaydi. O‘rnatish oldidan manba qayta tekshiriladi; identifikatorsiz eski manifest qabul qilinmaydi. Bu SDK/cache to‘liq reproducible build sertifikati emas. 6 yangi regressiya haqiqiy PowerShell/Git vaqtinchalik nusxalarida o‘tdi; Flutter va health bu testlarda soxta, APK yig‘ildi/o‘rnatildi degani emas. Build vositalarining jami 22 testi o‘tdi.
- [x] **IR07 / M123/M124 — katta shriftli sana/vaqt kiritish.** 320×640 ekranda eski vaqt inputining Ahem test shriftida 2× da 35 px, haqiqiy Quicksand 3× da 115 px pastga overflowi qayta hosil qilindi. Birinchi oddiy scroll tuzatishi yetarli bo‘lmagani qayd etildi. Endi katta shrift uchun tabiiy balandlikdagi, klaviatura ustida aylantiriladigan soat/daqiqa formasi ishlaydi; 0–23/0–59 tekshiruvlari, yarim tun va bekor qilish sinovdan o‘tdi. Sana oynasi ham 3× da sig‘masdi; lokal format va sana chegaralarini saqlovchi kiritish formasi qo‘shildi. Oddiy shriftda odatiy kalendar/soat saqlanadi. Shrift kichraytirilmadi.
- [x] **IR08 / M123/M124 — tuzatishning qo‘shni ekranlari.** Bron, katalog sanalari, chek to‘langan vaqti va enaga ish jadvali yangi katta-shrift oynalariga ulandi. Katalog 2×/3× bilan o‘zbekcha, inglizcha va ruscha; chek qoralamasida 08:15 saqlanishi; jadval API so‘rovida 495 daqiqa yozilishi tekshirildi. Hisobdan chiqish/route almashish, bron retry/qoralama va vaqtinchalik care/video widget regressiyalari bilan **193/193 test pass**. Bu sintetik widget/API sinovlari, yangi native bron yoki M055 jonli lifecycle emas. Eski calendar recovery testidagi offscreen tap kutishi to‘g‘rilandi: scroll tugagach haqiqiy tugma bosiladi.

Dalillar mobil repo ichida: `.local/dec08-build-tools.log` (22), `.local/dec08-stock-realfont.log` (oldingi 3× xato), `.local/dec08-picker-regressions.log` (193 pass), `.local/dec08-localized-pickers.log` (37 pass, 193 ning tarkibida). Oraliq muvaffaqiyatsiz loglar yakuniy muvaffaqiyat sifatida sanalmaydi.

`flutter analyze --no-pub`: **No issues found**, `.local/dec08-flutter-analyze.log`. O‘zgargan Dart fayllari formatlandi; backend va mobil `git diff --check` o‘tdi (Windows LF/CRLF eslatmalari xato emas).

## Dalillar

| Tekshiruv | Natija | Dalil |
| --- | --- | --- |
| Release-pair, deploy smoke va health | 23 pass; keyin qo‘shilgan stale extra-script testi 1/1 pass | `.local/dec08-release-health-tests.log`, `.local/dec08-extra-script-test.log` |
| Admin verifier | 4/4 pass | `test_deployed_assets.py` lokal run |
| Admin JavaScript suite | 130/130 pass, 0 skip | admin `.local/dec08-admin-tests.log` |
| Haqiqiy kodlar bilan vaqtinchalik lokal HTTP | 12/12 admin HTML/JS/CSS mos; baza o‘zgarmagan | `.local/dec08-served-assets.json` |
| 12 yozish amali | 14 backend test + 53 javob + 20 Node tekshiruvi pass | `.local/dec08-write-contract.log` |
| Retention/storage/session | 25/25 pass | `.local/dec08-data-resilience.log` |
| Lokal APK | Diskdagi fayl SHA256 preview manifestiga mos | `.local/dec08-version-inventory.json` |

Sinovlar sonlari turli qatlamlarda va ba’zilari qayta ishlatilgan; jami noyob mahsulot funksiyalari sifatida qo‘shib sanalmaydi. JavaScript sintaksisi va o‘zgargan fayllarning diff whitespace tekshiruvlari IR01–IR05 da o‘tdi. IR01–IR05 da Flutter kodi o‘zgarmagan; davomidagi IR06–IR08 mobil tuzatishlari va yangi tekshiruvlar yuqorida alohida ko‘rsatilgan.

IR01–IR08 boshlang‘ich inventarida eski `f871d78-local-20261203-185612` paket turardi. Quyidagi IR09–IR10 davomida yangi paket yig‘ilib, qurilmadagi hash va native ekranlar tekshirildi; eski paket joriy dalil emas.

## Hali ochiq / bajarildi deb ko‘rsatilmaydi

- Dastlabki IR01–IR08 paytida lokal va production health o‘qishlari transport xatosi bergan. Davomida lokal backend tiklandi (quyida). Production holati qayta tekshirilmadi, server konsoli/sozlamalariga tegilmadi.
- GitHub CI yangi ish nusxasida yugurtirilmadi; push/deploy bo‘lmadi. Admin workflow tuzatishi faqat lokal faylda. Backend admin pin o‘zgarmadi; keyingi reliz yig‘ishida tekshirilgan yangi admin commitiga bog‘lash kerak.
- IR01–IR02 nuqsonlari lokal yopildi. Qolgan 54 ota katakning soni o‘zgarmadi: mavjud tashqi shartlar va waived qarorlar saqlanadi. Server/telefon/lifecycle/integratsiya qabuli o‘rniga lokal test qo‘yilmaydi.
- Dastlab ADB qurilmasi va 8081 mavjud emasdi; bu lokal to‘siq IR09 davomida yechildi. Yangi APK/native tekshiruvi endi bajarilgan, production deploy va tashqi integratsiya qabuli esa bajarilmagan.


## Davomi — IR09–IR10: lokal backend va yangi APK, native tekshiruv

- [x] **IR09a / M123/M124/M125 — haqiqiy lokal muhit tiklandi.** Pixel_7_Pro (`emulator-5554`) ishlatildi. Birinchi ishga tushirish boshqa preview katalogiga qaragani aniqlanib, faqat shu yangi worker to‘xtatildi; mavjud `.local/mvp-catalog-20261111` bazasi bilan 8081 qayta ishga tushirildi. Ilova va admin bir xil `8f57107916202d25` instance bilan ishlaydi. Eski foydalanuvchi/test bazasi o‘chirilmadi. Joriy checkoutdagi 12/12 admin fayli HTTP orqali mosligi qayta tekshirildi.
- [x] **IR09b / M123/M124 — katta shriftli native sana/vaqt.** Font 3.0 va ko‘rinadigan klaviaturada enaga jadvali (09:15 va 08.12.2026 band-sana), chek to‘langan vaqt (08.12.2026 01:03), mijoz katalogi (10.12.2026 10:22) va bron boshlanish/tugashi (08.12.2026 10:24–11:25) tekshirildi. Yangi formalar qiymatni qaytardi; bron 3/4 bosqichga o‘tdi. Jadvaldagi sinov o‘zgarishi serverga saqlanmadi. Faqat shu sinov yaratgan QR qoralamasi UI orqali bekor qilindi; chek/to‘lov/balans amali bajarilmadi.
- [x] **IR09c / M123/M124 — oddiy ko‘rinish tiklandi.** `font_scale=1.0`, `show_ime_with_hard_keyboard=0` — ikkisi ham boshlang‘ich qiymatiga qaytarilib o‘qish orqali tasdiqlandi. Oddiy kalendar va soat oynalari ochilishi, vaqt tanlashni bekor qilganda qiymat saqlanishi tekshirildi. Backend yakuniy narxni `1 hayvon × 1 kun = 100000 UZS` deb qaytardi. Yangi bron yuborilmadi, komissiya yechilmadi, M055 boshlash/yakunlashga tegilmadi. Ushbu yangi bron formasi mahalliy test qoralamasi sifatida saqlangan bo‘lishi mumkin. Ilova Hojakbar test hisobining bosh sahifasida ochiq qoldi.
- [x] **IR10 / M102/M123/M124 — tugallanmagan mijoz profilidan chiqish tuzatildi.** Native sinovda profil tugallanmagan hisob cold start’dan keyin registration sahifasida qolib ketgani aniqlandi: boshqa telefon raqamiga o‘tish amali yo‘q edi. Endi tasdiqli «Boshqa raqam bilan kirish» tugmasi bor, profil yuklanayotgan yoki yuklanmagan holatda ham mavjud. Bekor qilish forma/qoralamani saqlaydi; tasdiqlash joriy qurilma sessiyasini va uning qoralamalarini tozalaydi, server hisobini o‘chirmaydi. Chiqish vaqtida profil saqlash/rasm amallari bloklanadi; eski dialog yangi sessiyani chiqara olmaydi. Native yangi APKda tugallanmagan profildan chiqish → rol tanlash → mavjud test mijozining OTP orqali bosh sahifaga kirishi o‘tdi.

IR10 avtomatik dalili: beshta ketma-ket holatni qamragan widget testi (tasdiq/bekor, sessiya almashishi, failed/pending profil, pending logout) va qo‘shni customer/session/login testlari bilan **51/51 pass**. Secure storage’ning statik navbati sabab alohida fake-async zonalardagi testlar bir-birini kutib qolgan: besh holat bitta test zonasi ichida ketma-ket bajariladi, ishlab turgan storage kodi o‘zgartirilmadi. Native sinov bu chiqishni haqiqiy platforma storage bilan ham tasdiqladi. Analyzer: **No issues found**.

IR09–IR10 paketi (keyingi IR11–IR12 paketi quyida):

- Build `f871d78-local-20261207-201846`.
- APK SHA256 `3676547DE7BF8C9A9260C75F8F400F1FD0FF46519699CB57A0DD961DBB3FB2BF`.
- Source tree SHA256 `a88e3c59ce4b1bf77c5c543cb6cd91aa19db6e4a8beca859be733e838f56086f`; HEAD `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c` + commit qilinmagan joriy o‘zgarishlar.
- Build/start vositasi manba/config mosligini va o‘rnatilgan APK hashini tekshirdi. Cold start: 9751 ms, birinchi Flutter frame: 2162 ms. Bu debug emulator o‘lchovi; release tezligi va haqiqiy telefon qabuli emas.
- Mobil dalillar: `.local/dec08-registration-regressions.log`, `.local/dec08-registration-analyze.log`, `.local/dec08-registration-build-install.log`, `.local/preview-launch.json`.
- Backend dalillari: `.local/dec08-native-schedule-keyboard.png`, `.local/dec08-native-booking-quote.png`/`.xml`, `.local/dec08-native-home-normal.png`, `.local/dec08-final-native-logcat.txt`. Joriy yangi paket process logida `FATAL EXCEPTION`, `Unhandled Exception`, `RenderFlex`, `EXCEPTION CAUGHT` topilmadi. Bu barcha funksiyalarda xato yo‘qligi kafolati emas.

IR09–IR10 mavjud ota bandlarning tekshirilgan qismlari. 85/139 yopiq + 54 ochiq ota katak o‘zgarmadi. Integratsiyalar, bloklangan/deferred ishlar, hosted CI, signing va production deploy bajarilmadi. Lokal backend/admin va emulator ishlashda qoldi.


## Davomi — IR11–IR12: enaga ro‘yxatdan o‘tishi va chiqish xatosidan tiklanish

- [x] **IR11a / M102/M123/M124 — enaganing tugallanmagan profilidan chiqish.** `SitterRegistrationPage` cold start’da ildiz sahifa bo‘lsa «Orqaga» oldingi sahifani topolmasdi, boshqa raqam bilan kirish amali yo‘q edi. Yangi regressiya avval shu tugma yo‘qligi sabab yiqildi. `OnboardingShell`ga ixtiyoriy o‘ng amal joyi qo‘shilib, mavjud tasdiqli registration exit ulandi. Chiqish kutilayotganda forma o‘zgartirish/saqlash bloklanadi; profil yozish yoki rasm tanlash davomida chiqish o‘chiq. Bekor qilish qoralamani saqlaydi. Pending/failed profil GET, kech javob, yangi sessiya, rasm manbasi tanlash va pending picker/PUT qamraldi.
- [x] **IR11b — yangi APKda enaga cold start → chiqish → boshqa hisobga kirish.** Lokal tugallanmagan test hisobi enaga roli bilan ochildi; ilova force-stop va cold start’dan keyin shu registration sahifasini tikladi. `TESTdraft` ism kiritildi, «Qolish» tanlanganda saqlandi. Keyin «Chiqish» tasdiqlanib rol tanlashga qaytdi, mavjud Hojakbar mijoz test hisobiga OTP orqali kirish va bosh sahifa ochilishi o‘tdi. Enaga profilini saqlash tugmasi bosilmadi, ariza/e’lon/bron/chek/balans amali bajarilmadi. Sinov hisobi lokal bazada tugallanmagan holda qoldi.
- [x] **IR12 / M102/M124 — lokal xotirani tozalash xatosida ishlamaydigan formada qolish tuzatildi.** Secure storage delete xatosi ataylab qaytarilganda oldingi kod sessiyani invalidatsiya qilib, chiqish tugmasini olib tashlardi yoki o‘chirib qo‘yardi. Yangi regressiya mijoz formasida recovery sahifasi yo‘qligini tasdiqladi. Endi asl route va sessiya hali shu chiqishga tegishli bo‘lsa `SessionRecoveryPage(signOutIncomplete: true)` ochiladi. Aniq chiqish/tozalash xabari beriladi, oddiy loginni tiklash amali ko‘rsatilmaydi, lokal tozalashni qayta so‘rash mumkin. Tozalash yana yiqilsa sahifa va qoralama qoladi; keyingi muvaffaqiyatli tozalashdan so‘ng rol tanlash ochiladi. Mijoz va enaga uchun sinov o‘tdi. Haqiqiy qurilma secure storage nosozligi yaratilmagan: bu izolyatsiyalangan platforma mock regressiyasi.

Yakuniy tegishli to‘plam: **81/81 Flutter test pass**, analyzer **No issues found**. Dalillar mobil repo: `.local/dec08-sitter-exit-red.log`, `.local/dec08-exit-recovery-red.log`, `.local/dec08-registration-final-regressions.log`, `.local/dec08-registration-final-analyze.log`. Ikkita qizil regressiya eski xatoni isbotlaydi, yakuniy muvaffaqiyat sifatida sanalmaydi. Yangi testlarda klaviatura fokusi tugmasini offscreen qoldirgani va pending picker spinneri sabab `pumpAndSettle` tugamagani tuzatildi: fokus yopildi, pending holat uchun cheklangan pump ishlatildi; production xatolari deb sanalmadi.

Lokal emulator davomida: `start-preview` qurilma yo‘qligini to‘g‘ri rad etdi va eski APKni ochmadi. Avtomatik grafik rejimini qayta ochishda crash hisobotida `Failed to import external memory object ... 1281 / ColorBufferGl` bor edi; qayta start esa oldingi crash hisobotiga rozilik oynasida kutib qoldi. `-gpu swiftshader -no-metrics -crash-report-mode never -no-snapshot-load` bilan boot yakunlandi. Crash yuborilmadi, AVD ma’lumotlari tozalanmadi, doimiy AVD config tahrirlanmadi. Oldingi emulator jarayoni qachon/nima sabab yopilgani ushbu dalil bilan aniqlanmagan.


IR11–IR12 yakuniy native dalili:

- Build `f871d78-local-20261208-053939`; APK SHA256 `665F4CEB5C9D35734B71E98DF10040EA592375701C4F597B1785446F525690E6`.
- Manba SHA256 `fbe0bbc58e6a636a8d4dd8b19da8135c36ed42a3549413a3a3cee8e10dc1b355`; commit `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c` + joriy ish nusxasi.
- `start-preview` yig‘ish/manba/config va o‘rnatilgan APK hash tekshiruvlaridan o‘tdi. Dastlabki debug cold start 11520 ms, Flutter first frame 2168 ms; registration’da qayta cold start 10090 ms, first frame 2148 ms. Bu software-renderer emulator o‘lchovi, haqiqiy telefon tezligi emas.
- Birinchi boot’dan keyin Android `System UI isn't responding` oynasi chiqdi. `Wait` tanlangach tizim tiklandi, Momiqning native amallari bajarildi. Bu hodisa ilova bugi sifatida yopilmadi va haqiqiy qurilma qabuli o‘rniga qo‘yilmadi.
- `font_scale=1.0`, `show_ime_with_hard_keyboard=0` qayta o‘qib tasdiqlandi; bu navbatda ularning qiymati o‘zgartirilmadi.
- Backend instance `8f57107916202d25`, 8081 admin fayllari 12/12 mos. Joriy Momiq process logida `FATAL EXCEPTION`, `Unhandled Exception`, `RenderFlex`, `EXCEPTION CAUGHT` topilmadi.
- Mobil: `.local/dec08-sitter-registration-build.log`, `.local/preview-launch.json`; backend: `.local/dec08-sitter-exit-confirm.png`, `.local/dec08-sitter-exit-final-home.xml`, `.local/dec08-sitter-exit-native-logcat.txt`, `.local/dec08-sitter-exit-native-checks.json`.

IR11–IR12 ichki tuzatishlari tekshirildi. Master ro‘yxatdagi **54 ochiq ota band** o‘zgarmadi: yangi M bandi qo‘shilmadi, haqiqiy qurilma/hosted/yuridik yoki provayder qabuli lokal test bilan yopilmadi. Integratsiyalar va oldin bloklangan/deferred ishlar ochilmadi, push/deploy bo‘lmadi. Emulator yangi paketda mijoz bosh sahifasida, backend/admin ishlashda qoldi.

## Davomi — IR13–IR15: tiklash sahifasi va ilova ochilishidagi kech javoblar

- [x] **IR13 / M102/M124 — eski tiklash oynasi yangi loginni tozalamasligi.** Oldingi kodda yangi login ochilgach eski «mahalliy sessiyani tozalash» tasdig‘i yangi sessiya va qoralamalarni o‘chirdi; sahifa olib tashlansa uning tasdiq oynasi qolib ketdi. Ikkala holat avval regressiyada yiqildi. Endi API nusxasi + sessiya versiyasi va faol route tekshiriladi, dialog o‘z sahifasi bilan yopiladi. Qayta urinish/tozalashning kech javobi boshqa ochiq sahifani almashtirmaydi. Tozalash xato bo‘lsa aynan shu sessiyada qayta urinish ishlaydi; boshqa login egallab olinmaydi. 6 test: versiyali va faqat API almashishi, dialog dispose, kech retry, muvaffaqiyatli retry va yopiq sahifa ostidagi sekin tozalash.
- [x] **IR14 / M124 — eskirgan login va xotira xatosi birga kelganda boshlang‘ich ekranda qolib ketish.** 401/403 dan keyingi secure-storage tozalash xatosi `restoreDestination`dan tashqariga chiqib, Splash ochilishini to‘xtatardi. Uch regressiya oldingi kodda yiqildi. Endi shu sessiyaning tozalashi tugamaganini bildiruvchi tiklash sahifasi qaytadi; tozalash qayta uriniladi. Boshqa sessiya bilan almashtirilgan holatda uning ma’lumotlari tozalanmaydi. 401, 403 va Splash → recovery uchun 3 test o‘tdi. Haqiqiy qurilma xotirasiga xato kiritilmadi; sinov platform vault double orqali.
- [x] **IR15 / M124 — Splash javobi boshqa sahifani almashtirmasligi.** Splash ustiga yangi sahifa ochilganda yoki Splash pushReplacement orqali ketayotganda kech javob yangi sahifani almashtirishi ikki testda qayta hosil qilindi. Endi o‘tish faqat o‘z route’i faol bo‘lsa bajariladi; vaqtincha yopilib qaytilsa jarayon davom etadi, shu orada hisob o‘zgarsa destination yangidan olinadi. 3 test: ustidan ochilgan sahifa, olib tashlangan Splash, qaytishdan oldin almashtirilgan hisob. Test kutishi post-frame navigatsiya/fade bilan moslashtirildi; yakuniy sahifa va API chaqiruvi alohida tasdiqlandi.

IR13–IR15 yakuniy kod tekshiruvi: **93/93 Flutter testi pass**, `flutter analyze --no-pub` — **No issues found**. Bunga yangi 12 test va oldingi 81 ta tegishli login/sessiya/registration/rol/mijoz regressiyasi kiradi. Dalillar mobil `.local/dec08-recovery-final-regressions.log`, `.local/dec08-recovery-final-analyze.log`; oldingi xatolar `.local/dec08-recovery-races-red.log`, `.local/dec08-startup-cleanup-red.log`, `.local/dec08-splash-route-red.log`. Oraliq test fixture kompilyatsiya xatosi va animatsiyani kutishdagi muvaffaqiyatsiz runlar final pass sifatida sanalmadi.

Bu uch ichki tuzatish mavjud ota bandlarning lokal qismlari. **54 ochiq M band** o‘z holida; yangi M bandi qo‘shilmadi. Integratsiya, server konsoli, staging, signing va bloklangan M055 sinovi ishlatilmadi. Native paketning dalili quyida alohida qayd etiladi.

IR13–IR15 yangi paket va oddiy native oqim:

- Build `f871d78-local-20261208-061348`; APK SHA256 `6FA8ED69737D0590746768ABDBC7071F12650185FF549BE7738BA689D79FBBDD`.
- Source tree SHA256 `147eed44837a7a77cb7e49c022a578d903c5694b4c49aa1db090322fbe592da8`; commit `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c` + joriy ish nusxasi. Manba/config va o‘rnatilgan APK xeshi start vositasida tekshirildi.
- Android `am start -W` 13060 ms’da timeout qaytardi; bu muvaffaqiyat deb olinmadi. Vosita yangi processdagi haqiqiy Flutter first-frame (`2434ms`)ni kutib tasdiqladi. Keyin UI dump va screenshot bilan Hojakbar mijoz bosh sahifasi ochilgani ko‘rildi. Emulator/debug vaqtlari reliz tezligi sifatida olinmaydi.
- Mijoz bosh sahifasi → profil → profil tahriri → Android Back → bosh sahifa bosildi. Ism/familiya yuklandi, ma’lumot saqlash yoki o‘chirish qilinmadi. Kamyob vault/kech-javob nosozliklari bu native sinovda sun’iy kiritilmadi; ular yuqoridagi testlar bilan tasdiqlangan.
- Shu process logida `FATAL EXCEPTION`, `Unhandled Exception`, `RenderFlex`, `EXCEPTION CAUGHT` — 0 ta. `font_scale=1.0`. Backend instance `8f57107916202d25`, admin checkout fayllari HTTP orqali 12/12 mos.
- Mobil `.local/dec08-recovery-build-install.log`, `.local/preview-launch.json`; backend `.local/dec08-recovery-native-home.png`/`.xml`, `.local/dec08-recovery-native-profile.xml`, `.local/dec08-recovery-native-edit.xml`, `.local/dec08-recovery-native-logcat.txt`, `.local/dec08-recovery-native-checks.json`.

Lokal backend/admin va yangi ilova mijoz bosh sahifasida ishlashda qoldi. Ushbu navbatda commit, push yoki production deploy bajarilmadi. Barcha funksiyalar yoki haqiqiy Android/iOS qabuli tugadi degan xulosa chiqarilmaydi.
