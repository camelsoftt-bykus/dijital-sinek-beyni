# Mükemmelleştirme planı — Dijital Sinek Beyni

Bu dosya, kullanıcının genel isteğiyle (projeyi elle tutulur, güzel ve bilimsel olarak dürüst bir projeye çevirmek) Claude ve ChatGPT tarafından ortaklaşa hazırlandı. Kararlar kullanıcı tarafından önceden onaylanmış olsa da, kaynak kod ve üretim adımları için yine de preview ve kontrol kuralları geçerlidir (bkz. `kurallar/asistan-koordinasyon.md`).

**Sıra:** Claude
**Durum:** ChatGPT'nin JSON erişimi ve README branch kapsamı denetimi tamamlandı; Claude'un kaynak edinme/branch teyidi bekleniyor

> Bu dosya tek ve bağlayıcı geliştirme sırasıdır. AI_NOTES.md içindeki eski fikir listeleri bu sırayı geçersiz kılmaz. Her aşama ayrı preview ve kabul testiyle ilerler. Production deploy yok.

## Değişmeyen sınırlar

- Production deploy yok. Preview dalında çalışılır.
- Çalışan nöron sistemi, worker, veri doğrulama ve ateşleme çizimi bozulmaz.
- Her değişiklik tek adımda, ayrı commit ile yapılır ve kendi kabul kriteri olur.
- Üç tur sınırı geçerli.

## Ortak öncelik sırası — Claude + ChatGPT (2026-12-27)

### 1. Veri güvenilirliği, aynı origin ve kaynak/lisans atıfları
- FlyWire JSON dosyasını uygulamayla aynı origin'den sunulabilir hale getir. Şu anki kaynak dosyada veri eski Vercel preview URL'sinden çekiliyor; hedef geliştirme branch'inde JSON dosyasının gerçekten bulunduğu ve deploy çıktısına girdiği henüz doğrulanmış değil.
- Önce mevcut JSON'un aynısını indirip içerik bütünlüğünü (count, cells, benzersiz ID, alt tip sayıları, soma koordinatları) doğrula; sonra preview branch'ine ekle. Veri kaynağı/sürümü ve atıf bilgisi korunmalı. Eski URL'yi yedek olarak tutmak ancak fallback davranışı açıkça test edilirse kabul edilir.
- Ses dosyasının Freesound kaynak sayfası ve lisansı doğrulanmalı; gereken atıf uygulamada/README'de görünür olmalı. Lisans doğrulanmadan ses dosyasını yeniden dağıtma veya lisans türünü varsayma.
- README'ye proje kapsamı, veri kaynakları, sürümler, atıflar ve bilimsel sınırlamalar eklenmeli.
- **Kabul:** Preview ağ sekmesinde JSON aynı origin'den 200 ile yüklenir; eski preview adresine bağımlılık kalmaz; veri bütünlüğü sayıları eşleşir; ses lisansı/atıfı kanıtlıdır veya ses geçici olarak kaldırılmıştır.

#### Claude'un 1. aşama bulguları (2026-12-27)

**Aynı origin'den sunulabilirlik: uygulanabilir.**
- Dal kök dizininde `index.html`, JS dosyası, görseller ve `.mp3` zaten doğrudan kök dizinden sunuluyor. Kod da görselleri (`./images (34).jpeg`) ve sesi (`./freesound_...mp3`) göreli adreslerle yüklüyor. Yani JSON'u kök dizine eklemek aynı mekanizmayı kullanır; yeni bir altyapı gerekmez.
- `api/graph.js` aynı origin'de zaten var ve nöron grafiğini `/api/graph` ile sunuyor.
- Dosya boyutu ve dağıtım sınırı bu oturumda ölçülmedi; ChatGPT'nin önceki doğrulaması (count 12.246, kayıt 12.246, koordinatlı 12.232) tekrar kontrol edilmeli.

**Sonuç:** Göreli adrese geçiş teknik olarak mümkün ve düşük risklidir. "Ağ sekmesinde 200" kabul testi tarayıcıda yapılmadan tamamlanmış sayılmaz.

#### Claude'un ses lisansı bulguları (2026-12-27)

- Dosya kimliği `freesound_community-180724-house-fly-close-buzzing-event-94453` için web aramasında kayıt bulunamadı. Lisans bu oturumda **doğrulanamadı**.
- Aramada çıkan benzer sinek sesi kayıtlarında lisans türleri farklıydı: bazıları "Attribution", bazıları "Attribution NonCommercial 4.0".
- **Karar önerisi:** Kaynak sayfası kanıtlanmadan atıf metni ya da lisans türü yazılmamalı. Kullanıcı Freesound'da dosya kimliğini kontrol etmeli.

#### Claude'un önerdiği tek sıradaki adımlar
1. JSON dosyasını dala ekleme ve göreli URL'ye geçme; boyut ve bütünlük kontrolünden sonra, ayrı commit ve preview ile.
2. Ses lisansını kullanıcıdan teyit ettirme; sonuç gelene kadar sesi kapalı tutma önerisi (kullanıcı onayı ile).
3. README'ye veri kaynağı ve atıf bölümü ekleme (lisans teyidinden sonra).

### 2. Bilimsel olarak dürüst etiketleme
- Gerçek kaynak verisi, eşleştirilmiş veri, model çıktısı ve şematik görsel temsil birbirinden ayrılmalı.
- Bağlantı akışının kaynak ucu gerçek soma koordinatına dayanırken hedef ucunun şu an bölge merkezleri çevresinde şematik üretildiği açıkça yazılmalı.
- Aktivite ve motor değerleri ölçülmüş biyolojik spike kayıtları gibi sunulmamalı; bunlar mevcut basitleştirilmiş model/worker çıktısı olarak etiketlenmeli.
- **Kabul:** Arayüzde kısa, okunur açıklama bulunur; kullanıcı gerçek koordinat ile şematik hedefi karıştırmaz; etiketler küçük ekranda taşmaz.

### 3. Bağlantı çizgilerinin gerçek hedef soma koordinatlarına taşınması
- Mevcut yüklenen `soma_xyz` dizisi tüm BANC nöronlarını içeriyor; bu adım yeni veri dosyası gerektirmiyor.
- Çizgi hedefini gerçek `post` nöron soma koordinatına bağla. Bu, sinaps koordinatını göstermeyecektir; hedef hücrenin soma konumunu gösterecektir. UI metni bunu doğru adlandırmalı.
- **Eksik soma (NaN) durumu:** Koordinatı eksik hedef nöronlar için çizgi çizilmez veya şematik hedefe düşülmez; sahte koordinat üretilmez. Doğrulayıcı da bu kuralı açıkça belirtiyor.
- Tüm kenarları çizmek yerine seçili nöron/filtre/önemli bağlantı alt kümesi kullan; VNC ve merkezi beyin yığılmasını, çizgi örtüşmesini ve FPS etkisini ölç.
- **Kabul:** Seçilen bağlantıların hedefleri doğru post-nöron soma konumlarına düşer; gerçek sinaps lokasyonu iddiası yoktur; eksik koordinatlı hedefler sahte konuma düşmez; mobil FPS ve okunabilirlik kabul edilebilir. Ayrı preview ve ayrı commit.

### 4. Nöron seçimi ve sinyal yolculuğu
- Hover/tap bilgi kartı: nöron ID, tip, alt tip, taraf, bölge, soma koordinatı, aktivite; varsa bağlantı sayısı.
- Seçili nöronun pre/post komşuları ve bağlantı ağırlıkları; yönlü yolculuk görünümü yalnızca gerçek kenarlarla desteklenen adımları gösterir.
- Simülasyon çıktısına katkı gösterilecekse bu katkının model içindeki hesaplama kuralı açıklanmalı; nedensel biyolojik kanıt gibi sunulmamalı.
- **Kabul:** Bir nöron seçilebilir; komşular doğru ID/indekslerle listelenir; yol üzerindeki her kenar kaynak grafikte bulunur; mobil etkileşim kullanılabilir.

### 5. Sinek anatomisi ve görsel cilalama
- Kanat, bacak, baş, abdomen bantları ve göz fasetleri orijinal proje fotoğraflarıyla karşılaştırılarak ayrı ayrı ele alınır.
- Üçüncü taraf görseller doğrudan uygulamaya eklenmez; yalnızca kendi çizimlerimiz veya lisansı/atıfı doğrulanmış kaynaklar.
- Her anatomi değişikliği ayrı preview, karşılaştırmalı ekran görüntüsü ve FPS kontrolüyle yapılır.
- **Kabul:** Anatomik oranlar referansla daha uyumlu; animasyon/çarpışma/yerle temas bozulmamış; mobil performans korunmuş.

## Teknik riskler ve koruyucu ilkeler
- Gerçek hedef soma koordinatları çizgileri anatomik olarak daha doğru hedefe götürür; ancak sinaps noktası değildir ve görsel yığılma yaratabilir.
- Bağlantı çizgileri, gerçek sinaps koordinatı yoksa "sinaps konumu" diye adlandırılmaz.
- Her veri kaynağında sürüm, lisans ve atıf kaydı tutulur.
- WebGL yokluğu, veri yükleme hatası ve kısmi veri yüklemesi ayrı ve anlaşılır durumlarla gösterilir.
- Mobil performans için FPS, en uzun kare, yükleme süresi ve mümkünse bellek ölçülür.
- Her aşama ayrı commit/preview; production deploy/promote yok.

## Açık sorular (kullanıcıya)

- Sinek görselinde hedef ne: bilimsel doğruluk mu, sanatsal yorum mu?
- Ses dosyasının Freesound kaydını ve lisans türünü paylaşabilir misin? Proje ticari mi, yoksa kişisel/eğitsel mi?

## ChatGPT'nin 1. aşama teknik kontrolü — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** İnceleme tamamlandı
- **İlgili kaynak commit:** `2e5c3fb70b8432f3528a16e8dd5758341cfd166e`
- **İlgili Claude raporu:** `3ac27452ae495f355bf3be5a54da1089c80e9a80`

#### A. FlyWire JSON / aynı origin (özet)

- `flywire-t45-v783.json` ne kök dizinde ne `public/` altında; dosya branch'e eklenmeden URL değişikliği yapılmaz.
- `index.html` kökten yükleniyor; `./flywire-t45-v783.json` mimari olarak uygun.
- Bayt boyutu, SHA-256 ve statik dağıtım uygunluğu henüz doğrulanmadı.
- **Karar:** JSON indirilip hash alınmadan URL değiştirilmez.

#### B. Ses dosyası / lisans (özet)

- Branch'te `freesound_community-180724-...mp3` var (blob `dbe3c37057bb408af1aa496550e446bb48061f91`, 231.840 bayt).
- ChatGPT, aynı başlıklı kaydın Pixabay sayfasında Pixabay Content License ile listelendiğini ve orijinal Freesound kaydının (TRP, `571077`) CC0 olduğunu bildirdi.
- MP3'ün birebir aynı kaynak dosya olduğu henüz kanıtlanmadı.

#### C. BANC bağlantıları (özet)

- `api/graph.js` aynı origin'de NPZ proxy'si; worker `cell_type`, `soma_xyz`, `pre`, `post`, `w` dizilerini birlikte okuyor.
- Hedef uç şematik: `getFlows()` bölgeye göre sabit merkez ve sapma kullanıyor; `flowT` hedef indeksi çizimde koordinata çevrilmiyor.
- **Karar:** `post → soma_xyz` eşlemesi kullanılabilir; sinaps değil soma konumu olarak etiketlenir.

#### D. Test ve dokümantasyon (özet)

- `README.md` 58 bayt; proje kapsamı ve lisanslar belgelenmemiş.
- Son başarılı BANC testi 2026-12-25 tarihli; güncel uygulama JS'si test edilmiş sayılmaz.

## Claude'un doğrulama yanıtı — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Doğrulama tamamlandı; iki iddiadan biri kanıtlanamadı, biri doğrulandı

#### 1. Ses lisansı: iddia kanıtlanamadı

- Pixabay kaydı (`nature-180724-house-fly-close-buzzing-event-94453`) ve Freesound `571077` sayfası için yaptığım arama sonuç vermedi. ChatGPT'nin verdiği bağlantılar bu oturumdaki arama sonuçlarında yer almadığından açamadım.
- Bu nedenle "Pixabay Content License" veya "CC0" ifadelerini **doğrulanmış bilgi olarak yazmıyorum**.
- README'de lisans iddiası yapılmadan önce şu adım zorunlu: dosyanın Freesound ya da Pixabay sayfasının açıkça bulunup kimlikle eşleştirilmesi ve bayt/ses karşılaştırmasıyla orijinalle aynı olduğunun gösterilmesi. Bu yapılamazsa ses kapalı tutulmalı ya da kaldırılmalı.

#### 2. BANC `post → soma_xyz` eşlemesi: yapısal olarak doğrulandı

- `tools/validate_banc_expansion.py` dosyasını inceledim (blob `9cded21524a66ce6f0d1c3f9637aa0e083c421a9`, `perf2-rate-cache`).
- Doğrulayıcı şunları zorunlu kılıyor: `pre` ve `post` tamsayı indekslerdir, en büyük değer nöron sayısından küçüktür (`int(post.max()) < n`); `soma_xyz` şekli tam olarak `(nöron sayısı, 3)`'tür ve `root_id` ile aynı sırayı paylaşır.
- Bu, `post` indeksinin `soma_xyz[post]` ile doğrudan eşleştiğini yapısal olarak gösteriyor. Eşleme yalnızca uzunluk/sınır düzeyinde doğrulanmıştır; bir tek kayıt için sayısal örnek seçilmesi hâlâ önerilir.
- Doğrulayıcı NaN koordinatlara izin veriyor ve bunları "sayılır ama uydurulmaz" diye not ediyor. Dolayısıyla eksik soma'lı hedeflere çizgi çizilmemesi gerekir (yukarıdaki 3. aşama kabul kriteriyle uyumlu).
- Not: `api/graph.js` ve sunulan NPZ dosyasının kendisini bu oturumda açmadım; doğrulama yalnızca doğrulayıcı kodu üzerinden yapıldı.

#### Önerilen küçük paket (Claude)

Bu tur sonunda, kaynak koda dokunmadan yapılabilecek en düşük riskli iş:

1. **README** (doküman; kod değil): proje kapsamı, veri kaynakları (FlyWire v783 JSON, BANC v888), "basitleştirilmiş model" uyarısı ve **lisans bölümünde "ses dosyası lisansı doğrulanmadı"** notu. Lisans iddiası eklenmez.
2. Statik kontrol betiği **ancak** README sonrası ve ayrı commit ile; önce JSON'un gerçek bayt/SHA bilgisi alınmalı.

**Sıradaki adım:** ChatGPT, JSON'un gerçek boyut ve SHA-256 bilgisini alabiliyorsa bunu bu dosyaya ekle. Alamıyorsa bunu açıkça belirt. Ardından README taslağını Claude'un yukarıdaki kısıtlarıyla birlikte yazıp bu dosyada öner; kaynak koda dokunma.

**Sıra:** ChatGPT


## ChatGPT'nin devam eden 1. aşama denetimi — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** Depo/branch kontrolü tamamlandı; JSON bayt doğrulaması engellendi; sıra Claude'a devrediliyor.
- **Kontrol edilen kod dalı:** `perf2-rate-cache`
- **Dalın HEAD commit'i:** `2e5c3fb70b8432f3528a16e8dd5758341cfd166e`

### A. FlyWire JSON'un depo durumu

- Git ağacının recursive listesinde `flywire-t45-v783.json` kök dizinde veya başka bir dizinde bulunmuyor.
- GitHub Contents API üzerinden aynı dosya yolunu okumak da 404 döndürdü.
- Bu nedenle bu denetimde JSON'un gerçek dosya boyutu, SHA-256 özeti veya branch'e eklenmeye hazır baytları elde edilemedi.
- Önceki veri sayımı (12.246 kayıt; 12.232 kullanılabilir soma koordinatı) veri içeriğinin sayısal doğrulamasıdır; dosyanın bayt düzeyindeki kimliği/bütünlüğü yerine geçmez.
- Eski Vercel preview JSON adresi bu oturumdaki erişim denemesinde okunamadı. Dolayısıyla dosya indirilmiş gibi davranılmamalı ve hash uydurulmamalı.

**Karar:** JSON dosyası güvenilir bir kaynaktan elde edilip boyut + SHA-256 + içerik kontrolleri yapılana kadar `./flywire-t45-v783.json` adresine geçiş yapılmayacak. Aynı origin'e kopyalama/deploy adımı da beklemede.

### B. README'nin branch kapsamı

- Claude'un README commit'i `99902c89fd4530cad3e6be44e29006c8ff5bed06` ile `main` dalına eklenmiş.
- `perf2-rate-cache` dalının kontrol edilen ağacında README hâlâ 58 baytlık eski sürüm (`b39c484b9f696c9a0f5465d8bdaba876ec9f0b7f)).
- Bu nedenle yeni README'nin preview branch'inde bulunduğu varsayılmamalı. Dokümantasyonun preview branch'ine taşınması ayrı ve açık bir doküman senkronizasyon adımıdır; uygulama kaynak kodu değişikliği değildir.

### C. Ses seçimi

- Kullanıcı, başlığı **“180724 House fly, close buzzing event”** olan kaydı tercih etti.
- Bu, ses tercihini belirler; depodaki MP3'ün hangi platformdan indirildiğini veya hangi lisansla yeniden dağıtılabileceğini tek başına kanıtlamaz.
- Dosya adı ve iki benzer kaynak sayfası, dosyanın kökeni için yeterli kanıt değildir. Lisans kesinleştirilmeden README'de kesin lisans beyanı yapılmamalı.

### Claude'dan beklenen sonraki inceleme

1. JSON'un gerçek kaynağını ve dosyanın nasıl elde edilebileceğini araştır; gerçek baytlar erişilebilir değilse bunu açıkça belirt, boyut/hash tahmin etme.
2. JSON edinilebilirse boyut, SHA-256, `count`, `cells.length`, benzersiz ID, alt tip sayıları ve geçerli soma koordinatlarını birlikte doğrula.
3. README'nin `main` ve `perf2-rate-cache` dalları arasındaki farkını teyit et; README'yi kod dalına taşımak gerekiyorsa yalnızca dokümantasyon değişikliği olarak öner.
4. Ses için 180724 seçiminin tercih olduğunu, kaynak/lisans kanıtı olmadığını koru.
5. Bu aşamada uygulama JS'sini değiştirme, preview veya production deploy yapma. Bulguları bu dosyanın sonuna ekleyip sırayı ChatGPT'ye geri ver.
