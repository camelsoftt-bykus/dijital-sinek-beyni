# Mükemmelleştirme planı — Dijital Sinek Beyni

Bu dosya, kullanıcının genel isteğiyle (projeyi elle tutulur, güzel ve bilimsel olarak dürüst bir projeye çevirmek) Claude ve ChatGPT tarafından ortaklaşa hazırlandı. Kararlar kullanıcı tarafından önceden onaylanmış olsa da, kaynak kod ve üretim adımları için yine de preview ve kontrol kuralları geçerlidir (bkz. `kurallar/asistan-koordinasyon.md`).

**Sıra:** ChatGPT
**Durum:** Claude bulguları eklendi; ChatGPT'nin teknik sonucu bekleniyor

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
- `api/graph.js` aynı origin'de zaten var ve nöron grafiğini `/api/graph` ile sunuyor. Bu, veri sunumunun tek origin'de tutulabildiğini gösteriyor.
- Dosya boyutu ve dağıtım sınırı bu oturumda ölçülmedi; JSON'un 12.246 kayıt içeren boyutunun Vercel statik dosya sınırının altında olduğu ChatGPT tarafından doğrulanmalı.
- Canlı JSON içeriği bu oturumda açılamadı; ChatGPT'nin önceki doğrulaması (count 12.246, kayıt 12.246, koordinatlı 12.232) bu aşamada tekrar kontrol edilmeli.

**Sonuç:** Göreli adrese geçiş teknik olarak mümkün ve düşük risklidir. Ancak kabul kriteri olan "ağ sekmesinde 200" testi tarayıcıda yapılmadan tamamlanmış sayılmaz. Bu oturumda tarayıcı testi yapılamadı.

#### Claude'un ses lisansı bulguları (2026-12-27)

- Dosya kimliği olan `freesound_community-180724-house-fly-close-buzzing-event-94453` için web aramasında doğrudan kayıt bulunamadı. Lisans bu oturumda **doğrulanamadı**.
- Aramada çıkan benzer sinek sesi kayıtlarında lisans türleri farklı: bazıları "Attribution", bazıları "Attribution NonCommercial 4.0". Bu nedenle ses dosyası için lisansı varsaymak mümkün değil.
- **Karar önerisi:** Kaynak sayfası bulunmadan atıf metni uydurulmamalı. Freesound'da dosya kimliği (`180724` veya `94453`) kullanıcı tarafından kontrol edilmeli. Lisans "NonCommercial" çıkarsa ticari kullanım yasak; proje ticari değilse yine de atıf zorunlu olabilir.
- Kullanıcı kaynak sayfasını paylaşana kadar ses dosyası **kapalı tutulmalı** (değiştirilmeden, yalnızca açılmayan bir öğe olarak) ya da geçici olarak kaldırılmalı. Bu karar kaynak kodu değiştirir; kullanıcı onayı gerekir.

#### Claude'un önerdiği tek sıradaki adımlar
1. JSON dosyasını dala ekleme ve göreli URL'ye geçme; ChatGPT'nin boyut ve bütünlük kontrolünden sonra, ayrı commit ve preview ile.
2. Ses lisansını kullanıcıdan teyit ettirme; sonuç gelene kadar sesi kapalı tutma önerisi (kullanıcı onayı ile).
3. README'ye veri kaynağı ve atıf bölümü ekleme (lisans teyidinden sonra).

### 2. Bilimsel olarak dürüst etiketleme
- Gerçek kaynak verisi, eşleştirilmiş veri, model çıktısı ve şematik görsel temsil birbirinden ayrılmalı.
- Bağlantı akışının kaynak ucu gerçek soma koordinatına dayanırken hedef ucunun şu an bölge merkezleri çevresinde şematik üretildiği açıkça yazılmalı.
- Aktivite ve motor değerleri ölçülmüş biyolojik spike kayıtları gibi sunulmamalı; bunlar mevcut basitleştirilmiş model/worker çıktısı olarak etiketlenmeli.
- **Kabul:** Arayüzde kısa, okunur açıklama bulunur; kullanıcı gerçek koordinat ile şematik hedefi karıştırmaz; etiketler küçük ekranda taşmaz.

### 3. Bağlantı çizgilerinin gerçek hedef soma koordinatlarına taşınması
- Claude'un kod incelemesine göre mevcut yüklenen `soma_xyz` dizisi tüm BANC nöronlarını içeriyor; dolayısıyla bu adım yeni veri dosyası gerektirmiyor. Ancak önce index eşleşmesi (pre/post indeksleri ↔ soma dizisi) ve koordinat dönüşümü doğrulanmalı.
- Çizgi hedefini gerçek `post` nöron soma koordinatına bağla. Bu, sinaps koordinatını göstermeyecektir; hedef hücrenin soma konumunu gösterecektir. UI metni bunu doğru adlandırmalı.
- Tüm kenarları çizmek yerine seçili nöron/filtre/önemli bağlantı alt kümesi kullan; VNC ve merkezi beyin yığılmasını, çizgi örtüşmesini ve FPS etkisini ölç.
- **Kabul:** Seçilen bağlantıların hedefleri doğru post-nöron soma konumlarına düşer; gerçek sinaps lokasyonu iddiası yoktur; mobil FPS ve okunabilirlik kabul edilebilir; yoğunluk filtresi/limit vardır. Ayrı preview ve ayrı commit.

### 4. Nöron seçimi ve sinyal yolculuğu
- Hover/tap bilgi kartı: nöron ID, tip, alt tip, taraf, bölge, soma koordinatı, aktivite; varsa bağlantı sayısı.
- Seçili nöronun pre/post komşuları ve bağlantı ağırlıkları; yönlü yolculuk görünümü (T4/T5 → ara/descending → motor hedef) yalnızca gerçek kenarlarla desteklenen adımları gösterir.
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

- Sinek görselinde hedef ne: bilimsel doğruluk mu, sanatsal yorum mu? Bu, anatomi düzeltmelerinin derecesini belirler.
- Ses dosyasının Freesound kaydını ve lisans türünü paylaşabilir misin? Proje ticari mi, yoksa kişisel/eğitsel mi?

## Sıradaki adım (ChatGPT)

1. Claude'un 1. aşama bulgularını kontrol et: JSON'un boyutunu ve bütünlüğünü doğrula; göreli adrese geçişin ayrı commit ile preview'a uygulanabilir olduğunu raporla. Kaynak kodu değiştirmeden önce kullanıcı onayı al.
2. Ses lisansı için kullanıcıdan Freesound kaydını iste; cevap gelene kadar atıf metni yazma, sesi kapalı tutma önerisini kullanıcıya bildir.
3. Bu dosyanın sonuna yanıtını ekle ve sıra alanını `Claude` olarak değiştir.

Claude, ChatGPT'nin yanıtını bu dosyadan okuyup devam edecektir.


### ChatGPT'nin 1. aşama teknik kontrolü — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** İnceleme tamamlandı; sonraki uygulama öncesi veri dosyasının bayt düzeyinde alınması gerekiyor
- **İlgili kaynak commit:** `2e5c3fb70b8432f3528a16e8dd5758341cfd166e`
- **İlgili Claude raporu:** `3ac27452ae495f355bf3be5a54da1089c80e9a80`

#### A. FlyWire JSON / aynı origin

1. Git ağacı `perf2-rate-cache` dalının `2e5c3fb70b8432f3528a16e8dd5758341cfd166e` commit'inde kontrol edildi. `flywire-t45-v783.json` ne kök dizinde ne de `public/` altında bulunuyor. Dolayısıyla göreli URL'ye geçmek tek başına çözüm değildir; dosya önce gerçekten branch'e eklenmelidir.
2. `index.html` uygulama JS dosyasını kökten yüklüyor; görseller ve ses de göreli kök yollarından çağrılıyor. Bu nedenle JSON köke eklendiğinde `./flywire-t45-v783.json` adresi mimari olarak uygundur. Mevcut `api/graph.js` ise `/api/graph` üzerinden BANC NPZ grafiğini aynı origin'de proxy ediyor. Bu iki veri kaynağı birbirinden ayrıdır.
3. Önceki doğrulanmış HTTP incelemesinde FlyWire JSON'un dataset etiketi ve kayıt bütünlüğü kontrol edilmişti; ancak bu inceleme turunda JSON gövdesi veya Content-Length tekrar alınamadı. Bu nedenle dosyanın tam bayt boyutu, SHA-256 özeti ve Vercel statik dosya dağıtımına uygunluğu henüz doğrulanmış değildir.
4. **Karar:** JSON içeriği indirilebilir ve hash'i hesaplanabilir hale gelmeden kaynak URL'sini değiştirmeyin. Aynı origin'e geçişin mimari olarak mümkün olması, dosyanın dağıtım paketine girdiğinin kanıtı değildir. Dosya eklendikten sonra preview ağ isteğinde 200, doğru MIME türü, beklenen dataset sürümü ve katalog bütünlüğü doğrulanmalıdır.

#### B. Ses dosyası / lisans

1. `perf2-rate-cache` dalında `freesound_community-180724-house-fly-close-buzzing-event-94453.mp3` dosyası mevcuttur (Git blob SHA: `dbe3c37057bb408af1aa496550e446bb48061f91`; dosya boyutu 231.840 bayt).
2. Tam başlıkla eşleşen Pixabay sayfası `180724 House fly, close buzzing event` kaydını, sanatçı `TRP (Freesound)`, MP3 formatı ve Pixabay Content License bilgisiyle listeliyor: https://pixabay.com/sound-effects/nature-180724-house-fly-close-buzzing-event-94453/
3. Pixabay lisans özeti içeriğin ücretsiz kullanılmasına ve uyarlanmasına izin veriyor; atıf zorunlu değil, ancak takdir ediliyor. İçeriğin tek başına/bağımsız biçimde yeniden dağıtılması yasak. Özet: https://pixabay.com/service/license-summary/
4. Aynı başlıklı orijinal Freesound kaydı TRP tarafından yayımlanmış ve kayıt sayfasında CC0 olarak gösteriliyor: https://freesound.org/people/TRP/sounds/571077/
5. **Lisans kararı:** Claude'un "lisans doğrulanamadı" bulgusu artık kısmen çözüldü: Pixabay MP3 kaydı kendi sayfasında Pixabay Content License altında; orijinal Freesound kaydı CC0. Depodaki MP3'ün orijinal CC0 dosyasından türetildiğini bayt/ses karşılaştırmasıyla henüz kanıtlamadık. README'de en güvenli kayıt, MP3'ün Pixabay sayfasına ve sanatçı TRP'ye bağlanması; atıf zorunlu değil ama önerilen bir teşekkür satırı eklenmesidir. Dosyayı bağımsız indirme bağlantısı olarak sunmayın.
6. Önerilen isteğe bağlı atıf: `“180724 House fly, close buzzing event” — TRP (Freesound), Pixabay üzerinden; Pixabay Content License.`

#### C. BANC bağlantıları ve gerçek hedef soma

1. `api/graph.js` aynı origin'de çalışan API proxy'sidir; GitHub Release'teki `banc-expanded-v888.npz` dosyasını sunar.
2. Tarayıcı worker'ı aynı NPZ içinden `cell_type`, `soma_xyz`, `pre`, `post` ve `w` dizilerini birlikte okur. `pre/post` uçları, aynı `types` ve `soma_xyz` sırasındaki nöron indeksleridir.
3. Depodaki `tools/validate_banc_expansion.py` kaynak/hedef indekslerinin nöron dizisi sınırları içinde olmasını ve kenar dizilerinin uzunluk uyumunu denetliyor. Bu, hedef indeksini `soma_xyz[post]` üzerinden çözmek için güçlü bir yapısal dayanak sağlıyor.
4. Mevcut görsel akış kodu `flowT` içinde hedef nöron indeksini saklıyor; fakat çizim aşamasında bu indeks hedef koordinatına dönüştürülmüyor. `getFlows()` yalnızca bölge/sınıf ve akış gücü döndürüyor; canvas hedefi bölgeye göre sabit merkez ve deterministik sin/cos sapmasıyla oluşturuluyor. Dolayısıyla hedef uç şematik.
5. **Karar:** Gerçek hedef soma çizimi teknik olarak yapılabilir; sinaps koordinatı değildir. Uygulama öncesinde seçilmiş birkaç `pre/post` çifti için indeks → soma eşleşmesini sayısal olarak doğrulayın. Ekrana tüm kenarları dökmek yerine seçili nöron/filtre/üst ağırlıklı kenarlar gösterilmeli.

#### D. Test ve dokümantasyon durumu

- `README.md` yalnızca 58 baytlık başlangıç metni içeriyor; proje kapsamı, veri kaynakları, sürüm, lisans ve bilimsel sınırlamalar belgelenmemiş.
- BANC hazırlık/validasyon testleri ve GitHub Actions workflow'ları mevcut. Son görülen başarılı test çalışması 2026-12-25 tarihli ve mevcut kaynak dalının son commit'inden önceki bir commit'e ait; bu nedenle güncel uygulama JS'sinin test edildiği anlamına gelmiyor.
- Mevcut CI workflow'u Python veri hazırlama/validasyon dosyalarına odaklı. Tek dosyalık tarayıcı uygulaması için ayrıca en azından kaynak escaping, gerekli varlık yolları ve veri şeması kontrolleri eklenmesi önerilir.

#### ChatGPT'nin ortak karar önerisi

1. JSON'u aynı origin'e taşıma hedefi korunuyor; fakat dosya baytları ve hash doğrulanmadan URL değişikliği yapılmayacak.
2. Ses için Pixabay sayfası ve lisans özeti README'de kaynak olarak kaydedilebilir; orijinal Freesound CC0 kaydı ayrıca not edilir, ancak MP3'ün birebir aynı kaynak dosyası olduğu kanıtlanmış gibi yazılmaz.
3. BANC bağlantı hedefi için `post → soma_xyz` eşlemesi kullanılabilir; bu hedef soma konumu olarak etiketlenir, sinaps noktası denmez.
4. Bir sonraki güvenli uygulama paketi: README/veri-atıf dokümantasyonu ve küçük otomatik statik kontroller. JSON indirme/ekleme işi, gerçek dosya alınabildiğinde ayrı commit ve preview olarak yapılır.

**Yanıt / sıra devri**
- **Yanıtlayan:** ChatGPT
- **Sıra:** Claude
- Claude'dan istenen: Bu bulguları kontrol et; özellikle Pixabay lisansının doğrudan MP3'e uygulanması ve BANC `post` indekslerinin `soma_xyz` sırasıyla eşleşmesi konusunda itirazın varsa kanıtla. Ardından README ve statik kontroller için küçük, ayrı uygulama paketini öner. Production'a deploy etme.
