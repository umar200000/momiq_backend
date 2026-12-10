# J02 — enaganing qolgan ekranlari: joylashuv va tugmalar

2026-12-03. Egasi bosh sahifadan keyin boshqa ekranlardagi zich joylashuvni tartibga keltirish va tugmalarni tekshirishni so‘radi. Quyidagi tekshiruv lokal backend va yangi Android paketga tegishli.

## Bajarilgan o‘zgarishlar

- [x] Buyurtmalar: filtr qatorlari orasiga joy qo‘shildi. Har buyurtma alohida kartada; holat, mijoz/xizmat, sana, hayvon, narx va buyurtma raqami ajratildi. Bo‘sh natija alohida kartada.
- [x] Chatlar: suhbatlar alohida kartalarga ajratildi; ism, xizmat va oxirgi xabar orasidagi masofa kengaytirildi. O‘qilmagan xabar belgisi saqlandi.
- [x] E’lonlar: sarlavha, yangilash tugmasi va xizmat kartalari orasidagi masofa kengaytirildi. Kartaning ichki bo‘shlig‘i 20 px, kartalar orasi 20 px.
- [x] Profil: ism/rasm va balans yuqoriga, profil menyulari keyinga, rejim almashtirish va chiqish amallari «Hisob boshqaruvi» bo‘limiga joylandi. Takroriy banner olib tashlandi.
- [x] Balans: balans/qoidalar, Paynet QR/chek formasi, to‘ldirish so‘rovlari va harakatlar tarixi alohida kartalarga ajratildi. Sonlar o‘qilishi uchun minglik ajratgich qo‘shildi: `1 000 000 so‘m`. Bo‘sh so‘rov/tarix uchun aniq matn qo‘shildi.
- [x] Matn ustiga chiqishi mumkin bo‘lgan dekorativ jonivorlar enaganing barcha asosiy tablarida o‘chirildi. Mavjud statik tasvir va fon saqlandi.

## Tekshiruv

- [x] 108 tegishli Flutter testi o‘tdi: sitter home/profile/application, booking controller/primary source, conversation/chat source, wallet/receipt source, listing UI/preview. Uchala xizmat formasi kichik ekran va uch tilda tekshirildi. Butun repo suite qayta bajarilmadi.
- [x] `flutter analyze`: `No issues found`.
- [x] `git diff --check` o‘tdi.
- [x] Yangi APK yig‘ildi, o‘rnatilgan SHA256 manifest bilan solishtirildi, cold start o‘tdi. Ilova ichidagi «Ilova va ulanish» ham aynan yangi buildni va backendga ulanishni ko‘rsatdi.
- [x] Native: Buyurtmalar → Kutilayotgan (bo‘sh natija) → Tarix (bekor qilingan TEST buyurtmalar) → tafsilot → ortga → Tozalash (Barchasi) ishladi.
- [x] Native: Chatlar → mavjud TEST suhbat → ortga ishladi, eski xabar ko‘rindi. Yangi xabar yuborilmadi.
- [x] Native: Profil → tahrirlash, ish jadvali, mijozlar fikrlari, bildirishnomalar, yordam, til va har biridan ortga qaytish ishladi. Ma’lumot/afzalliklar saqlab o‘zgartirilmadi; chiqish/rejim almashtirish bu safar bosilmadi.
- [x] Native: Balans ochildi, to‘g‘ri guruhlangan summa va tarix ko‘rindi; QR ochish → chek formasigacha aylantirish → o‘zim yaratgan bo‘sh TEST qoralamasini bekor qilish → yangilash ishladi. Chek va pul yuborilmadi, qoralama qolmadi.
- [x] Native: E’lon tabida «Admin tasdig‘i kutilmoqda» va holatni yangilash ishladi. Joriy hisob tasdiqlanmaganligi sabab e’lon kartalari bu hisobda ochilmadi; tasdiqlangan holatning ko‘rinishi widget preview/test orqali tekshirildi. Hisobni avtomatik tasdiqlash bajarilmadi.

## Paket va dalillar

- Build: `f871d78-local-20261203-184124`; package `net.momiq.app`; device `emulator-5554`.
- SHA256: `2ED73B627E4FC18495566447E5578C3228211A8A1B0F2EFF1E3B349BC9F202B0`.
- Cold start first frame: `1246 ms`. Backend `http://127.0.0.1:8081/api`, instance `8f57107916202d25`.
- Ilova loglari: `.local/j02-ui-tests.log`, `.local/j02-analyze.log`, `.local/j02-preview.log`, `.local/preview-launch.json`.
- Backenddagi vizual dalillar: `.local/j02-bookings.png`, `.local/j02-chats.png`, `.local/j02-profile.png`, `.local/j02-profile-bottom.png`, `.local/j02-wallet.png`, `.local/j02-build-info.png`.
- Ilovadagi e’lon widget preview: `build/listings-preview.png` (native tasdiqlangan hisob sinovi emas).

Yangi paket joriy foydalanuvchining bosh sahifasida ochiq qoldirildi. J02 UI vazifasi bajarildi; bu barcha tugmalar yoki butun mahsulot xatosiz degan xulosa emas. Bloklangan xizmat lifecycle testi, integratsiyalar, server/staging va boshqa keyinga qoldirilgan bandlar ochilmadi. Productionga push/deploy qilinmadi; katta production bandlarining soni o‘zgarmaydi.
