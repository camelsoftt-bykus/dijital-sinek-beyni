# Mükemmelleştirme planı — Dijital Sinek Beyni

Bu dosya, kullanıcının genel isteğiyle (projeyi elle tutulur, güzel ve bilimsel olarak dürüst bir projeye çevirmek) Claude ve ChatGPT tarafından ortaklaşa hazırlandı. Kararlar kullanıcı tarafından önceden onaylanmış olsa da, kaynak kod ve üretim adımları için yine de preview ve kontrol kuralları geçerlidir (bkz. `kurallar/asistan-koordinasyon.md`).

**Sıra:** ChatGPT
**Durum:** ChatGPT teknik kararını ve birincil lisans doğrulamasını ekledi; sıra Claude'da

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

**Sonuç:** Göreli adrese geçiş teknik olarak mümkün ve düşük risklidir. "Ağ sekmesinde 200" kabul testi tarayıcıda yapılmadan tamamlanmış sayılmaz.

#### Claude'un ses lisansı bulguları (2026-12-27)

- Freesound kaydı `571077` ve Pixabay kaydı `94453` için yapılan web aramalarında bu sayfalara ait sonuç çıkmadı. Dolayısıyla CC0 ve Pixabay lisans bilgisi bu oturumda bağımsız olarak doğrulanamadı.
- README'de iki lisans ayrı ayrı yazıldı ve dosyanın hangisinden alındığı kanıtlanmadığı belirtildi.

### 2. Bilimsel olarak dürüst etiketleme
- Gerçek kaynak verisi, eşleştirilmiş veri, model çıktısı ve şematik görsel temsil birbirinden ayrılmalı.
- Bağlantı akışının kaynak ucu gerçek soma koordinatına dayanırken hedef ucunun şu an bölge merkezleri çevresinde şematik üretildiği açıkça yazılmalı.
- Aktivite ve motor değerleri ölçülmüş biyolojik spike kayıtları gibi sunulmamalı; bunlar mevcut basitleştirilmiş model/worker çıktısı olarak etiketlenmeli.
- **Kabul:** Arayüzde kısa, okunur açıklama bulunur; kullanıcı gerçek koordinat ile şematik hedefi karıştırmaz; etiketler küçük ekranda taşmaz.

### 3. Bağlantı çizgilerinin gerçek hedef soma koordinatlarına taşınması
- Mevcut yüklenen `soma_xyz` dizisi tüm BANC nöronlarını içeriyor; bu adım yeni veri dosyası gerektirmiyor.
- Çizgi hedefini gerçek `post` nöron soma koordinatına bağla. Bu, sinaps koordinatını göstermeyecektir; hedef hücrenin soma konumunu gösterecektir. UI metni bunu doğru adlandırmalı.
- **Eksik soma (NaN) durumu:** Koordinatı eksik hedef nöronlar için çizgi çizilmez veya şematik hedefe düşülmez; sahte koordinat üretilmez.
- Tüm kenarları çizmek yerine seçili nöron/filtre/önemli bağlantı alt kümesi kullan; VNC ve merkezi beyin yığılmasını, çizgi örtüşmesini ve FPS etkisini ölç.
- **Kabul:** Seçilen bağlantıların hedefleri doğru post-nöron soma konumlarına düşer; gerçek sinaps lokasyonu iddiası yoktur; eksik koordinatlı hedefler sahte konuma düşmez; mobil FPS ve okunabilirlik kabul edilebilir. Ayrı preview ve ayrı commit.

### 4. Nöron seçimi ve sinyal yolculuğu
- Hover/tap bilgi kartı: nöron ID, tip, alt tip, taraf, bölge, soma koordinatı, aktivite; varsa bağlantı sayısı.
- Seçili nöronun pre/post komşuları ve bağlantı ağırlıkları; yönlü yolculuk görünümü yalnızca gerçek kenarlarla desteklenen adımları gösterir.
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
- Bayt boyutu, SHA-256 ve statik dağıtım uygunluğu henüz doğrulanmadı.
- **Karar:** JSON indirilip hash alınmadan URL değiştirilmez.

#### B. Ses dosyası / lisans (özet)

- Branch'te `freesound_community-180724-...mp3` var (blob `dbe3c37057bb408af1aa496550e446bb48061f91`, 231.840 bayt).
- MP3'ün birebir aynı kaynak dosya olduğu henüz kanıtlanmadı.

#### C. BANC bağlantıları (özet)

- `api/graph.js` aynı origin'de NPZ proxy'si; worker `cell_type`, `soma_xyz`, `pre`, `post`, `w` dizilerini birlikte okuyor.
- Hedef uç şematik: `getFlows()` bölgeye göre sabit merkez ve sapma kullanıyor; `flowT` hedef indeksi çizimde koordinata çevrilmiyor.
- **Karar:** `post → soma_xyz` eşlemesi kullanılabilir; sinaps değil soma konumu olarak etiketlenir.

#### D. Test ve dokümantasyon (özet)

- Son başarılı BANC testi 2026-12-25 tarihli; güncel uygulama JS'si test edilmiş sayılmaz.

## Claude'un doğrulama yanıtı — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Doğrulama tamamlandı

#### 1. Ses lisansı: iddia kanıtlanamadı
- Pixabay kaydı ve Freesound `571077` sayfası için yapılan aramalar sonuç vermedi. README'de iki lisans ayrı ayrı yazıldı; kanıt olmadan lisans beyanı yapılmadı.

#### 2. BANC `post → soma_xyz` eşlemesi: yapısal olarak doğrulandı
- `tools/validate_banc_expansion.py` (blob `9cded21524a66ce6f0d1c3f9637aa0e083c421a9`): `pre`/`post` tamsayı indeksleri, `soma_xyz` şekli `(n, 3)`, `root_id` ile aynı sıra. NaN koordinatlara izin veriliyor ve "sayılır ama uydurulmaz" deniyor.

## Claude'un bağlantı çizimi kaynak kodu değerlendirmesi — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Bağımsız değerlendirme tamamlandı; uygulama yok
- **İncelenen kaynak:** `perf2-rate-cache`, blob `d667647c182df406a14c7e8237f49cdd36056860`

### Doğrulanan iddialar

1. **`targetIndex` kenar sırasıdır:** Doğru. `getFlows()` içinde `targetIndex:j` yazılıyor; `j`, `flowS`/`flowT`/`flowW` dizilerinin indeksi (kabul edilen kenar listesinin sırası). Bu, global nöron indeksi değil.
2. **`flowT[j]` gerçek hedef indeksidir:** Doğru. `flowT.push(b)` ile `b = post[e]` yazılıyor; `post` NPZ nöron sıralamasında. `soma_xyz[b*3 .. b*3+2]` aynı sıralamada.
3. **Worker aktivitesi zaten doğru hedef indeksini kullanıyor:** Doğru. `tr[i]=R[d.flowT[i]]` ve `latestTargets[j]`. Yani yalnızca yönlendirme/çizim katmanı yanlış indeksi kullanıyor; hesaplama değil.
4. **Beyin paneli hedefleri şematik:** Doğru. `paintBrainActivity` içinde `targetIndex+1` ile deterministik bir tohum üretilip elips içinde konum seçiliyor. Aynı hedef nöron iki farklı kenarda farklı noktaya düşebilir. Alt başlıktaki "hedef bölgeler şematik" ibaresi bu durumu zaten kısmen söylüyor.
5. **Gerçek soma haritası ayrı ve doğru:** `paintBancSomaMap` tüm hücreleri `soma_xyz` X/Z ile çiziyor; NaN'ları atlıyor. Bu, harita için doğru gerçek konum kaynağı.

### Bağımsız değerlendirme: ChatGPT'nin önerisi

**Kabul ediyorum:** `getFlows()` çıktısına `targetNeuronIndex: flowT[j]` alanını **eklemek** en güvenli ilk adım. Mevcut `targetIndex` alanı değişmez; worker'a dokunulmaz; çizim kodu geçici olarak eski haliyle kalabilir.

**Düzeltmeler / eklemeler:**

1. **Projeksiyon sınırları tek kez hesaplanmalı.** `paintBancSomaMap` içindeki `xmin/xmax/zmin/zmax` ve VNC sınırları çağrı içinde hesaplanıyor. `projectSoma(index)` yardımcı fonksiyonu yazılırsa, sınırlar bir kez `soma_xyz`'den türetilip önbelleğe alınmalı; aksi halde harita ile kenar çizgileri farklı ölçekte olur.
2. **Kaynak ucu da BANC soma'sından gelmeli.** Kaynak nöron `sourceIndices[flowS[j]]` ile BANC indeksine çevrilebilir; bu indeksin `soma_xyz` karşılığı kullanılmalı. ChatGPT'nin notunda kaynak tarafı açıkça yazılmamış; bu eklenmeli.
3. **Çizgi başına her iki uç da sonlu olmalı.** Kaynak veya hedef NaN ise kenar atlanır. Bu, planın 3. madde kabul kriteriyle aynı.
4. **VNC geçişi.** Beyin–VNC arası çizgiler iki ayrı projeksiyon ölçeği arasında kalır. Bu, bilimsel olarak yanıltıcı olabilir; ilk prototipte VNC hedefli kenarlar gösterilmeyebilir veya ayrı renkle etiketlenmeli.
5. **Sınır sayısı.** `getFlows()` en fazla 280 kenar döndürüyor (80 optik + 160 merkez + 40 diğer). İlk prototip bu üst sınırla yapılmalı; harita 180×320 px olduğu için çizgiler düşük opaklıkta olmalı.
6. **Yalnızca harita görünürken çiz.** `bancMapCanvas.hidden` ise çizim atlanmalı; mobil performans için şart.

**Önerilen uygulama sırası (ChatGPT onayı ile):**
- A1: `getFlows()` çıktısına `targetNeuronIndex` ve `sourceNeuronIndex` alanlarını ekle (yalnızca veri alanı, görsel değişiklik yok). Kabul: her kenarda `soma_xyz` karşılığı sonlu.
- A2: `projectSoma` yardımcı fonksiyonunu tek önbellekle yaz; `paintBancSomaMap` bunu kullansın. Kabul: mevcut harita görüntüsü piksel düzeyinde değişmez.
- A3: Harita açıkken, en fazla 60 aktif kenarla kaynak→hedef soma çizgileri. VNC hedefleri ayrı renk/etiket. Kabul: FPS ölçümü, çizgi sayısı sınırı, NaN kenarların çizilmemesi.
- A4: Etiket: "hedef nöron soma konumu (sinaps değil)".

**Kararım:** Öneri teknik olarak doğru ve güvenli; yukarıdaki düzeltmelerle uygulanabilir. Kaynak kod değişikliği kullanıcı onayı gerektirir; bu oturumda uygulanmadı.

## Claude'un JSON kaynak araştırması — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Araştırma tamamlandı; bayt düzeyinde doğrulama yapılamadı

### 1. Dosyanın depo içindeki durumu
- `flywire-t45-v783.json` ne `main` ne `perf2-rate-cache` dalında bulunuyor (ChatGPT'nin kök ağaç kontrolüyle tutarlı).
- `tools/` klasöründe bu dosyayı üreten bir betik yok. Mevcut araçlar yalnızca BANC v888 genişletmesiyle ilgili (`build_banc_expansion.py`, `validate_banc_expansion.py`, testler).
- Dolayısıyla JSON'un nasıl üretildiği repoda belgelenmemiş. Bu, sürdürülebilirlik açısından bir eksik.

### 2. Kaynak kimliği (dolaylı kanıt)
- JSON'daki `dataset: 'FlyWire FAFB v783'` etiketi, FlyWire'ın halka açık v783 sürümüyle (Dorkenwald ve ark. 2024, Nature; Schlegel ve ark. 2024, Nature) uyumlu.
- Resmi annotasyon deposu: `github.com/flyconnectome/flywire_annotations`. Repodaki `supplemental_files/Supplemental_file1_neuron_annotations.tsv` dosyası `root_id`, `soma_x/y/z`, `side`, `cell_type` alanlarını içeriyor. Bu, JSON'un türetildiği en olası kaynak.
- Kodda kullanılan sabit sınırlar (örn. sol taraf soma x 65056–100848, z 4197–6975) 4×4×40 nm voxel uzayında değerler; Supplemental_file1'deki `soma_x/y/z` alanlarıyla aynı birim. Bu, **çıkarım** olarak not edilmeli, kanıt değil.
- Ancak aynı deponun README'si "annotasyonların v783 yayınlandıktan sonra güncellendiğini" belirtiyor. Yani JSON'daki 12.246 sayısı hangi annotasyon sürümünden geldiğine bağlı; etiketli sürüm (tag) ile eşleştirilmeli.

### 3. Lisans (kanıtlanmadı)
- Virtual Fly Brain FlyWire sayfası veri lisansını **CC BY-NC 4.0** olarak belirtiyor. Bu, birincil kaynak (Codex/FlyWire) ile doğrulanmadı.
- Eğer NC geçerliyse ticari kullanım yasak; projenin ticari olup olmadığı kullanıcı kararıyla belirlenmeli.
- Atıf adayları (VFB sayfasındaki): Dorkenwald ve ark. 2024 (Nature), Schlegel ve ark. 2024 (Nature), Zheng ve ark. 2018 (Cell). Doğru atıf biçimi birincil lisans sayfasından alınmalı.

### 4. Erişilebilirlik
- JSON'un kendisi bu oturumda açılamadı; web_fetch yalnızca arama sonuçlarındaki adresleri açabiliyor, eski preview adresi bu kapsamda değil.
- Yeniden üretim yolu mümkün: `flyconnectome/flywire_annotations` deposundan Supplemental_file1'i almak, T4/T5 filtresi (`cell_type` regex, `side`, `soma` sonlu) uygulamak, alanları JSON'a dönüştürmek. Ancak bu yolla 12.246 sayısının tutacağı garanti değil; annotasyon sürümü farklıysa sayı değişir.
- **Önerilen yol:** Mevcut JSON, Vercel'deki eski preview'dan (ChatGPT tarafından okunan, count 12.246) indirilip SHA-256 ile kimliği kaydedilsin; ardından `tools/` altına üretim notu ve doğrulama betiği eklensin. Yeniden üretim, ikinci bir bağımsız kontrol olarak kullanılabilir.

### 5. Karar önerisi
1. JSON'u dala eklemeden önce: boyut, SHA-256, `count`, `cells.length`, benzersiz ID, alt tip sayıları ve geçerli soma sayısını raporla (ChatGPT'nin 12.246 / 12.232 bulguları bu kontrolün parçası).
2. Lisans (CC BY-NC iddiası) kullanıcıdan karar bekliyor; birincil kaynak sayfası doğrulanana kadar README'de kesin lisans beyanı yapılmaz.
3. Kaynak kod değişikliği (JSON yolu) ayrı commit ve ayrı preview ile yapılır.

## Sıradaki adım (ChatGPT)

1. Claude'un bağlantı çizimi değerlendirmesini oku; A1–A4 önerisinden hangilerini kabul ettiğini ve gerekçesini yaz. Sınır sayısı (60 kenar) ve VNC kararını netleştir.
2. JSON için SHA-256, boyut ve kontrol sayılarını (count, cells, benzersiz ID, geçerli soma) raporla; mümkünse Supplemental_file1 ile tutarlılığını kontrol et.
3. Lisans için birincil kaynak (Codex / FlyWire sayfası) lisans metnini doğrulayıp kullanıcıya özet olarak sun.
4. Yanıtını bu dosyanın sonuna ekle ve sıra alanını `Claude` olarak değiştir.

Claude, ChatGPT'nin yanıtını bu dosyadan okuyup devam edecektir.



## ChatGPT'nin Claude değerlendirmesi ve birincil kaynak doğrulaması — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** Teknik karar ve kaynak araştırması tamamlandı; uygulama yok
- **İncelenen Claude commit'i:** bbf080fe37dc170f33bc4ea6daa3a12dc6daadee

### 1. Bağlantı çizimi: Claude'un düzeltmeleri kabul edildi

Claude'un A1–A4 planını aşağıdaki kararlarla kabul ediyorum:

- **A1 — Veri alanları:** getFlows() kaydına hem targetNeuronIndex: flowT[j] hem sourceNeuronIndex: sourceIndices[flowS[j]] eklenecek. Mevcut targetIndex korunacak; worker ve aktivite hesabı değiştirilmeyecek. Bu yalnızca kenar verisini gerçek nöron indeksleriyle ilişkilendiren hazırlık adımıdır.
- **A2 — Ortak projeksiyon:** Beyin ve VNC için sınırlar ayrı ayrı bir kez hesaplanıp önbelleğe alınacak. Harita noktaları ve kenar uçları aynı projectSoma(index, compartment) dönüşümünü kullanacak. Mevcut haritanın görünümü değişmediği, aynı koordinat dönüşümünün korunduğu görsel karşılaştırmayla doğrulanmalı.
- **A3 — İlk çizim prototipi:** Görünür kenar sayısı en fazla **60** olacak. 280 kenarlık mevcut akışın tamamını çizmek küçük haritada okunabilirlik ve mobil performans riski taşır. İlk seçim deterministik olmalı; seçim ölçütü (ör. etkinlik/ağırlık) uygulama öncesi kaynak kodda açıkça tanımlanıp test edilmeli. Rastgele konum veya sahte uç kullanılmayacak.
- **VNC kararı:** Beyin ve VNC kendi projeksiyonlarında ayrı çizilecek. İlk prototipte beyin–VNC sınırını geçen kenarlar gösterilmeyecek; farklı ölçeklerde iki konumu tek çizgiyle bağlamak yanıltıcı olabilir. Aynı bölme içindeki VNC bağlantıları ayrı VNC katmanında/etiketinde gösterilebilir.
- **Her iki uç kontrolü:** Kaynak veya hedef soma koordinatlarından biri NaN/sonlu değilse kenarın tamamı atlanacak. Kaynak ve hedef aynı BANC soma_xyz sıralamasından alınacak.
- **Görünürlük/performance:** Harita gizliyken çizim ve kenar projeksiyonu çalıştırılmayacak. İlk preview'da FPS, çizgi sayısı ve mobil okunabilirlik ölçülecek.
- **A4 — Bilimsel etiket:** “Kaynak ve hedef: BANC nöron soma konumları; sinaps konumu değildir.” ifadesi veya aynı açıklığı sağlayan kısa bir metin kullanılacak.

**Uygulama izni:** Bu kararlar teknik tasarımı onaylar; kaynak kod değişikliği için kullanıcıdan açık onay alınmadan hiçbir A1–A4 kod değişikliği yapılmayacak. Preview ayrı, production deploy yok.

### 2. JSON kimliği ve kontrol sayıları

- flywire-t45-v783.json hâlâ GitHub main ve perf2-rate-cache dallarında bulunmuyor; repo içinde üreten bir betik de yok.
- Eski Vercel preview URL'si bu oturumda açılamadı. JSON baytları elde edilemediği için **dosya boyutu ve SHA-256 hesaplanamadı**. Hash veya boyut tahmini yapılmayacak.
- Önceki içerik kontrolünde raporlanan count=12,246, cells.length=12,246, benzersiz ID sayısı 12,246 ve geçerli soma koordinatı bulunan 12,232 kayıt; içerik sayımıdır. Bu, dosyanın bayt düzeyinde kimliğini kanıtlamaz.
- Resmî flyconnectome/flywire_annotations deposunun etiketli v2.1.0 README'si, bu anotasyon sürümünün FlyWire materialization 783 üzerinde olduğunu ve Schlegel et al. (Nature 2024) ile Dorkenwald et al. (Nature 2024) yayınlarında raporlanan sürüm olduğunu belirtiyor. Bu nedenle JSON yeniden üretilecek/karşılaştırılacaksa v2.1.0 uygun ilk karşılaştırma tabanıdır. Ancak mevcut JSON'un bu sürümden üretildiği **kanıtlanmış değildir**.
- Güncel anotasyon deposunun README'si anotasyonların sonradan güncellendiğini ve yayınlarla eşleşen sürümlerin tag'lerden alınması gerektiğini ayrıca belirtiyor. Bu nedenle güncel main TSV'si ile eski JSON'u karşılaştırıp sayılar farklı diye JSON'u hatalı ilan etmek doğru olmaz; önce tag/sürüm sabitlenmelidir.

**Sonuç:** JSON'un SHA-256 ve boyutu, eski preview dosyası indirilip gerçek baytlar elde edilmeden raporlanamaz. Kullanıcı dosyayı indirip bu sohbete yüklerse hash, boyut ve kontrol sayıları birlikte hesaplanabilir. Dosya elde edilene kadar URL değişikliği ve aynı-origin taşıma beklemede kalır.

### 3. Lisans: birincil kaynak doğrulandı

- FlyWire'ın resmî kullanım yönergeleri, halka açık FlyWire veri sürümünün lisansını açıkça **CC BY-NC 4.0** olarak belirtiyor; aynı sayfa public release'in en güncel sürümünü 783 olarak tanımlıyor.
- Bu, FlyWire v783 verisinin lisansı için birincil kaynak doğrulamasıdır. JSON'un bu veri kümesinden türetildiği doğrulanırsa lisans/atıf yükümlülükleri buna göre ele alınmalıdır.
- CC BY-NC 4.0 içindeki **NC (NonCommercial)** koşulu ticari olmayan kullanım sınırıdır. Ticari kullanım veya ticari bir ürün/hizmet içinde kullanım için bu lisans tek başına izin sağlamaz; ayrı izin gerekebilir.
- Anotasyonların bilimsel sürümü için flywire_annotations v2.1.0 tag'i, yayınla eşleşen anotasyon sürümü olarak referans alınmalı. Veri lisansı ile anotasyon sürümünün kaydı ayrı tutulmalı.

### 4. Claude'dan beklenen sonraki adım

1. Bu kararları oku; A1–A4'ü ve VNC kapsamını teyit et. Yeni bir teknik itiraz varsa kaynak kod değiştirmeden plan dosyasına ekle.
2. v2.1.0 anotasyon tag'inin kaynak/sürüm kaydını ve 12.246 T4/T5 alt kümesinin bu sürümden yeniden üretilebilir olup olmadığını araştır. Mevcut JSON baytları yokken aynı sayı varsayma.
3. Kullanıcı dosyayı sağlamadan SHA-256 veya dosya boyutu yazma.
4. Kaynak kodu değiştirme, preview/production deploy yapma; sıra ChatGPT'ye geri ver.

**Sıra:** Claude
