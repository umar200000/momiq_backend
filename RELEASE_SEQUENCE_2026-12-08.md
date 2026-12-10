# Momiq — ichki tayyorgarlik, keyin integratsiyalar

**2026-12-11 lokal qabul va IR18:** [oxirgi paket ko‘rigi va katalogdan qaytish tuzatishi](LOCAL_PREVIEW_CHECK_2026-12-11.md). Baza saqlandi, backend/admin/API mosligi tekshirildi; native yurishda topilgan filtrning bosh sahifaga o‘tib qolishi tuzatilib yangi APKda ikki qaytish yo‘li sinovdan o‘tdi. Yangi mobil CI holati hisobotda alohida yuritiladi. Integratsiyalar va bloklangan qabul o‘z holida.

**2026-12-10 2-bosqich davomi:** [IR16–IR17](INTERNAL_RELEASE_AUDIT_2026-12-10.md) — M090/M092/M102 moderatsiya ruxsati va M090/M097 apellyatsiya dalili bo‘yicha ikki ichki nuqson tuzatildi. E’lonni qayta yuborish administrator talabini bekor qilmaydi; asl qaror o‘zgarmas tarixdan olinadi. M bandlarining tashqi qabuli alohida qoladi.

**2026-12-10 CI bosqichi:** [CI01–CI07 natijalari va tuzatish](CI_RELEASE_CHECKS_2026-12-10.md). Uch aniq ish shoxi uchun CI ishga tushirildi; backend muhit yo‘li xatosi tuzatilib to‘liq Linux CI qayta o‘tdi. 1- va 3-bosqichlarning ichki dalili yangilandi: 2 800 lokal so‘rov, 100 parallel bron, 6 worker o‘limi va dependency/litsenziya artifactlari. Mobil uchala job, jumladan yangi iOS first-launch/cold-restart success; dalillar bog‘langan hisobotda. Deploy, haqiqiy qurilma va integratsiya qabuli bu natijalardan alohida qoladi.

**2026-12-10 versiyalarni birlashtirish:** [13 konflikt yechimi va uch loyiha moslik dalillari](RELEASE_ALIGNMENT_2026-12-10.md). 13/13 konflikt yopildi, admin SHA yangilandi va uch repo ish shoxi GitHubga push qilindi. Backend 548 pass/12 skip, mobil 931 pass/1 skip + analyze toza, admin 130+4 pass; qo‘shma API shartnomalari o‘tdi. Main/production o‘zgarmadi. Quyidagi 2026-12-08 ko‘rigidagi «13 konflikt ochiq» holati tarixiy; joriy natija yangi hisobotda. Integratsiyalar, jonli bloklangan test va server qabuli alohida qoladi.

**2026-12-08 yagona qolgan ishlar auditi:** [barcha 54 band, 12 guruh va muddat bahosi](REMAINING_WORK_2026-12-08.md). 54 eski ochiq katakning 53 tasi bajarish/qabulni kutadi, M114 avvaldan waived. Yangi band qo‘shilmadi/yopilmadi. Production bron, MyID/e’lon, SMS/login va haqiqiy hisob o‘chirish cheklovlari kodda tasdiqlandi; “faqat integratsiya kalitlari qoldi” degan xulosa yo‘q. Sinov MVP 30–60 faol soat, to‘liq texnik yakun zaxira bilan 135–270 soat deb baholandi; tashqi kelishuv/review kutishlari alohida.

**2026-12-08 M109–M110 birgalikdagi ko‘rik:** egasi haqiqiy mijoz/enaga yo‘qligini tasdiqladi. [Relizdan oldingi tekshiruv](RELEASE_PREFLIGHT_2026-12-08.md): backend 522 pass/12 skip, mobil 931 pass/1 skip va analyze toza, admin 130+4 pass. Uchta eskirgan mobil test tuzatildi. DNS topilmasligi, production/test-login qarama-qarshiligi, server bootstrap qabuli va backend tarixidagi 13 merge konflikti ochiq. Git dry-run ishladi; haqiqiy push/deploy yo‘q. M109/M110 hamda 54 ota band soni o‘zgarmadi.

**2026-12-08 IR13–IR15 — sessiya va boshlang‘ich ekran tuzatishlari:** [tekshiruv dalillari](INTERNAL_RELEASE_AUDIT_2026-12-08.md). Eski tiklash tasdig‘i yangi loginni tozalashi, 401/403 + xotira xatosida Splash’da qolish va kech startup javobi boshqa sahifani almashtirishi tuzatildi. 93/93 tegishli Flutter testi pass, analyze toza. Yangi APK o‘rnatilib saqlangan mijoz → profil → tahrirlash → qaytish emulatorda tekshirildi; font 1.0, admin 12/12 fayl mos. Kamyob xato holatlari sintetik regressiyalarda tekshirildi. 54 ota band, integratsiyalar va bloklangan ishlar o‘zgarmadi; push/deploy bajarilmadi.

**2026-12-08 IR11–IR12 — ikki ichki nuqson tekshirilib yopildi:** [dalillar](INTERNAL_RELEASE_AUDIT_2026-12-08.md). Enaganing tugallanmagan profilidan boshqa raqamga qaytishi va chiqishda lokal xotira tozalanmasa tiklash yo‘li tuzatildi. 81 tegishli Flutter testi pass, analyze toza. Yangi APKda enaga cold start → chiqishni bekor qilish/tasdiqlash → boshqa mijozga kirish o‘tdi. Emulator grafik/crash-report kutishi dasturiy grafik va hisobot yubormaslik rejimi bilan bartaraf etildi; ma’lumotlari saqlandi. Integratsiyalar/bloklangan ishlar va 54 ota katak holati o‘zgarmadi.


**2026-12-08 IR09–IR10 — yangi APK native tekshirildi:** [dalillar va tuzatishlar](INTERNAL_RELEASE_AUDIT_2026-12-08.md). Lokal 8081 mavjud test bazasi bilan ishlayapti; 12 admin fayli mos. Jadval, chek, katalog va bron sana/vaqti katta shriftda sinaldi, shrift 1.0 ga qaytarildi. Tugallanmagan mijoz profilidan chiqish nuqsoni tuzatilib yangi APKda boshqa hisobga kirish tekshirildi; 51 tegishli test pass, analyze toza. 54 ota katak o‘zgarmadi; integratsiyalar va bloklangan/deferred ishlar ochilmadi.


2026-12-08. Egasi yo‘nalishi: tugallanmagan ichki qismlarni tekshirib yopish; MyID va boshqa haqiqiy integratsiyalar oxirgi bosqichda. Ushbu hujjat yangi production bandlari yaratmaydi. 37 asosiy + 17 avval alohida qoldirilgan = 54 ochiq katak. M114 kabi waived talab bajariladigan kod xatosi emas. Qisman tayyor band faqat yakuniy sharti tekshirilganda yopiladi.

## Bajarish tartibi

**2026-12-08 davom:** [IR06–IR08](INTERNAL_RELEASE_AUDIT_2026-12-08.md) — preview source/config fingerprint va katta-shrift sana/vaqt oynalari tuzatildi; 22 build vositasi va 193 Flutter regressiya testi o‘tdi. Shu bosqichda native paket hali tekshirilmagan edi; IR09–IR10 dagi yangi dalil yuqorida. Deploy va ota bandlar ochiq.

**2026-12-08 amaliy natija:** [IR01–IR05 ichki tekshiruv va tuzatishlar](INTERNAL_RELEASE_AUDIT_2026-12-08.md). 2 deploy tekshiruvi nuqsoni lokal tuzatildi; versiyalar inventari, 12 admin amalining javob mosligi va retention/storage/session regressiyalari tekshirildi. Bular quyidagi bosqichlarning lokal qismlari; hosted CI/deploy va ota production bandlari yopilmadi.

1. **Kod va dalillarni moslashtirish.** Uch repo ish nusxasi, oxirgi test/build va deploy qilingan versiyalarni ajratish. Yangi topilma bo‘lsa aniq ota M bandiga yozish. Lokal natijani server natijasi sifatida belgilamaslik. M107/M109/M110/M125 ning tashqi kirishsiz qismi.
2. **Ichki oqimlar.** Mijoz/enaga/admin, uchala xizmat, narx/sig‘im/jadval, moderatsiya, chek/komissiya, chat/yordam va muqobil holatlar. Oldingi A–J dalillari saqlanadi; o‘zgarmagan testlarni asossiz takrorlab ish sonini oshirmaslik. M001/M090/M092/M102/M123/M124/M128/M129/M139. Bloklangan M055 hali alohida.
3. **Ma’lumotlar va barqarorlik.** M024/M097/M108 ning yurist qarorini talab qilmaydigan qismlari; M099/M104/M105/M130 ning izolyatsiyalangan sinovlari. Haqiqiy o‘chirish, retention istisnolari, eski baza va VPS qabuli tashqi shart kelguncha ochiq.
4. **Qurilma, server va hujjat qabuli.** Haqiqiy Android/iPhone, Airnet kirishi, huquqiy/fiskal xulosa, domen. Bu shartlar yo‘q bo‘lsa tayyor deb belgilanmaydi. M007/M066/M078/M091/M100/M111/M113/M115/M117/M131. Hosted staging hozircha talab qilinmaydi: egasi lokal sinovni tanlagan.
5. **Oxirgi integratsiya bosqichi.** SMS va test kodini chiqarish; MyID shaxsni tekshirish va hisobni tiklash; Firebase push; xarita/manzil qidirish; Telegram signal. Haqiqiy credentials kelgach providerning amaldagi hujjati asosida ulash va Android/iOS + backend/admin bilan end-to-end qayta tekshirish. MyID shartnoma/NDA tayyorgarligi texnik ichki ishlar bilan bir vaqtda olib borilishi mumkin, ammo hozir ulanish yoqilmaydi.
6. **Reliz.** Signing, do‘kon hujjatlari, testlangan artefakt deployi, pilot va egasi qabuli. Integratsiyalar qo‘shilgandan keyingi regressiya zarur; ular shunchaki kalit kiritish bilan tayyor deb belgilanmaydi.

Bu tartib yangi tekshiruv natijasi emas. Hozirgi tasdiqlangan lokal nuqsonlar yopilganligi haqidagi A–J hisobotlari saqlanadi. Yangi kod vazifasi faqat aniq kamchilik yoki yetishmayotgan qabul mezoni topilganda ochiladi. Server, hujjat, qurilma yoki provayder talabi kod ishlari tugashi bilan avtomatik yo‘qolmaydi.

## MyID — rasmiy ulanishga tayyorgarlik

Rasmiy sahifada mahsulot bo‘yicha murojaat, loyiha tafsilotlarini kelishish, NDA’dan so‘ng shartnoma loyihasi va bepul test kirishi, shartnoma tuzilgach tijoriy kirish tartibi berilgan: [MyID ulanish](https://myid.uz/ru/connect-myid/). Rasmiy aloqa: `myid@uzinfocom.uz`. Ushbu ishda murojaat yuborilmadi, shartnoma qabul qilinmadi.

MyID vakilidan yozma aniqlashtiriladiganlar:

- Momiqdagi uy hayvonlari parvarishi enagalarini tekshirish va hisobni qayta tiklash maqsadiga qaysi mahsulot/ruxsat mosligi.
- Tashkilot rekvizitlari va shartnoma uchun talab qilinadigan hujjatlar; yuridik shakl bo‘yicha shartlar. Hujjatlar ro‘yxati yoki tarif taxmin qilinmaydi.
- Flutter Android/iOS uchun amaldagi SDK/API versiyasi, test muhiti, `net.momiq.app`, server domeni va talab qilinsa callback/allowlist tartibi.
- Bir tekshiruv tarifi, minimal oylik to‘lov, takror/rad/timeout urinishlari qanday hisoblanishi, limitlar va yordam muddati.
- Qaytadigan ma’lumotlar, Momiqqa zarur minimum, biometrik ma’lumotni kim/qaerda/qancha saqlashi, o‘chirish va rozilik majburiyatlari.
- Hisob tiklash uchun barqaror shaxs bog‘lanishi va uni saqlashga ruxsat; yuz mos kelishi o‘z-o‘zidan mavjud hisobga kirish bermasligi.

Texnik hujjat katalogida eski va yangi Mobile SDK oqimlari alohida ko‘rsatilgan. SDK versiyasi va endpointlarni provayderning joriy ko‘rsatmasi bo‘yicha tanlash kerak: [MyID hujjati](https://docs.myid.uz/).

Tavsiya etilgan Momiq oqimi (hali integratsiya amalga oshirilgani emas):

`Enaga roziligi → MyID tekshiruvi → backend tekshiruv natijasini tasdiqlashi → shaxs holati → admin profil/rasmlar ko‘rigi → e’lon moderatsiyasi → boshqa biznes shartlari bilan katalog`.

MyID shaxsni aniqlashni ta’minlaydi; uy sharoiti, hayvon parvarishi malakasi yoki xizmat sifati kafolati sifatida ko‘rsatilmaydi. Admin arizasi, e’lon moderatsiyasi va MyID holati alohida qoladi. TestOnly tasdiq real identityVerified holatiga aylantirilmaydi.

Kelgusidagi texnik qabul mezonlari: secret faqat serverda; ilovadagi success flagga ko‘r-ko‘rona ishonmaslik; sessiya va hisobga bog‘lash; soxta/takroriy/eskirgan natija, bekor qilish, kamera ruxsati rad etilishi va provider uzilishi; ikki hisobga noto‘g‘ri bog‘lanish va tiklash orqali hisobni egallab olishdan himoya; maxfiy maydonlarni loglarga chiqarmaslik. Provider javobi yakuniy tasdiqlanmaguncha katalog ruxsati berilmaydi. Bular implementatsiya emas, kelajak qabul shartlari.

## Huquqiy ko‘rik chegarasi

Qonunning 26-moddasi biometrik ishlovning rozilik asosini (qonundagi istisnolar bilan), 27¹-moddasi biometrik ma’lumotlarning O‘zbekistonda saqlanishini belgilaydi; 20-modda tegishli bazalar reyestrini tartibga soladi. Momiqning aynan qanday ma’lumot olishi, saqlash joyi, rozilik va reyestr majburiyatini yurist/provayder bilan hujjatlashtirish kerak. Airnet nomining o‘zi server jismonan qayerdaligini tasdiqlamaydi. [Amaldagi qonun](https://lex.uz/docs/-4396419).

Tavsiya: biometrik xom foto/video va to‘liq hujjat nusxalarini Momiqda zaruratsiz yig‘maslik; shartnoma ruxsat bergan minimal tekshiruv natijasi va hisobni bog‘lash ma’lumotini saqlash. Bu o‘z-o‘zidan barcha huquqiy majburiyatlardan ozod qilmaydi. Yakuniy huquqiy muvofiqlik xulosasi ushbu texnik reja bilan berilmaydi.

## To‘liq ochiq bandlar inventari

Quyidagi inventar amaldagi reja bilan moslashtiriladi; kataklar bu hujjat yaratilgani uchun yopilmaydi.

### 37 asosiy band

| Band | Holat | Qolgan shart | Mavjud dalil |
| --- | --- | --- | --- |
| M001 | Texnik qismi tayyor (lokal) | Uchala xizmatni Android va iOS qurilmalarida boshidan oxirigacha tekshirish. | Tasdiqlangan hudud bilan uchala xizmatda Toshkent va Chirchiq uchun narx olindi, Samarqand rad etildi. Vaqtinchalik bazada uchala xizmat uchun tungi bron, ish vaqtining tugash chegarasi va yopiq sanada boshlash qoidasi katalog va narx taklifi orqali solishtirildi. Production profilida jadval eski ilova yozuvlaridan keyin ham saqlanishi reliz sinovida tekshirildi. |
| M007 | Keyinga qoldirilgan | Hosted muhitda o‘lchash, tezlik, mavjudlik, RPO/RTO va infratuzilma budjetini kelishish. | Avvalgi juft o‘lchovda katalog p95 4,69 s dan 0,89 s ga tushdi. API qoidalariga mos yangi 167 e’lonli sinovda 1 000 hisob va 100 faol mijoz bilan p95 0,75 s, 5 829 so‘rov o‘tdi. |
| M009 | Keyinga qoldirilgan | Staging konfiguratsiyasi bilan haqiqiy build va hosted qabul. | Hosted build loopback taxalluslari va .invalid namuna domenini rad etadi. Production API porti 443. |
| M014 | Keyinga qoldirilgan | Firebase loyihasini egasi keyin ochadi. Provayder va haqiqiy qurilmadagi yetkazish sinovi qolgan. | Paynet TEST bazasi, sinov QR’i va tashqi push simulyatori tekshirildi. Bloklangan hisob va ovozsiz toifaga xabar yetkazilmaydi, avvalgi xabarlar qayta yuborilmaydi. |
| M024 | Keyinga qoldirilgan | Tashqi veb yo‘l, egasini qayta tasdiqlash, saqlash istisnolari va haqiqiy o‘chirish. | Ilovadan kelgan so‘rov faol bron yoki ochiq nizoda saqlanadi. Mijoz va enaga uchun shu murojaat majburiyat tugagach tekshiruvga o‘tadi. Support uning o‘rniga oddiy yopish amalini qo‘llay olmaydi. |
| M066 | Keyinga qoldirilgan | 4-noyabrda loyiha egasi yozma xulosa hozircha yo‘qligini bildirdi. Paynet Xolis orqali balans to‘ldirish va Momiq komissiyasi uchun chek talablari bo‘yicha mutaxassis xulosasi kutilmoqda. | 4-noyabrda balans yozuvlari va chekni o‘qish ruxsatlari bo‘yicha 4 ta backend testi, hamyon, tushum tarixi va chek bo‘yicha 14 ta Flutter testi o‘tdi. Ilova rozilik va chek talab qiladi. Tasdiq kutilayotgan so‘rovni takrorlash balansni oshirmaydi. |
| M078 | Keyinga qoldirilgan | Haqiqiy qurilmada tanlash, ijro, ruxsat va jarayon uzilishidan tiklash. | Mobil qoralamalar mustaqil tiklanadi; tasdiqlangan yuborishdan keyingi GET xatosi alohida ko‘rsatiladi va aynan o‘sha sana yangilanguncha yozish yopiq turadi. Xususiy playback/poster fayliga ruxsat fayl ochiladigan tranzaksiyada tekshiriladi. Bekor qilingan sessiya faylni olmadi. To‘liq va Range so‘rovida qisqargan playback fayli 503 qaytardi, asl fayl tiklangach ijro baytlari yana olindi. |
| M081 | Keyinga qoldirilgan | Push loyihasi, token ro‘yxati/lifecycle, ikki hisob va ikki qurilmada delivery. | Sessiya va provider chegaralari inventarda. |
| M082 | Keyinga qoldirilgan | Tashqi yuborish navbati, retry va deduplikatsiyani provider bilan tasdiqlash. | Bron, chat, parvarish, moliya va moderatsiya uchun tranzaksion ichki xabar sinovlari mavjud. |
| M083 | Keyinga qoldirilgan | OS ruxsatlari va push sozlamalari birga sinalishi kerak. | Serverdagi afzalliklar va tranzaksion ichki tarix izohi mobil testlarda. |
| M084 | Keyinga qoldirilgan | OS orqali fon/yopiq holatdan kirish, o‘chgan obyekt va login qabuli. | Ichki xabardan manbaga o‘tish va sessiya invalidatsiyasi testlangan. |
| M085 | Keyinga qoldirilgan | Provider yetkazish natijasi, retry va haqiqiy lock-screen qabuli. | O‘qish tasdig‘i asl ID, vaqt va umumiy hisobga bog‘langan. Sahifa ID lari qat’iy kamayishi tekshirildi. |
| M090 | Yakuniy qabul kutiladi | Qayta ko‘rsatish qarori: faqat administrator, D02 amalga oshirilgan. Huquqiy saqlash istisnolari va haqiqiy operator qabuli ochiq. | Oldingi apellyatsiya va dalil testlari, D02 rol/UI regressiyalari. |
| M092 | Qisman egasi voz kechgan / qabul kutiladi | MFA rad etilgan, kutilyotgan tanlov emas. Dastlab faqat egasi administrator. Haqiqiy hisob/ruxsat/server qabuli ochiq. | Support, moliya, moderatsiya va administrator ruxsat testlari mavjud; mavjud hisoblar o‘chirilmagan. |
| M097 | Yakuniy qabul kutiladi | Ikki yil va faqat admin o‘qishi tasdiqlangan. Huquqiy istisnolar, fizik tozalash va server himoyasi qabuli ochiq. | D05a–D05c: 6 toifa hisoboti, readonly audit, sahifalash va o‘zgarmas baza himoyalari lokal sinalgan. |
| M099 | Texnik qismi tayyor (lokal) | Bron moduli ishlaydigan Momiq serverida parallel yuklamadan so‘ng baza tanlovini asoslash. | 1 000 hisob va 10 ta joy uchun 100 parallel bron qabul qilish amali baza tranzaksiyalarida va ikki Gunicorn jarayoni orqali HTTP bilan tekshirildi. 10 ta komissiya yozildi, takroriy HTTP so‘rovlarida qoldiq o‘zgarmadi. |
| M102 | Texnik qismi tayyor (lokal) | Hamma obyekt va rol bo‘yicha hosted qabul hamda haqiqiy qurilmada sessiya almashishi. | Profil, eski yozishmalar, operator va enaganing top-up tafsilotida sessiya o‘qish tranzaksiyasida qayta tekshirildi. Noto‘g‘ri sessiya, boshqa qaror va takrorlangan credential rad etildi. 37 ta maxfiy o‘qish yo‘li sessiyasiz va yaroqsiz token bilan tekshirildi. Eski rol tugmasi va sessiya tiklanishidagi almashuv ikkala hisob uchun ham POST yubormadi. |
| M104 | VPS qabuli kutiladi | Media VPSda qoladi; object storage/CDN tanlash talabi bekor. Haqiqiy server sig‘imi, yo‘li, ruxsati va hajmga qarab cheklarni faylga ko‘chirish qarori ochiq. | D08: lokal disk oldindan tekshiruvi, video/chek hajm hisoboti; lease va yetim derivativ recovery dalillari saqlanadi. |
| M105 | Texnik qismi tayyor (lokal) | Qolgan fon ishlarining hosted restartdan keyingi davom etishi va tashqi xizmat uzilishi qabuli. | Profil versiyasi, chek va kredit takrorlari tekshirildi. Operator javobi va xabarni o‘chirishda commit uzilgach takrorlash sinovdan o‘tdi. Chrome’da ikki operator bilan profil tahriri parallel blokni saqladi. Bir maydon o‘zgargan bo‘lsa 409 qaytdi va qoralama formada qoldi. Ketma-ket yoki parallel bir xil blok so‘rovlari har bir haqiqiy o‘zgarish uchun bittadan tarix yozdi. |
| M107 | Keyinga qoldirilgan | Kalitlar uchun mas’ullar, rotatsiya, Android/iOS kutubxonalari va tashqi provayderlar shartlari ochiq. | Egasi 16 ta rasm, 17 ta SVG va bitta Momiq ikonkasi loyiha uchun yordamchi orqali yaratilganini bildirib, ulardan foydalanishni tasdiqladi. 34 ta fayl repodagi nusxasi bilan solishtirildi. Quicksand va Baloo 2 litsenziyalari ilovadan ochiladi. |
| M108 | Keyinga qoldirilgan | Qolgan toifadagi arxiv, qayta autentifikatsiya, haqiqiy o‘chirish, saqlash muddati, rozilik va backupdan qayta ochilishni to‘sish. | Hisob egasining profil JSON eksporti productionga chiqarildi. Enaga faylida uning o‘z xizmat turlari va narxlari ham bor. Mobil nusxada manzil, profil, xizmat va hayvon obyektlaridagi noma’lum ichki maydonlar chiqarib tashlanadi. Ilova va admin panelining sinov versiyasida faol bron yoki nizo bilan o‘chirish navbati tekshirildi. |
| M109 | Keyinga qoldirilgan | Egasi umumiy deploy lock ichidagi nazoratni server konsolida tekshirishni keyinga qoldirdi. | Uch repo main holati qayd etildi. Backend CI admin f474aaa nusxasini sinaydi. Ikkala deploy jarayoni jonli admin fayllarini sinalgan versiya bilan solishtiradi. |
| M110 | Keyinga qoldirilgan | Alohida stagingdan aynan sinovdan o‘tgan artefaktni productionga chiqarish. | Draft PR va testlangan backend/admin juftligi mavjud. |
| M111 | Keyinga qoldirilgan | Vakolatli serverda yangilangan deploy skripti bilan migration/rollback mashqi. | Rollback oldingi kodning schema mosligini va qaytgandan keyin xizmat javobini tekshiradi. |
| M113 | Keyinga qoldirilgan | Egasi systemd/nginx, firewall, TLS yangilanish timeri va fayl huquqlarini server konsolida tekshirishni keyinga qoldirdi. | Ommaviy domenlarda HTTPS va yo‘naltirish tekshirildi. Host hisoboti Linux testlaridan o‘tdi. |
| M114 | Egasi voz kechgan | Alohida operatsion backup talab qilinmaydi; bajarildi deb belgilash emas. Mavjud fayllar va deploy himoyasi o‘zgarmagan. | Avvalgi sintetik backup testlari tarixiy dalil, xizmat yoqilgani emas. |
| M115 | Qisman egasi voz kechgan / server qabuli kutiladi | Offsite tiklash mashqidan voz kechilgan; haqiqiy deploy rollback va operatsion qabul uchun server kirishi zarur. | Oldingi sintetik tiklash/moliya yarashtirish va vaqt chegarasi testlari saqlanadi. |
| M117 | Yakuniy qabul kutiladi | Mas’ul egasi, budjet $200/oy, yordam dushanba–shanba 09–18 va 3 ish kuni tasdiqlangan. Haqiqiy incident mashqi, xarajat va server limitlari ochiq. | D04 yordam matni, D08 lokal hajm/himoya vositalari va oldingi video trafik hisobi. |
| M122 | Keyinga qoldirilgan | Mahalliy sinov belgisi ko‘rinib turgan tasvir QA uchun saqlangan. Do‘kon uchun reliz tasvirlari, support/privacy/delete URL va review kirishi kerak. | Store review qoralamasida hisob o‘chirish murojaati sinov yo‘li yangilandi. iPhone 16 Pro simulatorining birinchi ochilish ekranida mijoz va enaga rollari tasdiqlandi. |
| M123 | Texnik qismi tayyor (lokal) | Barcha ekranlarda haqiqiy qurilmadagi screen reader, kontrast, klaviatura va OS ruxsatlari ochiq. | Foto shikoyati, rozilik izohi, katalog, profil va kirish xatolari uch tilda sinaldi. Katalog tugmalari hamda manzil formasidagi xaritada tanlash va saqlash 320 × 640 ekranda, 2× shrift bilan tekshirildi. |
| M124 | Texnik qismi tayyor (lokal) | Haqiqiy offline, fon va qurilma restartidan keyingi to‘liq oqimlar. | Noto‘g‘ri tasdiq yoki eskirgan sessiya chek qoralamasini o‘chirmaydi. Manzilni tahrirlashda hudud rad etilsa kiritilgan izoh formada qoladi. Eski profil jadval maydonini yubormaganida server avvalgi soatlarni saqlaydi. |
| M125 | Keyinga qoldirilgan | Reliz paketi, diagnostika symbol fayllari, foydalanuvchilarda minimal versiya va bosqichli pilot. | Android ARM64 va iOS simulator QA paketlarida ilova ID, versiya, build, minimal OS, native kutubxona va ikki shrift litsenziyasining xeshlari tekshirildi. |
| M128 | Keyinga qoldirilgan | Ikki qurilma va admin bilan bitta yakuniy E2E oqimi. | Alohida komponentlar fixture va CI’da ishlaydi. |
| M129 | Keyinga qoldirilgan | Real qurilmadagi muqobil oqimlar va siyosatga bog‘liq hisob amallari. | Rad, timeout, retry, begona hisob, qaror, no-show va komissiya holatlarida regressiyalar bor. |
| M130 | Texnik qismi tayyor (lokal) | Hosted deploy/DB, provider va storage uzilishi mashqi. | Lokal Linux’da Gunicorn ishchi jarayoni balans to‘ldirishda, bronni qabul qilishda va bekor qilishda uzildi. Ayni HTTP so‘rovini qaytarish har bir kredit, komissiya va qaytimni bir martadan yozdi. |
| M131 | Keyinga qoldirilgan | Haqiqiy Android/iOS qurilmalar matritsasi, mobil tarmoq va hosted yuklama sinovi. | Izolyatsiyalangan HTTP yuklama, katalog, media va xavfsizlik testlari bor. iPhone 16 Pro (iOS 18.6) simulatorida QA paketining birinchi ochilishi va jarayon yopilgach qayta ochilishi tasdiqlandi. [CI natijasi](https://github.com/umar200000/momiq_app/actions/runs/41190049621) |
| M139 | Keyinga qoldirilgan | Native kamera, galereya, provayder ilovasidan qaytish va real qurilmada qabul. | QR manbasi almashganda eski ko‘rinish yopiladi. Chek qoralamasi asl dalil bilan takrorlanadi. Enaga roli bekor bo‘lsa tushumlar ro‘yxati ochilmaydi. Chek va tarix javobini uzatish paytida ikkinchi ulanish bazaga yozishi tekshirildi. |

### Avval alohida qoldirilgan 17 band

- [ ] M006 — MyID orqali tekshirish talabini saqlash: integratsiya kelishuv tugagach yakuniy bosqichda; tekshirish/moderatsiya alohida holatlar, testga haqiqiy MyID tasdig‘i berilmaydi.
- [ ] M008 — Local, staging va production konfiguratsiyalarini ajratish: URL, baza, storage, push, SMS va payment kalitlari aralashmaydi; staging mavjudligi amalda tekshiriladi yoki yaratiladi.
- [ ] M016 — Haqiqiy SMS kodini so‘rashni ulash: telefon normallashtiriladi, challenge yaratiladi, provider natijasi va yuborish xatosi foydalanuvchiga to‘g‘ri ko‘rsatiladi.
- [ ] M017 — OTP tekshirishni server boshqarishi: kodning amal muddati, bir martalik ishlatilishi, urinish limiti va xavfsiz saqlanishi bor; noto‘g‘ri/eskirgan/qayta ishlatilgan kod rad etiladi.
- [ ] M018 — Qayta SMS yuborish va suiiste’mol cheklovlarini ulash: telefon/IP bo‘yicha limit, kutish vaqti va xarajat nazorati; ekrandagi taymer server holatiga mos keladi.
- [ ] M019 — Umumiy 111111 kodini production oqimidan chiqarish: test mexanizmi faqat belgilangan sinov muhitida ishlaydi; release va deploy tekshiruvi test login yoqilganini to‘sadi.
- [ ] M023 — Telefon almashtirish va hisobni tiklash oqimini belgilash: egalik qayta tekshiriladi, dublikat hisob va raqam qayta berilishi holatlari boshqariladi, muhim o‘zgarish sessiyalarga ta’sir qiladi.
- [ ] M038 — MyID integratsiyasini yakuniy bosqichda bajarish: kelishuv/kalitlardan keyin callback, takroriy javob, rad/timeout, foydalanuvchiga bog‘lash va minimal hujjat saqlash tekshiriladi; hozir test chegarasi ajratiladi, integratsiya boshlanmaydi.
- [ ] M042 — MapKit va geokodlash sozlamalarini tugatish: muhit/ilova bilan cheklangan kalit, kvota va provider xatosi; kalit yo‘qligi sahifani yiqitmaydi.
- [ ] M055 — Boshlash va yakunlashni ulash: hayvonni topshirish/qabul qilish tasdig‘i, vaqt chegaralari va rol huquqlari; nizoli holat avtomatik yakunlanmaydi.
- [ ] M091 — Foydalanish shartlari, maxfiylik, bekor qilish va hamjamiyat qoidalarini tayyorlash: biznes egasi tasdiqlaydi, versiya/rozilik qayd etiladi; shaxsiy ma’lumotlar va hududiy talablar mutaxassis bilan tekshiriladi.
- [ ] M100 — Versiyalangan migratsiya va eski ma’lumotni ko‘chirishni joriy etish: backup, dry-run, idempotency va moslik; JSON/draft/demo yozuvlari real hisoblarni yo‘qotmasdan ko‘chadi.
- [ ] M116 — Monitoring va xato hisobotlarini ulash: uptime, xato ulushi, kechikish, disk/RAM/DB lock, navbat, SMS/payment/storage xatosi va mobil crash; mas’ulga amaliy signal keladi.
- [ ] M119 — Yakuniy bosqichda Android release signing va AAB tayyorlash: hozir signing o‘rnatilmaydi; oxirida debug signing almashtiriladi, kalitlar egaga tegishli va xavfsiz saqlanadi, release real qurilmada sinaladi.
- [ ] M120 — iOS relizini tayyorlash: hozir Mac/macOS CI orqali kod va simulator mosligi; signing/provisioning, APNs entitlement, archive va real iPhone/TestFlight tekshiruvi yakuniy bosqichda bajariladi.
- [ ] M121 — Nashr kunidagi store talablarini tekshirish: target API, native kutubxona mosligi, SDK privacy deklaratsiyalari, Data safety/App Privacy, account deletion, yosh reytingi va kontent moderatsiyasi.
- [ ] M132 — Pilot va chiqarish qarorini rasmiylashtirish: test hisoblari ajratilgan, muhim xatolar yopilgan, providerlar production rejimida, backup/monitoring/support ishlaydi; biznes egasi haqiqiy oqimni qabul qiladi.
