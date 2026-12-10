# J01 — enaga bosh sahifasini soddalashtirish

2026-12-03. Egasi bosh sahifadagi zich joylashuv va buyurtma bo‘lmasa ham 0/0/0 ko‘rsatkichlari chiqishini tuzatishni so‘radi.

- [x] Buyurtma bo‘lmaganida bitta «Hozircha buyurtma yo‘q» holati ko‘rsatiladi. Yangi so‘rov, faol hayvon va nizo sonlari faqat noldan katta bo‘lsa chiqadi.
- [x] Bo‘sh bugungi/yaqin buyurtma kartalari yashirildi. Haqiqiy buyurtmalar balans va e’lon kartalaridan oldinga ko‘chirildi. Qabul qilingan kelajak buyurtmasi, faol parvarish soni 0 bo‘lsa ham yashirilmaydi.
- [x] Takroriy «Xush kelibsiz» banneri olib tashlandi; sarlavha ostida «Bugungi ishlaringiz». Kartalar orasida 20 px, ichida 20 px joy; yengil sirt, yumaloq burchaklar, bo‘lim ikonkalari va e’lon holati belgisi qo‘shildi.
- [x] Balans alohida yirik ko‘rsatiladi; 15 000 so‘mlik qoida saqlanadi. Profil tafsilotlari ochiladigan bo‘limga ko‘chirildi. Bosh sahifada matn ustiga chiqadigan jonivor animatsiyasi o‘chirildi; statik kichik tasvir saqlandi.
- [x] Loading/error holati bo‘sh buyurtma deb ko‘rsatilmaydi. Eskirgan ma’lumot ogohlantirishi, yangilash va hisob almashish himoyasi saqlandi.
- [x] 17 tegishli Flutter testi o‘tdi: dashboard, home, sitter application. Jumladan 320×640 ekran/uch til, bo‘sh holat, kelajak buyurtmasi, yuklash/xato/qayta urinish va bo‘lim havolalari. `flutter analyze`: No issues found. `git diff --check` o‘tdi.
- [x] Yangi lokal APK `f871d78-local-20261203-131755` yig‘ilib emulatorga o‘rnatildi; o‘rnatilgan hash manifest bilan solishtirildi, cold start va haqiqiy bo‘sh bosh sahifa vizual ko‘rildi. Balansni ochish → qaytish, e’lonlar → bosh sahifa, profil tafsilotini ochish tekshirildi.

Dalillar: backend `.local/j01-home-before.png`, `.local/j01-home-after.png`; ilova `.local/j01-home-tests.log`, `.local/j01-analyze.log`, `.local/j01-preview.log`, `.local/preview-launch.json`.

Emulator yangi bosh sahifada ochiq qoldirildi. Server ma’lumotlari va biznes qoidalari o‘zgartirilmadi; bloklangan/deferred integratsiyalar ochilmadi. Buyurtmali ko‘rinish widget testida tekshirildi, yangi jonli buyurtma yaratilmagan. Bu foydalanuvchi so‘ragan UI vazifasi, katta production bandlari kamaytirilmaydi.
