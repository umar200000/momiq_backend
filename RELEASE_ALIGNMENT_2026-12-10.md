# Uch loyiha versiyalarini moslashtirish — 2026-12-10

Foydalanuvchi topshirig‘i: backenddagi 13 konfliktni hal qilish, uch loyiha versiyasini birga tekshirish. Integratsiyalar va avval bloklangan ishlar bu bosqichga kirmaydi.

## Saqlangan versiyalar

Uchala repoda ish shoxi: `codex/reconcile-release-20261210`. Oldingi `codex/production-foundations` tarixi saqlandi; mavjud lokal o‘zgarishlar avval alohida commitlarga yozildi. Reset, force-push yoki test bazasini o‘chirish bajarilmadi.

| Loyiha | Tekshiriladigan kod commit |
| --- | --- |
| Backend | `8d87b0fbfc23bee3998c29c0b715bdf89b546bbd` — ikki ota commitli merge |
| Admin | `0e5baa45828daa64c652a6069601eff45e290614` |
| Ilova | `c5f5544f6c642f1e485329aa7df8d31d82bfd9c2` |

Jadvaldagi backend SHA sinovdan o‘tgan dastur kodining merge commitidir; undan keyingi hisobot commitlari faqat ro‘yxat/hujjatlarni yangilaydi.

Backend `admin-release.json` aynan yuqoridagi admin commitiga bog‘langan, contractVersion=1. Mobil API qobiliyatlari va joriy Dart validatorlari sintetik backend javoblari bilan tekshirildi. Bir xil commit raqamini uch repoga qo‘yish talab qilinmaydi; muhim mezon — aniq manba va o‘zaro API mosligi.

Backendga qo‘shilgan server tarixi: `origin/main` = `d2d2c18e2dfe9dd471c7af3df0ce23090ec510c9`. Birlashtirgandan keyin `origin/main...HEAD` = **0 / 234**: main-only commit qolmadi. Admin/app main tarixi oldindan lokal ish shoxlarining ajdodi edi.

## Bajarilgan qismlar

- [x] RA01 — uch loyihadagi mavjud ishlar yo‘qotilmasdan commit qilindi.
- [x] RA02 — backendning 13/13 konfliktli fayli ko‘rib chiqildi, birlashtirildi; unmerged indeks yozuvi va konflikt markeri qolmadi.
- [x] RA03 — backend aniq admin SHA’ga bog‘landi; reliz shartnomasi tekshirildi.
- [x] RA04 — admin testlari: 130 Node + 4 Python; mobil: 931 pass, 1 mavjud opt-in skip; analyzer toza; 22 build-vositasi testi o‘tdi.
- [x] RA05 — 12 admin yozish yo‘li bo‘yicha 14 HTTP fixture testi va 20 Node shartnoma testi o‘tdi; mobilning 7 javob turi qabul qilindi, begona murojaat rad etildi.
- [x] RA06 — yakuniy backend: **560 test, 548 pass / 12 mavjud muhit skip / 0 failure/error**, 407.070 soniya. Hech bir yangi skip qo‘shilmadi; Windowsda bajarilmagan platforma sinovlari Linux CI qabuli sifatida ko‘rsatilmaydi.
- [x] RA07 — uch repo tarixi va Gitga kiritiladigan manba fayllarida gitleaks maxfiy ma’lumot topmadi; runtime paket bog‘liqliklari toza.
- [x] RA08 — uchala kod commit GitHubdagi `codex/reconcile-release-20261210` shoxiga yuborildi va `git ls-remote` bilan aniq SHA tekshirildi. Main shoxlari o‘zgarmadi; auto-deploy boshlanmadi.

RA bandlari M109/M110 ichidagi bajarish dalillari; ular 13 ta yangi mahsulot vazifasi emas. Serverdagi yakuniy qabul bo‘lmagani sabab M109/M110 to‘liq yopilmadi, masterdagi ota bandlar sun’iy kamaytirilmadi.

## 13 konflikt qanday hal qilindi

| Fayl | Birlashtirish qarori |
| --- | --- |
| `.gitattributes` | Deploy skriptlari va chegaralar LF qoidalari saqlandi. Eski `export-subst` o‘rniga joriy `.release-sha` mexanizmi qoldi. |
| `.github/workflows/deploy.yml` | Manifestdan admin SHA olish saqlandi; haqiqiy Gunicorn log formati tekshiruvi qo‘shildi. Deploy yakunida aynan sinovdan o‘tgan admin baytlari va tasdiqlangan hudud xeshi tekshiriladi. |
| `gunicorn.conf.py` | Ikkala tomondagi bir xil xavfsiz status/hajm/davomiylik formati saqlandi. |
| `media_validation.py` | Bounded Pillow tekshiruvi va katalog rasmlaridan EXIF/GPS olib tashlash saqlandi. |
| `profile_export.py` | Egaga tegishli maydonlar, narxlar, buzilgan eski kolleksiyalar va cheksiz sonlardan himoya saqlandi; mavjud tranzaksiya ichida ikkinchi BEGIN ochilmaydi. |
| `request_logging.py` | Maxfiy maydonlarsiz log; yangi `storage_busy` natijasi saqlandi. |
| `requirements.txt` | Hash bilan mahkamlangan lock + majburiy hash va binary wheel qoidalari birlashtirildi. |
| `server.py` | Yangi rol/revision/audit/enaga tasdig‘i va sog‘lomlik mexanizmlari saqlandi. Login body limiti, favorites limiti va xato javobida aloqa uzilishi himoyasi qo‘shildi. |
| `sitter_availability.py` | Eski null/omitted kalendarni saqlash bilan birga yangi bron sanasi va olib kelish/ketish soatlari qoidalari saqlandi. |
| `test_api.py` | Serverdagi revocation, parallel chat, manzil, Unicode va operator tahriri regressiyalari yangi revision/sabab/pagination shartnomasiga moslashtirildi. Bir xil eksport testi takroran sanalmadi. |
| `test_media.py` | Xavfsiz dekodlash va EXIFsiz hosila rasmlar testi saqlandi. |
| `test_request_json.py` | Kichik body limiti login va yangi hisob amallarining hammasiga tekshiriladi. |
| `test_wsgi.py` | Video stream/query testlari bilan serverdagi cookie, origin, parallel login, SQLite busy, revocation va disconnect regressiyalari birlashtirildi. |

Avtomatik birlashgan qismlar ham ko‘rildi: eski health/ready va release SHA yozuvlari yangi mexanizmni bosib ketmasligi tekshirildi. `test_message_restart.py` yangi majburiy o‘chirish sababi bilan ishlaydi; COMMIT oldi/keyingi jarayon uzilishi va takror so‘rov faqat vaqtinchalik test bazasida sinaladi.

Eski `deploy/verify_release.py` alohida eskirgan nusxa sifatida qoldirilmadi: uning origin, uzun URL va 32/33 query mezonlari joriy `deploy_smoke.py`ga o‘tkazildi. Yangi tekshiruv barcha admin JS/CSS bog‘liqliklarini, dinamik build belgisini va aniq manba baytlarini qamraydi. Originni tashlab yuboradigan yoki uzun URL’ni qabul qiladigan proxy uchun salbiy testlar qo‘shildi.

## Birlashtirish paytida tuzatilgan regressiyalar

1. Xato javobini yuborayotganda mijoz aloqa uzsa, istisno tashqariga chiqib ketmasdan bitta maxfiy ma’lumotsiz `disconnected` log yoziladi.
2. Oldin saqlangan takroriy ID’li manzil profilning boshqa maydonini tahrirlashga to‘sqinlik qilmaydi. Har bir tarixiy nusxa faqat bir marta moslashtiriladi; yangi/tahrirlangan manzilning ID’si noyob va hududi to‘g‘ri bo‘lishi shart.
3. Eski testlarning sababsiz/revisionsiz admin tahriri yangi API’da ataylab qabul qilinmaydi. Testlar eski himoyasiz xatti-harakatni qaytarmasdan yangi shartnomaga moslashtirildi.

## Tekshiruv dalillari

Loglar backendning ignore qilingan `.local/` katalogida:

- `dec10-backend-full.log` — yakuniy backend suite.
- `dec10-admin-tests.log`, `dec10-admin-verifier.log` — panel va asset verifier.
- `dec10-app-tests.log`, `dec10-app-analyze.log`, `dec10-app-tool-tests.log` — mobil va build vositalari.
- `dec10-admin-contracts.log`, `dec10-mobile-contracts.log` — uch repo orasidagi haqiqiy sintetik HTTP javoblari.
- `dec10-candidate-secret-scan.log`, `dec10-history-momiq_*.log` — maxfiy ma’lumot skanlari.
- `dec10-merged-history-scan.log` — yakuniy merge tarixi, maxfiy ma’lumot topilmadi.
- Uch deploy shell skripti `bash -n`, barcha admin JS modullari `node --check` orqali o‘tdi; uch repo `origin/main` tarixi o‘z ichiga olingani tekshirildi.
- `dec10-runtime-lock.log` — runtime lock o‘rnatish rejasining tekshiruvi; `pip check` toza.

## Shu bosqich yopmaydigan qismlar

Keyingi bosqich: [aniq commitlarda ishga tushirilgan hosted CI va iOS build/startup natijalari](CI_RELEASE_CHECKS_2026-12-10.md). Quyidagi chegara versiyalarni birlashtirish tugagan paytdagi holat; keyingi CI dalili o‘sha alohida hisobotda yuritiladi.

Production deploy, yangi iOS native build/qurilma qabuli, server konsoli, DNS/muhit tanlovi, bloklangan jonli M055 va SMS/MyID/Firebase/xarita/Telegram integratsiyalari bajarildi deb hisoblanmaydi. Ish shoxiga push `main`ga push emas va mavjud workflow qoidalarida o‘zi CI/deployni boshlamaydi. Lokal tekshiruv natijalari GitHub CI natijasi sifatida ko‘rsatilmaydi.
