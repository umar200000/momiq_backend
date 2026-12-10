# J03 — mijoz ekranlari va tugmalar

2026-12-03. Doira: mijoz ekranlaridagi zich joylashuvni yaxshilash va mavjud lokal oqimlarni tekshirish. Bloklangan/deferred xizmat lifecycle sinovi va integratsiyalar bu ishga kirmaydi.

## Tuzatilganlar

- [x] Mijoz bosh sahifasi va tablaridagi qidiruv/matn ustiga chiqadigan dekorativ jonivor animatsiyasi o‘chirildi. Statik bannerlar saqlandi.
- [x] Katalogda sarlavha/izoh, qidiruv, xizmat chiplarining qatorlari va natijalar orasiga bo‘shliq qo‘shildi. Enaga kartasida reyting/masofa, ma’lumot va narx ajratildi.
- [x] Enaga profilida ism/reyting/tajriba, tavsif/xizmat va narx/tugma orasidagi masofalar yaxshilandi. Filtrda hayvonlar soni, tasdiq, narx va masofa bo‘limlari bir-biridan ajratildi.
- [x] Profilning rejim almashtirish/chiqish amallari «Hisob boshqaruvi» sarlavhasi ostida ajratildi. Mavjud profil/hayvon/manzil kartalarining qulay joylashuvi saqlandi.
- [x] Topilgan navigatsiya nuqsoni: «Bildirishnomalar» ham «Til» nomli aralash sahifani ochardi. Endi profilning ikki tugmasi tegishli alohida ekranlarni ochadi; saqlash va sessiya himoyalari saqlandi.
- [x] Bo‘sh katalogda bosh sahifaning «Tavsiya etilgan enagalar» qismi izohsiz qolardi. Endi bo‘sh natija uchun aniq xabar chiqadi; yuklash xatosi bo‘sh natija sifatida ko‘rsatilmaydi.

## Avtomatik va vizual tekshiruvlar

- [x] 153 tegishli Flutter testi o‘tdi. Qamrov: customer flow/home lifecycle/home design/preview, catalog discovery, settings session boundary, customer form lifecycle/gallery navigation/address form, booking composer/primary source, conversation.
- [x] Yangi regressiyalar: profilning ikki sozlama tugmasi kerakli ekranni ochishi va ortga qaytishi; bo‘sh katalogni yuklash xatosidan farqlash.
- [x] Katalog sanalari/filtrlari 320×640, 2x matn va uch tilda mavjud testlarda o‘tdi. Butun mahsulot test to‘plami qayta yugurtirilmadi.
- [x] `flutter analyze`: `No issues found`. `git diff --check` o‘tdi.
- [x] Widget preview orqali ma’lumotli enaga kartasi va enaga profili vizual ko‘rildi: `build/customer-home-cards-preview.png`, `build/customer-sitter-preview.png`. Bular fixture ma’lumotlari, jonli enaga arizalarini tasdiqlash emas.

Dastlabki 5 test xatosidan 4 tasi tugmani pastki navigatsiya ostida bosishga urinish, bittasi oldingi sana validation snackbarining yangi filtr ekranini to‘sishi edi. Testlar markazga aylantirish/animatsiya tugashini kutish va oldingi ScaffoldMessenger’ni unmount qilish bilan to‘g‘rilandi; qayta sinov 153/153 o‘tdi. Bu testlar o‘chirilmadi yoki skip qilinmadi.

Loglar: ilova `.local/j03-tests.log`, `.local/j03-analyze.log`, `.local/j03-preview.log`. Dastlabki native dalillar backend `.local/j03-home-before.png`, `.local/j03-profile-before.png`, `.local/j03-catalog-before.png`.

## Yangi paketdagi native tekshiruv

Tekshiruv 3-dekabrda boshlandi, native qismi 4-dekabr 00:02 (Toshkent) yakunlandi.

- [x] Yangi APK `f871d78-local-20261203-185612`, package `net.momiq.app`, `emulator-5554` ga o‘rnatildi. O‘rnatilgan hash manifest bilan bir xil: `3D9BDB5336BACA10700922FAAAACD36FBF9462D4D71E7213220D6BDC42463F17`. Cold start first frame `1443 ms`.
- [x] Bosh sahifa → katalog → filtr → Mushuk → Natijalarni ko‘rsatish → katalog ishladi. Qidiruv filtrini tozalash bosildi. Sana oynasi ochildi; sanasiz natija so‘ralganda tushunarli validation xabari chiqdi; ortga qaytish ishladi.
- [x] Buyurtmalar tabi mavjud hisob tarixini ko‘rsatdi. Kutilayotgan filtri bo‘sh natijani alohida kartada chiqardi. Ushbu ikki rolli hisobning tarixini rejim bo‘yicha ajratish o‘zgartirilmadi.
- [x] Chatlar → mavjud TEST suhbat → ortga qaytish ishladi; xabar matni va yozish maydoni ko‘rindi. Yangi xabar yuborilmadi.
- [x] Profil → Bildirishnomalar faqat uchta bildirishnoma sozlamasini, Profil → Til faqat uchta tilni ochdi. Sarlavhalar va ortga qaytish to‘g‘ri. Afzalliklar o‘zgartirilmadi.
- [x] Mening hayvonlarim → mavjud TEST hayvonni tahrirlash → ortga; Manzillarim → Manzil qo‘shish → ortga ishladi. Maydonlar o‘qildi, saqlash/arxivlash bajarilmadi. Xarita integratsiyasi ochilmadi.
- [x] Profil → Yordam → Ilova va ulanish yangi buildni va `http://127.0.0.1:8081/api`, instance `8f57107916202d25` bilan ulanishni ko‘rsatdi.
- [x] Ilova joriy foydalanuvchining mijoz bosh sahifasida ochiq qoldirildi. Lokal admin/backend ishlashda davom etadi; ularga kod yoki ma’lumot mutatsiyasi qilinmadi.

Native dalillar: backend `.local/j03-catalog-after.png`, `.local/j03-notifications.png`, `.local/j03-language.png`, `.local/j03-build-info.png`, `.local/j03-home-after.png`.

Chegara: lokal katalogda xizmatga tayyor enaga chiqmagani uchun ma’lumotli enaga profili va bron formasining tekshiruvi widget/API fixture testlari bilan cheklangan; yangi paketda jonli bron yaratildi deb hisoblanmaydi. Barcha tugmalar/butun mahsulot xatosiz degan xulosa chiqarilmaydi. M055 va boshqa bloklangan/deferred ishlar ochilmadi, productionga push/deploy qilinmadi. J03 ning yuqorida ko‘rsatilgan UI tuzatishlari va tekshiruvlari yakunlangan; katta production bandlari soni o‘zgarmaydi.
