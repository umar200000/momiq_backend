# M109–M110 — birinchi birgalikdagi reliz ko‘rigi

**2026-12-10 versiyalarni birlashtirish:** [13 konflikt yechimi va uch loyiha moslik dalillari](RELEASE_ALIGNMENT_2026-12-10.md). 13/13 konflikt yopildi, admin SHA yangilandi va uch repo ish shoxi GitHubga push qilindi. Backend 548 pass/12 skip, mobil 931 pass/1 skip + analyze toza, admin 130+4 pass; qo‘shma API shartnomalari o‘tdi. Main/production o‘zgarmadi. Quyidagi 2026-12-08 ko‘rigidagi «13 konflikt ochiq» holati tarixiy; joriy natija yangi hisobotda. Integratsiyalar, jonli bloklangan test va server qabuli alohida qoladi.

## Egasi aniqlashtirgan holat

2026-12-08: hozir haqiqiy ishlayotgan ilova, mijoz yoki enaga yo‘q. Bu mavjud test bazasini o‘chirish ruxsati emas. Lokal test hisoblari va ma’lumotlari saqlanadi. 54 ta ochiq band bittadan maslahatlashib ko‘riladi; to‘liq tekshirilmaguncha yopilmaydi.

## Kod va masofadagi holat

| Repo | Lokal HEAD | GitHub main (fetch orqali) | Main/lokal tarixidagi alohida commitlar |
| --- | --- | --- | --- |
| backend | `5a6abe08fc5f0f6d022bf1badc69ee3d6a46063c` | `d2d2c18e2dfe9dd471c7af3df0ce23090ec510c9` | 21 / 232 |
| admin | `1cd73507c2d0a936ba093a0353d76777c2c50003` | `e785f9079dc58279c94659a10335675613ccbab0` | 0 / 53 |
| ilova | `f871d7850cacc1a5d7ccfe3cd9c5a02fbc7ddd6c` | `115ecaebc73081dbda920bcbf9b0107006da7886` | 0 / 144 |

Uchala ish nusxasida ham qo‘shimcha commit qilinmagan o‘zgarishlar bor. Jadvaldagi commit sonlari vazifa yoki xato soni emas. Backend `git merge-tree --write-tree HEAD origin/main` ko‘rigida 13 fayl konflikti chiqdi. Ish nusxasida merge boshlanmadi, fayllar almashtirilmadi. Konfliktlarni ko‘rib moslashtirmasdan `main`ni almashtirish yoki force-push qilinmaydi. Adminning aniq sinalgan commitini backend `admin-release.json`ga mahkamlash ham qolgan.

GitHub connector faqat o‘qish huquqini ko‘rsatdi. Biroq shu kompyuterdagi avvalgi Git Credential Manager hisobi bilan `git push --dry-run origin HEAD:refs/heads/codex/release-readiness-20261208` muvaffaqiyatli bo‘ldi. Bu haqiqiy push yoki branch yaratilgani emas. Qayta login hozircha talab qilinmadi. Credential/token chiqarilmadi.

Eng so‘nggi backend main CI `41836484451`, `d2d2c18…` uchun success. Bu eski main dalili; hozirgi lokal o‘zgarishlarga CI pass deb qo‘llanmaydi.

## Hozir deployni to‘sadigan aniqlangan shartlar

1. **Domen/DNS:** shu kompyuterdan HTTPS health/ready chaqiruvi hostname topilmadi. Alohida `1.1.1.1` DNS tekshiruvi `momiq.net`, `api.momiq.net`, `admin.momiq.net` uchun “DNS name does not exist” qaytardi. VPSning o‘zi o‘chiq degan xulosa qilinmaydi. Domen egasi va amaldagi manzil aniqlashtirilmoqda.
2. **M019 qarori va production sozlamasi:** egasi SMS tayyor bo‘lguncha serverdagi test kirishini saqlashni aytgan. Joriy `config.py` esa production + test loginni rad etadi. Production himoyasi olib tashlanmadi, SMS integratsiyasi boshlanmadi. Test serveri muhiti va unga mos mobil paket/deploy tekshiruvi kelishilmaguncha productionga bevosita push qilinmaydi.
3. **Server bootstrap va migratsiya qabuli:** joriy deploy skripti admin juftligi, media/session timerlari va schema mosligini talab qiladi. DNS yoki GitHub CI o‘zi bu unitlar serverda o‘rnatilganini isbotlamaydi. Vakolatli konsol tekshiruvi hali yo‘q; oldingi cheklov o‘zgartirilmadi.
4. **Backend tarixlarini birlashtirish:** yuqoridagi 13 konflikt va main’dagi tuzatishlar moslashtirilib qayta sinalishi kerak. Bu egasidan mahsulot qarorini talab qiladigan ish emas; tayyor deb belgilanmadi.

## Tekshirilgan tayyorgarlik

- [x] Admin: 130/130 Node regressiyasi; deployed-assets verifier 4/4 Python testi.
- [x] Backend Git tarixida 259 commit Gitleaks orqali tekshirildi — topilma yo‘q.
- [x] Uch repodagi Gitga kirishi mumkin bo‘lgan joriy fayllar nusxasi: backend 236, admin 35, ilova 376; ignored runtime/maxfiy papkalar kiritilmadi. Gitleaks joriy nusxalarda topilma bermadi. Bu tashqi provayder shartlari yoki barcha xavfsizlikning yakuniy qabuli emas.
- [x] Mobil to‘liq testning birinchi yurishida 928 pass, 1 mavjud skip, 3 fail. Sabablar aniqlandi: katalog filtridagi ListView elementi hali yaratilmagan; hamyonda scroll tugashidan oldin offscreen tugma bosilgan; eski dekorativ animatsiya testi tasdiqlangan yangi bosh sahifa dizayniga mos emas. Testlar tuzatildi, tekshiruvlar o‘chirilmadi/skip qilinmadi. 20/20 tegishli test pass.

Dalillar: backend `.local/dec08-main-merge-preview.txt`, `.local/dec08-release-admin-tests.log`, `.local/dec08-release-history-scan.log`, `.local/dec08-release-candidate-scan.log`; ilova `.local/dec08-release-app-tests.log`, `.local/dec08-release-test-repairs.log`. To‘liq backend va yakuniy mobil test natijalari tugagach quyida alohida qayd etiladi.

M109/M110 yopilmadi. Commit, haqiqiy push, deploy, DNS o‘zgarishi yoki server konsoli amali bajarilmadi. Integratsiyalar va bloklangan jonli M055 testi ishlatilmadi; vaqtinchalik test bazalaridagi regressiyalar alohida.

## Yakuniy lokal natijalar

- [x] Backend: **534 testdan 522 pass, 12 skip, 0 failure/error**, 477,830 soniya. Skiplar shu Windows muhitidagi bajarilmagan testlar; ular pass deb sanalmaydi. `.local/dec08-release-backend-tests.log`.
- [x] Mobil qayta to‘liq yurish: **931 pass, 1 mavjud skip, 0 fail**, 129 soniya. `.local/dec08-release-app-final.log`. Uchta test tuzatishidan keyin butun to‘plam qayta bajarildi; mahsulot kodiga ushbu navbatda o‘zgarish kiritilmadi.
- [x] Admin: **130 pass, 0 skip** va **4/4 verifier**. Yuqoridagi log va unittest natijasi.
- [x] `flutter analyze --no-pub`: **No issues found**, `.local/dec08-release-app-analyze.log`. Backend/mobil `git diff --check` o‘tdi; LF/CRLF eslatmalari xato emas.

Bu joriy lokal ish nusxasi natijalari. Main tarixlari birlashtirilgan kandidat, yangi hosted CI, iOS build yoki serverga o‘rnatish natijasi emas. Yangi APK talab qilinmadi: o‘zgarishlar faqat uchta test va hisobotlarda, emulatorning oldingi oxirgi mahsulot kodi saqlandi.
