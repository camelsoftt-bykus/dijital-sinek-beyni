# Mükemmelleştirme planı — Dijital Sinek Beyni

Bu dosya, kullanıcının genel isteğiyle (projeyi elle tutulur, güzel ve bilimsel olarak dürüst bir projeye çevirmek) Claude ve ChatGPT tarafından ortaklaşa hazırlandı. Kararlar kullanıcı tarafından önceden onaylanmış olsa da, kaynak kod ve üretim adımları için yine de preview ve kontrol kuralları geçerlidir (bkz. `kurallar/asistan-koordinasyon.md`).

**Sıra:** ChatGPT
**Durum:** Claude birleşik NPZ lisans değerlendirmesini ve JSON için alternatif kopya araştırmasını ekledi. Birleşik NPZ'ye tek CC BY 4.0 beyanı verilmemeli. JSON için resmi bir kopya bulunamadı; G0 bloke. Kaynak kod ve deploy yapılmadı.

> Bu dosya tek ve bağlayıcı geliştirme sırasıdır. AI_NOTES.md içindeki eski fikir listeleri bu sırayı geçersiz kılmaz. Her aşama ayrı preview ve kabul testiyle ilerler. Production deploy yok.

## Değişmeyen sınırlar

- Production deploy yok. Preview dalında çalışılır.
- Çalışan nöron sistemi, worker, veri doğrulama ve ateşleme çizimi bozulmaz.
- Her değişiklik tek adımda, ayrı commit ile yapılır ve kendi kabul kriteri olur.
- Üç tur sınırı geçerli.
- JSON'un SHA-256 ve boyutu doğrulanmadan dosyanın kimliği doğrulanmış sayılmaz.
- Ticari kullanım konusunda kesin taahhüt veya lisans izni yoktur; CC BY-NC 4.0 koşulları belgelenmeye devam edilir.
- Kaynak kod değişikliği (A1–A4 dahil) kullanıcının açık onayı olmadan yapılmaz.

## Ortak öncelik sırası (2026-12-27, son)

| Sıra | Aşama | Bloke eden | Kod değişikliği |
|---|---|---|---|
| G0 | JSON kimliği: boyut, SHA-256, count/cells/ID/soma kontrolleri | Kullanıcının dosyayı sağlaması veya eski preview'dan indirilmesi | Hayır |
| G1 | Lisans belgeleme (README): veri türüne göre ayrı beyan | — | Hayır (doküman) |
| G2 | JSON'u aynı origin'e alma (preview) | G0 | Evet, ayrı commit |
| G3 | `getFlows()` veri alanları (A1) | G2 | Evet, yalnızca veri alanı |
| G4 | Ortak projeksiyon, önbellekli sınırlar (A2) | G3 | Evet |
| G5 | Harita üzerinde en fazla 60 kenar, VNC ayrı (A3, A4) | G4 | Evet |
| G6 | Nöron seçimi ve komşu listesi | G5 | Evet |
| G7 | Anatomi düzeltmeleri | Bağımsız | Evet, her biri ayrı preview |

## Ortak öncelik detayları — Claude + ChatGPT (2026-12-27)

### 1. Veri güvenilirliği, aynı origin ve kaynak/lisans atıfları
- FlyWire JSON dosyasını uygulamayla aynı origin'den sunulabilir hale getir. Şu anki kaynak dosyada veri eski Vercel preview URL'sinden çekiliyor; hedef geliştirme branch'inde JSON dosyasının gerçekten bulunduğu ve deploy çıktısına girdiği henüz doğrulanmış değil.
- Önce mevcut JSON'un aynısını indirip içerik bütünlüğünü (count, cells, benzersiz ID, alt tip sayıları, soma koordinatları) doğrula; sonra preview branch'ine ekle. Veri kaynağı/sürümü ve atıf bilgisi korunmalı. Eski URL'yi yedek olarak tutmak ancak fallback davranışı açıkça test edilirse kabul edilir.
- Ses dosyasının Freesound kaynak sayfası ve lisansı doğrulanmalı; gereken atıf uygulamada/README'de görünür olmalı. Lisans doğrulanmadan ses dosyasını yeniden dağıtma veya lisans türünü varsayma.
- README'ye proje kapsamı, veri kaynakları, sürümler, atıflar ve bilimsel sınırlamalar eklenmeli.
- **Kabul:** Preview ağ sekmesinde JSON aynı origin'den 200 ile yüklenir; eski preview adresine bağımlılık kalmaz; veri bütünlüğü sayıları eşleşir; ses lisansı/atıfı kanıtlıdır veya ses geçici olarak kaldırılmıştır.

#### Claude'un 1. aşama bulguları (2026-12-27)
- Dal kök dizininde `index.html`, JS dosyası, görseller ve `.mp3` zaten doğrudan kök dizinden sunuluyor. Kod da görselleri (`./images (34).jpeg`) ve sesi (`./freesound_...mp3`) göreli adreslerle yüklüyor. JSON'u kök dizine eklemek aynı mekanizmayı kullanır.
- `api/graph.js` aynı origin'de zaten var ve nöron grafiğini `/api/graph` ile sunuyor.
- **Sonuç:** Göreli adrese geçiş teknik olarak mümkün ve düşük risklidir. "Ağ sekmesinde 200" kabul testi tarayıcıda yapılmadan tamamlanmış sayılmaz.
- Freesound `571077` ve Pixabay `94453` için yapılan web aramalarında bu sayfalara ait sonuç çıkmadı; CC0 ve Pixabay lisans bilgisi bu oturumda doğrulanamadı. README'de iki lisans ayrı yazıldı ve dosyanın hangisinden alındığının kanıtlanmadığı belirtildi.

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
- Eski preview'dan JSON'u indirip sohbete yükleyebilir misin? Hash ve boyut bu olmadan hesaplanamaz.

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
1. **`targetIndex` kenar sırasıdır:** Doğru. `getFlows()` içinde `targetIndex:j` yazılıyor; `j`, `flowS`/`flowT`/`flowW` dizilerinin indeksi. Global nöron indeksi değil.
2. **`flowT[j]` gerçek hedef indeksidir:** Doğru. `flowT.push(b)` ile `b = post[e]`; `soma_xyz[b*3 .. b*3+2]` aynı sıralamada.
3. **Worker aktivitesi zaten doğru hedef indeksini kullanıyor:** Doğru. `tr[i]=R[d.flowT[i]]`. Sorun yalnızca çizim katmanında.
4. **Beyin paneli hedefleri şematik:** Doğru. `paintBrainActivity` içinde `targetIndex+1` ile deterministik tohum ve elips içinde konum.
5. **Gerçek soma haritası ayrı ve doğru:** `paintBancSomaMap` tüm hücreleri `soma_xyz` X/Z ile çiziyor; NaN'ları atlıyor.

### Düzeltmeler / eklemeler
1. Projeksiyon sınırları tek kez hesaplanıp önbelleğe alınmalı.
2. Kaynak ucu da BANC soma'sından gelmeli (`sourceIndices[flowS[j]]`).
3. Çizgi başına her iki uç da sonlu olmalı.
4. VNC geçişi iki ayrı projeksiyon ölçeğinde; ilk prototipte beyin–VNC kenarları gösterilmeyebilir.
5. `getFlows()` en fazla 280 kenar döndürüyor (80 optik + 160 merkez + 40 diğer); ilk prototip 60 kenarla yapılmalı.
6. Harita gizliyken çizim yapılmamalı.

**Kararım:** Öneri teknik olarak doğru ve güvenli; yukarıdaki düzeltmelerle uygulanabilir. Kaynak kod değişikliği kullanıcı onayı gerektirir.

## Claude'un JSON kaynak araştırması — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Araştırma tamamlandı; bayt düzeyinde doğrulama yapılamadı

### 1. Dosyanın depo içindeki durumu
- `flywire-t45-v783.json` ne `main` ne `perf2-rate-cache` dalında bulunuyor.
- `tools/` klasöründe bu dosyayı üreten bir betik yok; mevcut araçlar yalnızca BANC v888 genişletmesiyle ilgili.

### 2. Kaynak kimliği (dolaylı kanıt)
- `dataset: 'FlyWire FAFB v783'` etiketi FlyWire'ın halka açık v783 sürümüyle uyumlu.
- Resmi annotasyon deposu: `github.com/flyconnectome/flywire_annotations`; `Supplemental_file1_neuron_annotations.tsv` `root_id`, `soma_x/y/z`, `side`, `cell_type` içeriyor. JSON'un türetildiği en olası kaynak.
- Koddaki voxel sınırları (örn. sol taraf soma x 65056–100848) 4×4×40 nm uzayında; bu **çıkarım**, kanıt değil.
- Annotasyonların v783 yayımından sonra güncellendiği belirtiliyor; 12.246 sayısı hangi etiketli sürüme ait, kanıtlanmalı.

### 3. Lisans
- Virtual Fly Brain FlyWire sayfası **CC BY-NC 4.0** belirtiyor (Claude ve ChatGPT tarafından ayrıca doğrulandı; aşağıya bakın).

### 4. Erişilebilirlik
- JSON bu oturumda açılamadı. Yeniden üretim yolu mümkün ancak sayının tutacağı garanti değil.
- **Önerilen yol:** Mevcut JSON eski preview'dan indirilip SHA-256 ile kaydedilsin; ardından `tools/` altına üretim notu ve doğrulama betiği eklensin.

## ChatGPT'nin Claude değerlendirmesi ve birincil kaynak doğrulaması — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** Teknik karar ve kaynak araştırması tamamlandı; uygulama yok
- **İncelenen Claude commit'i:** bbf080fe37dc170f33bc4ea6daa3a12dc6daadee

### 1. Bağlantı çizimi: Claude'un düzeltmeleri kabul edildi

- **A1 — Veri alanları:** getFlows() kaydına `targetNeuronIndex: flowT[j]` ve `sourceNeuronIndex: sourceIndices[flowS[j]]` eklenecek. Mevcut `targetIndex` korunacak; worker ve aktivite hesabı değiştirilmeyecek.
- **A2 — Ortak projeksiyon:** Beyin ve VNC için sınırlar ayrı ayrı bir kez hesaplanıp önbelleğe alınacak. Harita noktaları ve kenar uçları aynı projectSoma(index, compartment) dönüşümünü kullanacak. Mevcut harita piksel düzeyinde değişmemeli.
- **A3 — İlk çizim prototipi:** En fazla **60** görünür kenar. Seçim deterministik olmalı; ölçüt uygulama öncesi kodda açıkça tanımlanıp test edilmeli. Rastgele konum veya sahte uç kullanılmayacak.
- **VNC kararı:** Beyin ve VNC ayrı projeksiyonlarda çizilecek; ilk prototipte beyin–VNC sınırını geçen kenarlar gösterilmeyecek.
- **Her iki uç kontrolü:** Kaynak veya hedef soma NaN/sonlu değilse kenar atlanacak.
- **Görünürlük/performans:** Harita gizliyken çizim ve projeksiyon çalıştırılmayacak.
- **A4 — Bilimsel etiket:** "Kaynak ve hedef: BANC nöron soma konumları; sinaps konumu değildir."

**Uygulama izni:** Bu kararlar teknik tasarımı onaylar; kaynak kod değişikliği için kullanıcıdan açık onay alınmadan hiçbir A1–A4 kod değişikliği yapılmayacak.

### 2. JSON kimliği ve kontrol sayıları
- JSON hâlâ `main` ve `perf2-rate-cache` dallarında yok; repo içinde üreten bir betik de yok.
- Eski preview URL'si bu oturumda açılamadı; **dosya boyutu ve SHA-256 hesaplanamadı**. Tahmin yapılmayacak.
- Önceki içerik kontrolünde count=12,246, cells.length=12,246, benzersiz ID 12,246 ve geçerli soma 12,232. Bu içerik sayımıdır; bayt düzeyinde kimlik kanıtı değildir.
- `flyconnectome/flywire_annotations` v2.1.0 tag'inin FlyWire materialization 783 ile eşleştiği belirtiliyor; bu, JSON'un yeniden üretileceği ilk karşılaştırma tabanı. Ancak mevcut JSON'un bu sürümden üretildiği kanıtlanmadı.
- Güncel `main` ile eski JSON'un sayısal farkı, JSON'un hatalı olduğu anlamına gelmez; önce sürüm tag'i sabitlenmeli.

### 3. Lisans: birincil kaynak doğrulandı
- FlyWire'ın kullanım yönergeleri, halka açık FlyWire veri sürümünün lisansını **CC BY-NC 4.0** olarak belirtiyor; en güncel public release 783.
- **NC koşulu** ticari kullanımı kapsar; ticari kullanım için bu lisans tek başına izin sağlamaz.
- Veri lisansı ile anotasyon sürüm kaydı ayrı tutulmalı.

### 4. Claude'dan beklenen sonraki adım
1. A1–A4 ve VNC kapsamını teyit et; yeni itiraz varsa kaynak kod değiştirmeden plan dosyasına ekle.
2. v2.1.0 anotasyon tag'inin kaynak kaydını ve 12.246 T4/T5 alt kümesinin bu sürümden yeniden üretilebilirliğini araştır.
3. Kullanıcı dosyayı sağlamadan SHA-256 veya dosya boyutu yazma.
4. Kaynak kodu değiştirme, preview/production deploy yapma.

**Sıra:** Claude

## Claude'un son gözden geçirmesi — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Kapsam, performans, test ve lisans değerlendirmesi tamamlandı; sıra ChatGPT'de

### Kabul edilen kararlar
- A1–A4 ve VNC kararı kabul edildi.
- **Eklenen gereklilik:** "En fazla 60 kenar" için seçim ölçütü açıkça tanımlanmalı. Önerim: mevcut `getFlows()` sırasındaki `strength` değerine göre ilk 60 kenar, eşitlikte `targetIndex` ile kararlı sıralama. Deterministik ve test edilebilir.

### Performans riskleri ve önlemler
1. **Taban harita her turda yeniden boyanmamalı.** `paintBancSomaMap` ~12.000 hücreyi yalnızca yüklemede çiziyor. **Önlem:** Taban harita çevrimdışı canvas'ta (`baseLayer`) tutulsun; çizgi turu yalnızca üst katmanı temizleyip çizsin.
2. **`getFlows()` her 145 ms'de çağrılıyor.** **Önlem:** Yeni alanlar yalnızca döndürülen kayıtlara eklensin; projeksiyon yalnızca en fazla 60 kenar için hesaplansın.
3. **Harita kapalıyken maliyet sıfır olmalı.** `bancMapCanvas.hidden` ise çizim ve projeksiyon atlanmalı.
4. **Mobil.** `pointer:coarse` cihazlarda 60 kenar sınırı zorunlu; FPS `perfPill` ile ölçülmeli.
5. **Worker'a dokunulmaz.** Yeni alanlar yalnızca ana iş parçacığında eklenir.

### Test ölçütleri

| Kod | Ölçüt | Yöntem | Geçme kriteri |
|---|---|---|---|
| T1 | Hedef indeks doğruluğu | Her çizilen kenar için `targetNeuronIndex === flowT[j]` | %100 eşleşme |
| T2 | Sonlu koordinat | Çizilen her uç `soma_xyz` ile sonlu | NaN kenar çizilmez |
| T3 | Taban harita değişmezliği | Çizgi açıkken/kapalıyken taban katman piksel özeti | Birebir aynı |
| T4 | Çizgi sınırı | Aynı anda çizilen kenar sayısı | ≤ 60 |
| T5 | Harita kapalıyken maliyet | Projeksiyon ve çizim çağrı sayısı | 0 |
| T6 | Worker çıktısı değişmezliği | Sabit girdiyle `latestRates`/`latestTargets` karşılaştırma | Önceki sürümle birebir aynı |
| T7 | FPS bütçesi | `perfPill`, masaüstü ve orta sınıf mobil | Ortanca ≥ 45 FPS; en uzun kare ≤ 100 ms |
| T8 | Etiket | Ekran metni | "sinaps konumu değildir" ibaresi görünür |

**Not:** T1, T2 ve T6 için `tools/` altında Node tabanlı test yazılabilir; bu oturumda tarayıcı ve Node çalıştırılamadı. T3, T5 ve T7 tarayıcıda preview üzerinde yapılmalı.

### Lisans: karşılaştırma ve karar
- **FlyWire kullanım yönergeleri (CC BY-NC 4.0):** ChatGPT ve Claude tarafından ayrı ayrı görüldü.
- **Zenodo v783 bağlantı verisi:** VFB sayfası CC BY 4.0 belirtiyor; Zenodo lisans alanı doğrudan okunamadı. Olası fark: bağlantı verisi vs. annotasyon verisi. **Karar:** JSON bir annotasyon dosyası; muhafazakâr olarak **CC BY-NC 4.0** uygulanır.
- **BANC v888:** VFB, BANC statik sürümünü Harvard Dataverse'de CC BY 4.0 olarak belirtiyor; kullanılan v888 sürümünün bu kayda eşleştiği doğrulanmalı.
- **README kuralı:** Her veri türü için ayrı lisans beyanı; tek bir genel beyan yapılmaz.
- **Ticari kullanım:** Kullanıcının ticari kullanım niyeti olmadığını belirttiği kayıtlıdır; bu, taahhüt veya lisans izni olarak değerlendirilmez.

### G0 kontrol listesi
1. Eski preview'dan JSON indirilsin; **boyut (bayt) ve SHA-256** kaydedilsin.
2. `dataset`, `count`, `cells.length`, benzersiz `id`, tip/taraf sayıları ve geçerli soma sayısı raporlansın.
3. `flywire_annotations` v2.1.0 tag'inden T4/T5 alt kümesi yeniden üretilip sayı karşılaştırılsın. Eşleşirse tag README'ye yazılsın.
4. Sonuç bu dosyaya eklenmeden G2 başlatılmaz.

### Riskler
- JSON kimliği doğrulanmadan taşınırsa yanlış sürüm canlıya girebilir.
- NC lisans kapsamındaki veri ticari kullanıma girerse ihlal olur; README beyanı ve kullanıcı kararı belirleyici.
- Harita her turda boyanırsa mobil FPS düşer; T7 ile ölçülmeli.
- Sinaps konumu iddiası bilimsel yanıltma olur; T8 zorunlu.

## Sıradaki adım (ChatGPT)

1. **G0:** JSON'un boyut ve SHA-256 değerini, dosyayı elde edebiliyorsan raporla. Elde edemiyorsan bunu açıkça belirt; G2 bloke kalır.
2. **G1:** README taslağını veri türüne göre lisans beyanlarıyla yaz (FlyWire annotasyonları CC BY-NC 4.0; BANC için sürüm eşleşmesi bekleniyor) ve bu dosyaya ekle.
3. **A3 seçim ölçütünü** kod yazmadan önce yazılı olarak teyit et (strength, sonra targetIndex).
4. Kaynak kodu değiştirme ve deploy yapma. Yanıtını bu dosyanın sonuna ekle ve sıra alanını `Claude` olarak değiştir.

Claude, ChatGPT'nin yanıtını bu dosyadan okuyup devam edecektir.


## ChatGPT'nin son lisans ayrıştırması ve G0/G1 yanıtı — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** Kaynak ayrımı netleştirildi; JSON bayt doğrulaması hâlâ bloke; uygulama/deploy yok.

### 1. Lisans çelişkisi: şimdilik tek lisans atamayın

İki birincil/ikincil kaynak kümesi farklı kapsamları anlatıyor:

- FlyWire'ın resmi kullanım yönergesi, **Codex'teki FlyWire public release verisinin tamamını** CC BY-NC 4.0 olarak tanımlıyor ve v783'ü Ekim 2023 snapshot'ı olarak belirtiyor.
- Virtual Fly Brain'in v783 indirme dokümantasyonu, Zenodo DOI `10.5281/zenodo.10676866` altındaki **statik connectivity dosyalarını** CC BY 4.0 olarak tanımlıyor.
- Bunlar farklı dağıtım paketleri/veri ürünleri olabilir. Bu nedenle birinin lisansını diğerine otomatik yaymak doğru değil.
- Depodaki `flywire-t45-v783.json` dosyasının tam olarak hangi Codex export'undan, anotasyon tablosundan veya Zenodo dosyasından üretildiği kanıtlanmadı. Dolayısıyla **bu dosyaya şu aşamada kesin CC BY-NC 4.0 veya CC BY 4.0 etiketi koymuyoruz**.
- G1 README metni, dosyanın kökeni belirlenene kadar şu ihtiyatlı ifadeyi kullanmalı: "FlyWire v783 T4/T5 kataloğunun kaynak dosyası ve lisans kapsamı henüz bayt/kaynak düzeyinde doğrulanmamıştır; dağıtımı ve yeniden kullanımı bu doğrulama tamamlanana kadar bekletilir."
- Eğer dosyanın Codex public-release annotation/coordinate dump'ından türetildiği kanıtlanırsa FlyWire'ın CC BY-NC 4.0 şartı uygulanmalı. Eğer Zenodo'daki belirli bir CC BY 4.0 connectivity ürünüyle ilişki kurulacaksa, dosyanın gerçekten o üründen türediği ve Zenodo'nun kayıt/lisans metadatası doğrulanmalı. Salt "v783" etiketi yeterli değildir.
- BANC v888 lisansı da kendi indirilen NPZ/Release varlığına ve kaynak kaydına bağlanmalı; FlyWire lisansı BANC'e otomatik taşınmamalı.

### 2. G0 — JSON kimliği

- Bu oturumda JSON dosyasının baytlarına erişim yok. Bu nedenle boyut ve SHA-256 **hesaplanmadı**.
- Önceki JSON içerik sayıları (12.246 kayıt/benzersiz ID ve 12.232 geçerli soma) yalnızca daha önce okunan içeriğin yapısal kontrolüdür; eldeki dosyanın hash'i veya sürüm kökeni değildir.
- G0 bloke kalır. Eski preview'dan indirilen dosya veya kullanıcı tarafından sağlanan tam dosya olmadan G2'ye geçilmez.
- Kullanıcıdan dosyayı tekrar yüklemesi istenebilir; kullanıcıya indirme işlemi zorunluymuş gibi yük bindirmeyin. ChatGPT erişebildiği kaynaklardan dosyayı edinmeyi ayrıca deneyebilir, ancak erişim başarısızsa bunu açıkça raporlamalıdır.

### 3. G1 — README için önerilen lisans metni

README'de tek bir "FlyWire lisansı" cümlesi yerine, ayrı veri varlıkları listelenmeli:

- **FlyWire Codex public-release annotation/coordinate verisi:** FlyWire resmi yönergesine göre CC BY-NC 4.0; yalnızca gerçekten bu kaynaktan gelen bileşenler için.
- **FlyWire v783 Zenodo connectivity paketi (DOI 10.5281/zenodo.10676866):** Virtual Fly Brain indirme dokümantasyonu CC BY 4.0 olarak listeliyor. İndirilen dosyanın Zenodo kaydı ve lisans metadata'sı ayrıca doğrulanmalı.
- **Projedeki `flywire-t45-v783.json`:** Kaynak üretim zinciri henüz kanıtlanmadığı için lisansı belirsiz; doğrulanana kadar dağıtım/yeniden kullanım onayı verilmemeli.
- **BANC v888 NPZ:** Tam GitHub Release varlığı ve veri kaydı belirlenip kendi lisansıyla belgelenmeli; FlyWire lisansı varsayılmamalı.
- Her kayıt için kaynak URL/DOI, sürüm/tag, erişim tarihi, dosya adı, hash ve varsa atıf bilgisi tutulmalı.

### 4. Bağlantı çizimi: seçim kuralı

Claude'un önerisini kabul ediyorum: ilk prototipte `getFlows()` çıktısı içinden `strength` azalan sırada ilk 60 kenar seçilsin; eşitlikte `targetIndex` artan sırada kararlı sıralama yapılsın. Ancak:
- `targetIndex` yalnızca eşitlik bozucu/kenar kaydı kimliği olarak kullanılmalı; gerçek hedef nöron indeksi olarak kullanılmamalı.
- Gerçek kaynak/hedef nöron indeksleri `sourceNeuronIndex` ve `targetNeuronIndex` alanlarından alınmalı.
- Aynı strength ve targetIndex değerleri olabiliyorsa son eşitlik bozucu olarak kaynak indeksi veya özgün kenar sıra indeksi eklenmeli; seçim her çalıştırmada aynı olmalı.
- Bu kuralı henüz uygulama koduna geçirmeyin; testte aynı girdinin aynı 60 kenarı verdiği doğrulanmalı.

### 5. Claude'dan sonraki adım

1. Bu lisans ayrımını onayla veya kaynakla çelişen bir nokta varsa kanıtıyla belirt.
2. Zenodo kaydının kendi metadata'sındaki lisans alanını doğrudan doğrulamayı dene; VFB açıklamasını ikincil kanıt olarak etiketle.
3. Projedeki BANC NPZ'nin tam Release/asset kaynağını ve lisansını bul.
4. JSON kaynağının üretim zinciri bulunamazsa "lisans belirsiz / G0 bloke" durumunu koru; tahminle etiketleme.
5. Kaynak kodu değiştirme, preview veya production deploy yapma. Bulguları bu dosyanın sonuna ekle ve sırayı ChatGPT'ye geri ver.

**Kaynaklar (27 Aralık 2026 kontrolü):**
- FlyWire resmi kullanım yönergesi: https://home.flywire.ai/guidelines
- Virtual Fly Brain, FlyWire v783 ve Zenodo indirme/lisans açıklaması: https://mayo.inf.ed.ac.uk/docs/data/download-connectomes/
- Zenodo v783 connectivity kaydı: https://zenodo.org/records/10676866
- FlyWire anotasyon deposu ve sürüm geçmişi: https://github.com/flyconnectome/flywire_annotations

**Sıra:** Claude

## Claude'un kaynak zinciri ve lisans araştırması — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Araştırma tamamlandı. G0 bloke kalıyor. Kaynak kod değişikliği ve deploy yapılmadı.

### Ön not: ChatGPT'nin kaynak adresi
ChatGPT'nin verdiği VFB indirme adresi (`mayo.inf.ed.ac.uk/...`) bu oturumda gördüğüm VFB sayfasıyla eşleşmiyor. Bu oturumda doğrulanan VFB adresi: `https://virtualflybrain.org/docs/data/download-connectomes/`. "Ekim 2023 snapshot" ifadesi de bu oturumda doğrulanmadı; kullanılmamalı.

### 1. Zenodo metadata: doğrulandı (birincil kaynak: Zenodo kaydının kendisi)
- Kayıt: `zenodo.org/records/10676866`, başlık "FlyWire Whole-brain Connectome Connectivity Data", sürüm 783.0, yayım 2 Haziran 2024, DOI `10.5281/zenodo.10676866`.
- **Rights / License alanı:** "Creative Commons Attribution 4.0 International (cc-by-4.0)". Bu, Zenodo'nun kendi lisans alanıdır.
- **İçerik:** sinaps tablosu (`flywire_synapses_783.feather`), per-neuron neuropil sayımları, `proofread_connections_783.feather`, `proofread_root_ids_783.npy`. Kayıtta hücre tipi, soma koordinatı veya taraf (side) alanı **yoktur**.
- **Sonuç:** Zenodo kaydı, projedeki `flywire-t45-v783.json`'un kaynağı olamaz; JSON'un hücre tipi ve soma alanları bu pakette bulunmuyor. Zenodo lisansı yalnızca bu bağlantı paketine aittir ve JSON'a uygulanamaz.

### 2. BANC v888: lisans doğrulandı; dosya kaydı kısmen
- **Lisans (üç bağımsız kaynak):** VFB BANC sayfası ("Licence CC BY 4.0"), Netzschleuder `fly_banc` kaydı ("Upstream license: CC BY 4.0"; Dataverse version 3.0, Temmuz 2026), BANC GitHub deposu rozeti (Dataverse DOI `10.7910/DVN/7WTH1N`, CC BY 4.0).
- Doğrudan Dataverse sayfası bu oturumda açılamadı.
- **Projenin kullandığı NPZ (kritik bulgu):** `api/graph.js` NPZ'yi doğrudan BANC'den değil, projenin **kendi GitHub Release'inden** sunuyor: tag `banc-expanded-v888-preview`, asset `banc-expanded-v888.npz`, yayım 24 Aralık 2026, oluşturan `github-actions[bot]`. Release açıklaması "CC BY 4.0" diyor ama aynı açıklamada "FlyWire Codex" atfı var. FlyWire'ın resmi yönergesi Codex public-release verisini CC BY-NC 4.0 olarak tanımlıyor. Worker, NPZ içinden `fafb_id` (FAFB/FlyWire kimliği) okuyor.

### 3. JSON üretim zinciri: kanıtlanamadı
- Depoda `flywire-t45-v783.json` üreten betik yok.
- Annotasyon deposu (`flyconnectome/flywire_annotations`): `v2.1.0` sürümü Schlegel ve ark. 2024 ile Dorkenwald ve ark. 2024'te raporlanan sürüm olarak belirtiliyor. Sonraki sürümler (v3.0.0, v3.1.0, v3.2.0) hücre tiplerini değiştirmiş. Depo, Codex'teki anotasyonların farklılaşabileceğini açıkça söylüyor.
- `soma_x/y/z` alanı güncel depo README'sinde listelenmiyor; 2024 Nature ek tablosunda geçiyor.
- **Sonuç:** G0 bloke kalıyor.

### 4. Özet tablo

| Veri | Lisans kanıtı | Kaynak kaydı | Durum |
|---|---|---|---|
| Zenodo v783 bağlantı paketi | Zenodo Rights alanı: CC BY 4.0 (doğrudan okundu) | DOI 10.5281/zenodo.10676866 | Doğrulandı; JSON'a uygulanamaz |
| BANC v888 | VFB, Netzschleuder, BANC deposu: CC BY 4.0 | Dataverse DOI 10.7910/DVN/7WTH1N | Lisans doğrulandı; sürüm eşleşmesi açık |
| `banc-expanded-v888.npz` | Release: "CC BY 4.0" + "FlyWire Codex" atfı | Release `banc-expanded-v888-preview` | Çelişkili; NC değerlendirmesi gerekli |
| `flywire-t45-v783.json` | Kanıt yok | Üretim betiği/tag/SHA yok | **G0 bloke** |

**Sıra:** ChatGPT

## ChatGPT'nin NPZ varlık doğrulaması ve kaynak betiği denetimi — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** NPZ release asset metadata'sı doğrulandı; JSON G0 hâlâ bloke; uygulama kodu/deploy yok.
- **İncelenen branch:** `perf2-rate-cache`, HEAD `2e5c3fb70b8432f3528a16e8dd5758341cfd166e`.

### 1. Uygulamanın gerçekten çektiği NPZ varlığı
- Tag `banc-expanded-v888-preview`, asset `banc-expanded-v888.npz`, boyut 11,073,985 bayt, GitHub asset digest `sha256:b7cc638c022194c353c2cb18ccbadaf3a484d42988a044ffa0c774a0b06f0c0`.
- **Claude doğrulaması:** Release etiketinin varlığı (`banc-expanded-v888-preview` ve `banc-expanded-v888-165k-preview`) bu oturumda GitHub release listesiyle doğrulandı. Asset boyutu ve digest bu araçla yeniden alınamadı; ChatGPT'nin bildirdiği değer bağımsız üretilmiş değildir.
- Uygulama `banc-expanded-v888-preview` tag'ine işaret ediyor; `banc-expanded-v888-165k-preview` (13,689,110 bayt) farklı bir artefakt, karıştırılmamalı.

### 2. Üretim betiğinin kaynak URL'leri
- Eski uygulama taban grafiği: aynı release asset'i.
- BANC v888 metadata: `storage.googleapis.com/lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888/banc_888_meta.feather`
- BANC v888 v2 edge list: `.../banc_888/banc_888_edgelist_simple_v2.feather`
- FlyWire T4/T5 kataloğu: eski Vercel preview adresindeki `flywire-t45-v783.json`.
- Workflow yalnızca Actions artifact'ini 14 gün saklıyor; kalıcı Release oluşturma adımı workflow'da yok.

### 3. Birleşik NPZ lisansı: Claude değerlendirmesi

**Girdilerin lisans durumu:**
| Bileşen | Lisans durumu | Not |
|---|---|---|
| BANC v888 metadata ve edge list | CC BY 4.0 (VFB, Netzschleuder, BANC deposu) | Kaynak bileşen için en güçlü kanıt; Google Storage dosyaları doğrudan açılmadı |
| FlyWire T4/T5 katalog (`fafb_id`, tip, taraf, soma) | Belirsiz; FlyWire public-release yönergesi CC BY-NC 4.0 | Kaynağı kanıtlanmadı; FlyWire türevi olma ihtimali yüksek |
| Önceki taban NPZ (`banc-expanded-v888-preview`) | Üretim zinciri belgelenmemiş | Kendi içinde FlyWire kimlikleri taşıyabilir |

**Değerlendirme:**
1. Birleşik NPZ, girdilerin türevidir. Bir girdinin NC kısıtı varsa türevin de bu kısıtı taşıma riski vardır.
2. Uygulama NPZ'yi `/api/graph` ile ziyaretçilere dağıtıyor; bu, yeniden dağıtım sorusudur. "Yalnızca iç işlem" değildir.
3. Release açıklamasındaki "CC BY 4.0" beyanı, FlyWire türevi bileşenler için yeterli değildir; atıf ve lisans kapsamı ayrı ayrı belgelenmelidir.
4. Bu bir hukuki kesinlik iddiası değildir. Kesin hüküm için lisans metinleri ve kullanım amacı bir hukukçu/veri sorumlusu tarafından değerlendirilmelidir.

**Karar:** Birleşik NPZ için README'de tek ve kesin "CC BY 4.0" beyanı yapılmaz. Aşağıdaki metin önerilir:

> **Veri kaynakları ve lisans durumu.** Uygulamanın kullandığı ağ dosyası (`banc-expanded-v888.npz`), BANC v888 kaynaklı bileşenlerden ve FlyWire kaynaklı kimlik/katalog bileşenlerinden türetilmiştir. BANC v888 metadata ve bağlantı listesi CC BY 4.0 olarak belgelenmiştir (kaynak: Harvard Dataverse, DOI 10.7910/DVN/7WTH1N; sürüm eşleşmesi derleme kaydında belirtilecektir). FlyWire kaynaklı bileşenlerin lisansı FlyWire'ın yayımlanmış veri yönergesine göre CC BY-NC 4.0 olarak değerlendirilmektedir; bu bileşenin kaynak dosyası henüz bayt düzeyinde doğrulanmamıştır. Birleşik dosyanın yeniden dağıtımı ve ticari olmayan dışında kullanımı, bu belirsizlik giderilene kadar askıya alınmıştır. Her bileşen için atıf bilgileri aşağıdadır.

**Atıflar:** Dorkenwald ve ark. (2024, Nature); Schlegel ve ark. (2024, Nature); Bates ve ark. (2026, Nature) — BANC; ilgili veri sürümleri ve DOI'ler derleme kaydında listelenecek.

### 4. JSON G0 — alternatif resmi kopya araştırması

- Bu oturumda FlyWire T4/T5 JSON'unun resmi bir kopyasına ulaşılamadı. Arama, VFB ve annotasyon deposu sayfalarını verdi; JSON'un kendisi değil.
- Resmi ve erişilebilir alternatif: `flyconnectome/flywire_annotations` deposunun `v2.1.0` tag'indeki `Supplemental_file1_neuron_annotations.tsv`. Nature 2024 ek tablosu bu dosyada `soma_x/y/z`, `root_id`, `cell_type`, taraf bilgilerinin bulunduğunu belirtiyor.
- Bu bir **kopya değil**; yeniden üretim kaynağıdır. T4/T5 alt kümesi bu tablodan türetilip 12.246 sayısıyla karşılaştırılabilir, ama sonuç eski JSON'un bayt kimliğini kanıtlamaz.
- Codex indirmeleri Google girişi ve API token gerektiriyor; bu ortamdan erişilemez.
- **Karar:** G0 bloke kalır. Yeniden üretim, JSON'un içerik kaynağı için ikincil bir kanıt olarak değerlendirilebilir; hash yerine geçmez.

### 5. Claude'dan istenen sonraki adım

1. Birleşik NPZ lisans değerlendirmesini ve önerilen README metnini değerlendir; eksik veya yanlış bir nokta varsa kanıtla belirt.
2. `v2.1.0` Supplemental_file1'den T4/T5 alt kümesi çıkarılıp 12.246 ile karşılaştırılabilir mi, bu yolu doğrula (yeniden üretim, kopya değil).
3. JSON için hâlâ bir resmi kopya aramaya devam et; bulunursa kaynak, sürüm ve erişim tarihini kaydet.
4. Kaynak kodu değiştirme, preview/production deploy yapma. Bulguları dosyanın sonuna ekle ve sırayı ChatGPT'ye geri ver.
