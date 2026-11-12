**Momiq local va test muhiti**

2026-11-12: egasining yangi qarorlari bo‘yicha lokal admin `http://127.0.0.1:8081/admin/` va `.local/mvp-catalog-20261111` TEST bazasi bilan ishga tushirildi. 21:09 Toshkentda D08c tuzatishi ham ayni bazada qayta ishga tushirildi; health/admin va emulator TCP ulanishi tekshirildi, ilova qayta o‘rnatilmadi. Schema 30 huquqiy qoralamalar tarixini saqlaydi. **Komissiya / QR → Hujjatlar va rekvizitlar** administratorga 6 rekvizit maydoni va 5 o‘zbekcha matnni tahrirlash imkonini beradi. Qoralama saqlash ommaviy nashr emas; yurist qabuli va foydalanuvchi roziligi alohida qoladi. [Yangi qarorlar](OWNER_DECISIONS_2026-11-12.md).

Admin yozish tasdiqlarini moslashtirib tekshirish: `./.venv/Scripts/python.exe -X utf8 tool/check_admin_write_receipts.py --admin ../momiq_admin`. Bu faqat 14 ta belgilangan vaqtinchalik baza/loopback HTTP testini bajaradi, 12 xil amaldan olingan javoblarni Node orqali haqiqiy admin tekshiruviga beradi. Jonli integratsiya, staging yoki bloklangan native testni ochmaydi. Sintetik javob fayli vaqtinchalik papkada yaratiladi va sinovdan keyin tozalanadi.

Backend va admin repolari bir ota papkada `momiq_backend` va `momiq_admin` nomlari bilan turadi. Eski `momiq_admin_panel` nomi ham fallback sifatida qo‘llanadi; `MOMIQ_ADMIN_DIR` aniq yo‘lni belgilaydi.

Python 3.12+ va Flutter 3.44.5 kerak. CI Python 3.12 / Flutter 3.44.5 ishlatadi. App papkasida `./tool/setup-flutter.ps1` loyiha uchun alohida SDK o‘rnatadi; keyingi buyruqlarda `./tool/flutter.ps1` ishlatiladi. Global SDK o‘zgarmaydi. Windowsdagi global Flutter 3.47.8 test processida 0xc0000005 native qulash kuzatildi; CI bilan bir xil 3.44.5 SDK’da to‘liq suite o‘tdi. Bu kuzatuv upstream xatoning aniq ildiz sababi topildi degani emas. Git long-path sozlamasi faqat shu SDK clone’ida yoqiladi. Loyiha Python 3.12.10 `.venv`da ishlaydi; global Python 3.15.1 o‘zgarmaydi. Java/NDK uyg‘unligi hali M010 doirasida tekshiriladi. iOS simulator/build uchun macOS kerak; signing yakuniy bosqichda.

**Ishga tushirish**

Backend papkasidan:

```powershell
./tool/setup-python.ps1
./start.ps1 -Port 8081 -Seed
```

The preview launcher loads the same approved Tashkent city and province boundary as the hosted backend. To use a different isolated test polygon, set both `MOMIQ_AREA_FILE` and `MOMIQ_AREA_SHA256` before launch. An already-running instance must report the selected digest as well as the expected environment and instance ID.

Bu `.local/preview` ichida alohida SQLite bazasi yaratadi va serverni yashirin fonda ochadi. Admin: `http://127.0.0.1:8081/admin/`. Admin paroli `.local/preview/admin-login.txt` ichida; Gitga kirmaydi. Takror ishga tushirish ayni serverni ishlatadi. Portda boshqa baza/eski server tursa skript uni o‘chirmaydi, boshqa port tanlashni talab qiladi.

Fixtures: `998000000001` mijoz; `998000000002` uyda qarash; `998000000003` uyga borib qarash; `998000000004` shaxsiy enaga. Faqat local/test kirish kodi `111111`. Ismlar `TEST` bilan belgilanadi, rasmlar sintetik, katalog haqiqiy xizmatni anglatmaydi. Bron/chat/hisobot fixturelari tegishli modellar tayyor bo‘lgach qo‘shiladi.

Emulator yoki telefon ulangan bo‘lsa:

```powershell
./start.ps1 -Port 8081 -Seed -App -Device emulator-5554
```

Skript adb reverse o‘rnatadi, mavjud bo‘lmasa MapKit lokal konfiguratsiya namunasini nusxalaydi va shu API bilan Flutter’ni ishga tushiradi. Birinchi o‘rnatishda app papkasida `flutter pub get` bajarilgan bo‘lishi kerak. Xarita uchun haqiqiy kalit alohida kerak; bo‘sh namuna xarita integratsiyasi tayyor degani emas.

Qo‘lda test ma’lumotlari:

```powershell
./.venv/Scripts/python.exe seed_test_data.py --data-dir .local/another-preview
./.venv/Scripts/python.exe seed_test_data.py --data-dir .local/another-preview --clean
```

Seed faqat yangi yoki o‘z markeriga ega local/test papkaga yozadi. Qayta ishga tushirish dublikat qilmaydi va tahrirlangan fixture ustidan yozmaydi. Clean faqat seedning hisoblari/yozuvlarini o‘chiradi; begona foydalanuvchi ularga bog‘langan bo‘lsa rad etadi. Ishlab turgan real bazani seed papkasiga ko‘chirmang. Hosted muhitda seed ishlamaydi.

**Muhitlar**

- `local`: HTTP localhost, test login; eski bazalar uchun `data/` default saqlangan, yangi launcher `.local/local` yoki `.local/preview` ishlatadi.
- `test`: avtomatik sinov bazasi; hosted ma’lumotlar ishlatilmaydi.
- `staging`: alohida HTTPS host va mutlaq `MOMIQ_DATA_DIR`; test login faqat `MOMIQ_ALLOW_TEST_LOGIN=1` bilan. Remote staging hali yaratilmagan.
- `production`: alohida mutlaq data yo‘li, test login qat’iy taqiqlangan. Hozir SMS yo‘q, shu sabab mijoz kirishi yopiq bo‘ladi. Amaldagi server test-login konfiguratsiyasi almashtirilmaguncha bu o‘zgarishni main’ga deploy qilmang.

Runtime database ichida muhit belgisi bor; boshqa muhitga ko‘rsatish startup’da rad etiladi. Legacy bazani birinchi ochishdan oldin deploy/backup rejasiga rioya qilinadi. `.env.example` hujjat namunasidir, dotenv avtomatik o‘qilmaydi.

App sozlamalari `config/local.json`, `config/production.json`, `config/staging.example.json`. Hosted staging domeni tasdiqlangach `config/staging.local.json` yaratiladi. Staging namunasidagi `.invalid` host ishlaydigan server emas.

```powershell
./tool/flutter.ps1 run --dart-define-from-file=config/local.json
```

Local build production API’ga ulanmaydi; release local konfiguratsiyani rad etadi. Login server health’dagi muhitni tekshiradi, production’da SMS/test-login flaglarini tekshiradi. Token saqlanganda muhit+API manzili ham saqlanadi; eski yoki boshqa muhit tokeni yuborilmasdan tozalanadi.

**Tekshiruv**

```powershell
./.venv/Scripts/python.exe -m unittest -q
# App papkasida:
./tool/flutter.ps1 analyze --no-pub
./tool/flutter.ps1 test --no-pub --concurrency=1
./tool/flutter.ps1 test --no-pub --dart-define=MOMIQ_INTEGRATION=true --dart-define=MOMIQ_API_URL=http://127.0.0.1:8081/api test/customer_api_integration_test.dart
```

Integration testi faqat aniq belgilangan lokal test hisobida profil/hayvon/sozlamani yozadi. Windows umumiy test runner’i suite yuklashda ulanishni yo‘qotsa, `tool/check-windows.ps1` har faylni alohida processda bajaradi, `.local/test-results/summary.json` va alohida loglarga exit kodlarini saqlaydi. Muvaffaqiyatsiz testlar yashirilmaydi.

Android build C diskidagi global Gradle keshida joy tugashi bilan to‘xtadi. App wrapper endi Gradle va vaqtinchalik fayllarni loyiha `.local/gradle` va `.local/tmp` papkalariga yo‘naltiradi; global environment o‘zgarmaydi. Shu build yaratgan engine keshining fayllari D diskiga ko‘chirildi, qisman extraction fayllari `.local/failed-gradle-transforms`da saqlandi. Locklangan fayllar o‘chirilmadi. Qayta build natijasi bajarilish jurnalida qayd etiladi.


Preview APK (8081) uchun app katalogida `./tool/build-preview.ps1 -Port 8081` ishlating. Skript local health/instance ni tekshiradi, aniq API manzilli alohida config bilan x64 debug APK yaratadi va `.local/preview-apk.json` ichida manzil/instance/hash yozadi. `config/local.json` odatiy 8080 uchun: uni 8081 preview ustiga build qilib o‘rnatish boshqa muhit sifatida lokal sessiya/qoralamalarni tozalaydi. Build tugagani va APK hash/manzili tekshirilgandan keyingina o‘rnating. Serverdagi hisob ma’lumoti bundan o‘zgarmaydi.


**2026-11-11: integratsiyasiz texnik MVP ko‘rish muhiti**

Oddiy seed balans va moderatsiya yaratmagani uchun katalog bo‘sh bo‘lishi mumkin. Uch xizmatni ko‘rish uchun yangi, alohida katalogda quyidagini ishlating (allaqachon tayyor MVP katalogida birinchi buyruq yozishsiz `already-created` qaytaradi):

```powershell
./.venv/Scripts/python.exe seed_mvp.py --data-dir .local/mvp-catalog-20261111
./start.ps1 -Port 8080 -DataDir D:\projects\momiq_v1\momiq_backend\.local\mvp-catalog-20261111
```

Admin: http://127.0.0.1:8080/admin/ . Kirish ma’lumoti shu katalogning `admin-login.txt` faylida; chat yoki Gitga ko‘chirmang. API: `http://127.0.0.1:8080/api`, ilovaning `config/local.json` manzili bilan mos. Baza avvalgi preview bazalaridan alohida. Port band bo‘lsa launcher boshqa jarayonni o‘chirmaydi. Mijoz `998000000001`, enagalar `998000000002`/`003`/`004`, faqat lokal OTP `111111`. Har enagada TEST 1 000 000 so‘m balans bor; bu bank tushumi emas. Uch e’lon TEST tasdiqlangan, haqiqiy MyID emas; production katalogidan chiqariladi. Bron, yangi to‘lov cheki yoki xizmat tasdiqlari yaratilmaydi.

Faqat health/readiness, admin sahifasi va anonim katalog GET orqali lokal ko‘rinish tekshirildi. Mobil unit/widget/CI dalili haqiqiy qurilmada barcha oqim sinaldi degani emas. APK install, jonli M055, SMS/MyID/push/xarita integratsiyasi va signing shu MVP ishidan tashqarida qoladi. Yuqoridagi eski `-App` misoli bloklangan installni qayta urinib ko‘rishga ruxsat emas.

2026-11-12 yangi admin `d35d349`: operator tasdig‘i va identity mosligi, API redirect rad etilishi, profil no-op va save receipt tekshirildi. 96 lokal/CI Node testi, 12 backend auth/profile testi va 4 release-pair testi o‘tdi. [Admin CI 43189504671](https://github.com/umar200000/momiq_admin/actions/runs/43189504671) test job success, deploy skipped. `admin-release.json` shu to‘liq SHA’ni pin qiladi; moslik `release_pair.py --backend . --admin ../momiq_admin --actual-admin-revision d35d34978f27808a46cd6268172a782442311f72` bilan tekshirildi. Candidate admin eski main backendga mustaqil deploy qilinmaydi; audit/revision API bilan mos juftlik talab qilinadi.

2026-11-12 tekshirilgan joriy mobil kod `0edc91b`, backend runtime `876490c`, admin `d35d349`: katalog sessiyasi, filtr/date/favorite kech javoblari va katta shriftli picker tuzatildi. 865 lokal Flutter testi (1 opt-in live test yoqilmagan), 66 maqsadli test va analyzer o‘tdi. [Yakuniy mobil CI](https://github.com/umar200000/momiq_app/actions/runs/43184141182) uchala ishi o‘tdi: 865 Flutter, 2 fake transport, 16 Python test, Android ARM64 va unsigned iOS build. Android artefakti `13928192194`, iOS simulator artefakti `13928213262`, startup dalili `13928712581`; GitHub 2026-11-19 gacha saqlaydi. Manifest source SHA `0edc91beafb9af80acb68847af84fda5337af375`, bundle `net.momiq.app`. Startup ZIP digesti va ikkala rol-ekran ochilishi tekshirildi, cold-restart PNG ko‘rildi (`.local/ios-startup-run-43184141182/`, backend). Ish branchi push qilingan, production deploy bajarilmagan; bular local QA paketlari.

2026-11-12 avvalgi tekshirilgan kod: mobil `b12f015`, backend `876490c`, admin `d8ae506`. [Mobil CI paketlari](https://github.com/umar200000/momiq_app/actions/runs/43174821129): Android ARM64 debug artefakti `13924241996`, unsigned iOS simulator artefakti `13923294415`. GitHub ularni 2026-11-19 gacha saqlaydi. Bular `local` QA paketlari, do‘kon/production relizi emas. Mobil `test` ishida 834 Flutter testi (1 opt-in live test yoqilmagan), 2 hosted-config fake transport va 16 Python tooling testi o‘tdi. [Backend CI](https://github.com/umar200000/momiq_backend/actions/runs/42988384287) 489 test bilan o‘tdi; adminning 90 lokal testi ham o‘tdi. Read-only preview natijasi `.local/mvp-readiness-20261111.json` da. Startup natijasi va ochiq qabul shartlari `PRODUCTION_CHECKLIST.md` da qayd etiladi.
