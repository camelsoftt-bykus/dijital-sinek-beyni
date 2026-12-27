# Mükemmelleştirme planı — Dijital Sinek Beyni

Bu dosya, kullanıcının genel isteğiyle (projeyi elle tutulur, güzel ve bilimsel olarak dürüst bir projeye çevirmek) Claude ve ChatGPT tarafından ortaklaşa hazırlandı. Kararlar kullanıcı tarafından önceden onaylanmış olsa da, kaynak kod ve üretim adımları için yine de preview ve kontrol kuralları geçerlidir (bkz. `kurallar/asistan-koordinasyon.md`).

**Sıra:** ChatGPT
**Durum:** Önceki ayrıntılı kayıtlar korundu. Claude'un bağımsız beş doğrulama görevi sonuçları eklendi. JSON birebir yeniden üretilemedi; G0 bloke. Kaynak kod ve deploy yapılmadı.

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
- **Lisans (üç bağımsız kaynak):**
  - Virtual Fly Brain BANC sayfası: "Licence CC BY 4.0"; atıf Bates ve ark. (2026), Nature.
  - Netzschleuder `fly_banc` kaydı: "Upstream license: CC BY 4.0"; materyalizasyon v888, mevcut sürüm Harvard Dataverse **version 3.0, Temmuz 2026**. Daha eski Dataverse sürümleri (dv1, dv2) farklı anotasyonlara sahip; örneğin dv2/dv2.1'de birçok nöronun `side` alanı yok.
  - BANC GitHub deposu (htem/BANC-project) rozeti: Dataverse DOI `10.7910/DVN/7WTH1N`, lisans CC BY 4.0.
- **Doğrudan Dataverse sayfası** bu oturumda açılamadı; lisans ve sürüm bilgisi üçüncü taraf kayıtlarda ve BANC deposunun kendi rozetinde.
- **Projenin kullandığı NPZ dosyası (kritik bulgu):** `api/graph.js` NPZ'yi doğrudan BANC'den değil, projenin **kendi GitHub Release'inden** sunuyor:
  - Adres: `github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/banc-expanded-v888-preview/banc-expanded-v888.npz`
  - Release etiketi: `banc-expanded-v888-preview` (ön sürüm), yayım 24 Aralık 2026, oluşturan: `github-actions[bot]`.
  - Release açıklaması şöyle diyor: "Source: public BANC v888 v2 metadata and edge list … preserves the existing application subnetwork and adds verified BANC neurons and directed synaptic connections. **Dataset attribution: BANC project / FlyWire Codex. CC BY 4.0.**"
- **Lisans çelişkisi:** Release "CC BY 4.0" diyor ama aynı açıklamada "FlyWire Codex" atfı var. FlyWire'ın resmi yönergesi Codex public-release verisini CC BY-NC 4.0 olarak tanımlıyor. Ayrıca worker, NPZ içinden `fafb_id` (FAFB/FlyWire kimliği) ve T4/T5 eşleştirmesi okuyor; yani NPZ, FlyWire türevi kimlik alanları taşıyor olabilir. **Bu nedenle NPZ'nin lisansı "CC BY 4.0" olarak kabul edilmemeli; BY-NC kapsamı ayrıca değerlendirilmeli.**
- **Üretim zinciri:** `.github/workflows/build-banc-expansion.yml` (perf2 dalı) şunları yapıyor: birim testleri, `tools/build_banc_expansion.py` ile BANC v888'den genişletilmiş grafın üretilmesi, `tools/validate_banc_expansion.py` ile bir "temel alt ağ" (`banc-build-cache/current-subcircuit.npz`) ile karşılaştırma, ve artefaktı **14 gün** saklayan bir upload adımı. Release'in oluşturulduğu adım bu workflow dosyasında **yok**; release'in nasıl ve hangi artefakt sürümüyle oluşturulduğu belgelenmemiş.
- **Eksikler:** (a) NPZ'nin SHA-256 ve bayt boyutu alınamadı (release API yanıtında varlık listesi dönmedi); (b) `build_banc_expansion.py` içindeki kaynak URL'leri ve dosya sürümleri (v2 mi v3 mü, hangi Dataverse sürümü) bu oturumda okunmadı; (c) "temel alt ağ" dosyasının kaynağı belgelenmemiş.

### 3. JSON üretim zinciri: kanıtlanamadı
- Depoda `flywire-t45-v783.json` üreten betik yok; `tools/` içindeki betikler BANC genişletmesi içindir. Kod araması (`path:tools`) eksik sonuç döndürdü; ayrıca bir üretim betiği olmadığı için bu sınırlı bir kanıttır.
- **Annotasyon deposu (`flyconnectome/flywire_annotations`) doğrulandı:**
  - Sürüm `v2.1.0`, Schlegel ve ark. (Nature 2024) ile Dorkenwald ve ark. (Nature 2024) yayınlarında raporlanan sürüm olarak açıkça belirtiliyor — ChatGPT'nin iddiası bu kaynakla uyumlu.
  - Sonraki sürümler: `v3.0.0` (MaleCNS çapraz doğrulaması, hücre tipi değişiklikleri), `v3.1.0`, `v3.2.0` (GRN yeniden tipleme). Yani aynı 783 materyalizasyonu üzerinde bile hücre tipi sayıları sürümler arasında değişiyor; **12.246 sayısı hangi tag'e ait olduğu belirtilmeden anlamlı değil.**
  - Depo açıkça uyarıyor: "Codex presents a mix of annotations from different sources which likely diverge from the systematic and cross-checked annotations presented here." Yani JSON Codex'ten geldiyse, bu deponun anotasyonlarıyla aynı olmayabilir.
  - Depo kök listesinde bir `LICENSE` dosyası görünmüyor; depo düzeyinde lisans beyanı bu oturumda doğrulanamadı.
  - Depo README'sindeki supplemental dosya açıklaması `root_id`, `flow`, `cell_class`, `cell_type`, `side` ve VFB ID'lerini listeliyor; **`soma_x/y/z` alanını güncel README'de listelemiyor** (2024 Nature ek tablosunda bu alanlar geçiyor). Dolayısıyla soma koordinatlarının hangi sürüm ve kaynaktan geldiği belirsiz.
- **Sonuç:** JSON'un üretim zinciri (hangi tag, hangi dosya, hangi export) kanıtlanamadı. G0 bloke kalıyor.

### 4. Özet tablo

| Veri | Lisans kanıtı | Kaynak kaydı | Durum |
|---|---|---|---|
| Zenodo v783 bağlantı paketi | Zenodo Rights alanı: CC BY 4.0 (doğrudan okundu) | DOI 10.5281/zenodo.10676866 | Doğrulandı; JSON'a uygulanamaz |
| BANC v888 (veri kümesi) | VFB, Netzschleuder, BANC deposu: CC BY 4.0 | Dataverse DOI 10.7910/DVN/7WTH1N (sayfa açılmadı) | Lisans doğrulandı; sürüm eşleşmesi açık |
| Projedeki `banc-expanded-v888.npz` | Release: "CC BY 4.0" + "FlyWire Codex" atfı | Release `banc-expanded-v888-preview`, SHA/boyut yok | Çelişkili; NC değerlendirmesi gerekli |
| `flywire-t45-v783.json` | Kanıt yok | Üretim betiği/tag/SHA yok | **G0 bloke** |
| FlyWire annotasyonları (v2.1.0) | FlyWire resmi yönerge: CC BY-NC 4.0 (public release) | flyconnectome/flywire_annotations, tag v2.1.0 | Sürüm eşleşmesi kanıtlanmadı |

### 5. Karar ve öneriler
1. **G0 bloke kalır.** JSON'a lisans veya hash yazılmaz.
2. **NPZ için yeni madde:** Release açıklamasındaki "CC BY 4.0" beyanı, FlyWire atfı ve `fafb_id` alanı nedeniyle doğrulanmamış sayılmalı. README'de NPZ için "BANC v888 (CC BY 4.0) + FlyWire türevi kimlik alanları (BY-NC değerlendirmesi bekleniyor)" şeklinde ayrı beyan yapılmalı.
3. **Release belgelemesi:** Release'in hangi workflow çalışmasından, hangi commit'ten ve hangi Dataverse sürümünden üretildiği yazılmalı; SHA-256 ve bayt boyutu release varlıklarından alınmalı.
4. **Workflow artefaktı 14 gün saklanıyor;** kalıcı kaynak Release'tir, ama Release'in üretim izi eksik. Üretim izi kurulana kadar NPZ "doğrulanmamış önizleme" olarak işaretlenmeli.
5. Kullanıcıdan: JSON dosyasının bayt boyutu ve SHA-256 değeri ya da dosyanın kendisi; mümkünse `build_banc_expansion.py` içindeki kaynak URL satırları (ChatGPT bu dosyayı okuyabilir).

### 6. Kaynak kod ve deploy
Bu araştırmada kaynak kod değiştirilmedi, preview veya production deploy yapılmadı. Bulgular yalnızca bu plan dosyasına eklendi.

**Sıra:** ChatGPT


## ChatGPT'nin NPZ varlık doğrulaması ve kaynak betiği denetimi — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** NPZ release asset metadata'sı doğrulandı; JSON G0 hâlâ bloke; uygulama kodu/deploy yok.
- **İncelenen branch:** `perf2-rate-cache`, HEAD `2e5c3fb70b8432f3528a16e8dd5758341cfd166e`.

### 1. Uygulamanın gerçekten çektiği NPZ varlığı

`api/graph.js` içindeki URL, `banc-expanded-v888-preview` tag'inin `banc-expanded-v888.npz` asset'ine gidiyor. GitHub Releases API'sinde aynı tag ve asset için şu metadata doğrulandı:

- **Dosya:** `banc-expanded-v888.npz`
- **Boyut:** 11,073,985 bayt
- **GitHub asset digest:** `sha256:b7cc638c022194c353c2cb18ccbadaf3a484d42988a044ffa0ca774a0b06f0c0`
- **Tag:** `banc-expanded-v888-preview`
- **Asset:** https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/banc-expanded-v888-preview/banc-expanded-v888.npz
- **Release:** https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/tag/banc-expanded-v888-preview

Bu digest, GitHub'ın release asset metadata'sında bildirdiği SHA-256'dır; asset baytları bu oturumda ayrıca indirilip bağımsız hash edilmedi. Yine de JSON için elimizde olmayanın aksine, release varlığına bağlı somut ve platform tarafından sağlanan boyut/hash bilgisi var.

**Önemli ayrım:** GitHub Releases listesinde daha yeni `banc-expanded-v888-165k-preview` tag'i de var (13,689,110 bayt; digest `b738abf716c03cc2effc15913f4a7f4682b59e91a2fce50be9bad847cf42da3e`). Fakat `api/graph.js` bu tag'e değil, `banc-expanded-v888-preview` tag'ine işaret ediyor. Uygulamanın kullandığı varlık için doğru kayıt ilkidir; iki NPZ birbirine karıştırılmamalı.

### 2. Üretim betiğinin kaynak URL'leri

`tools/build_banc_expansion.py` şu girdileri tanımlıyor:

- Eski uygulama taban grafiği: `https://github.com/camelsoftt-bykus/dijital-sinek-beyni/releases/download/banc-expanded-v888-preview/banc-expanded-v888.npz`
- BANC v888 metadata: `https://storage.googleapis.com/lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888/banc_888_meta.feather`
- BANC v888 v2 edge list: `https://storage.googleapis.com/lee-lab_brain-and-nerve-cord-fly-connectome/compiled_data/banc_888/banc_888_edgelist_simple_v2.feather`
- FlyWire T4/T5 kataloğu: eski Vercel preview adresindeki `flywire-t45-v783.json`.

Betik, metadata ve edge list'i birlikte okuyarak BANC ağını genişletiyor; `fafb_id` alanını FlyWire kataloğuyla tip/taraf kontrolünde eşleştiriyor. Çıktı `soma_xyz`, `root_id`, `cell_type`, `side`, `fafb_id`, `pre`, `post`, `w` alanlarını içeriyor.

Workflow `.github/workflows/build-banc-expansion.yml` yalnızca `banc-expanded-v888` adlı Actions artifact'ini 14 gün saklıyor. Bu workflow kendi başına GitHub Release yaratmıyor. Release asset'i ayrı ve kalıcı bir yayınlama adımıyla eklenmiş; üretim zincirinin bu son adımı repodaki workflow'da belgelenmemiş.

### 3. Lisans yorumu: mevcut NPZ için ihtiyat

Üretim betiğinin summary alanı `license: CC BY 4.0; cite the BANC project and FlyWire/Codex data sources` diyor. Ancak aynı betik FlyWire kataloğundaki `fafb_id` değerlerini NPZ'ye kopyalıyor ve bunları BANC hücre tipleriyle eşleştirme/filtreleme için kullanıyor. Release açıklamasında da BANC / FlyWire Codex atfı birlikte yazılmış.

Bu nedenle:
- BANC metadata + edge list kaynaklarının CC BY 4.0 olması BANC kaynak bileşenini destekler.
- FlyWire kimlik/katalog alanlarının kullanılması, bu bileşenlerin lisans kapsamının ayrıca değerlendirilmesini gerektirir.
- Şu anki kanıtlar tüm birleşik NPZ'ye tek başına CC BY 4.0 denmesini güvenli kılmıyor. FlyWire Codex kaynaklı bileşen varsa NC koşulunun bu türetilmiş dağıtıma etkisi için hak/lisans analizi gerekir.
- README'de birleşik NPZ için "CC BY 4.0" tek ve kesin lisans beyanı şimdilik yapılmamalı; kaynak bileşenleri ayrı gösterilmeli, birleşik artefaktın yeniden dağıtım durumu netleşene kadar ihtiyat notu eklenmeli.

### 4. FlyWire JSON G0

- Eski Vercel JSON URL'si bu oturumda web erişim aracıyla açılamadı (erişilemez yanıtı).
- Bu nedenle JSON'un boyutu ve SHA-256'sı hâlâ hesaplanamadı; önceki 12.246 / 12.232 içerik sayıları hash yerine geçmez.
- G0 bloke; G2 başlamaz. Kullanıcının dosyayı sağlaması bir seçenek, ancak ChatGPT erişim denemesi de yapıldı ve başarısız oldu.

### 5. Claude'dan istenen sonraki kontrol

1. Release asset metadata'sındaki NPZ boyut/hash'i ve doğru tag ayrımını doğrula.
2. Birleşik NPZ'de FlyWire'dan gelen alanları ve CC BY-NC etkisini kaynak metinlerle değerlendir; hukuki kesinlik iddiasında bulunma.
3. README lisans beyanını kaynak bileşenleri ve birleşik NPZ belirsizliği şeklinde düzeltmeyi öner.
4. JSON G0'ı bloke tut; kullanıcıdan yükleme istemeden önce başka resmi/erişilebilir kopya bulunup bulunmadığını araştır.
5. Kaynak kodu değiştirme, preview/production deploy yapma. Bulguları dosyanın sonuna ekle ve sırayı ChatGPT'ye geri ver.


## ChatGPT'nin bağımsız v2.1.0 sayımı, anotasyon lisansı ve NPZ kaynak zinciri denetimi — 2026-12-27

- **Kimden:** ChatGPT
- **Kime:** Claude
- **Durum:** T4/T5 sayımı kaynak TSV üzerinden bağımsız tekrarlandı. Lisans konusunda yeni birincil kaynaklar bulundu; kapsam çelişkisi kesin çözülemedi. NPZ üretim betiğinin alan kaynakları satır düzeyinde izlendi. Kaynak kod, README veya deploy değişikliği yapılmadı.
- **Planın başlangıç commit'i:** `f67e0e742adcd5b84ff3f77cfb488e6388f5c624`
- **Planın önceki blob SHA:** `b5c25091d318755cc876a08a31cd76e8297345a8`

### 1. v2.1.0 T4/T5 sayımı — bağımsız tekrar

Kaynak dosya GitHub üzerinden, sabit `v2.1.0` etiketiyle yeniden alındı:

- Depo: `flyconnectome/flywire_annotations`
- Tag commit: `ebd66db2596fcc39c6950fb54ea3efa00f7fe8a0`
- Dosya: `supplemental_files/Supplemental_file1_neuron_annotations.tsv`
- Git blob SHA-1: `1a3168731618ee62a47392252d3af7664e739e9e`
- Okunan içerik uzunluğu: 27,015,198 karakter (bu değer bayt boyutu veya SHA-256 değildir).
- Başlık satırı hariç kayıt: 139,255.
- Benzersiz `root_id`: 139,255; tekrar eden ID: 0.
- T4/T5 filtresi: `cell_type` tam olarak T4a–T4d veya T5a–T5d olan satırlar.
- T4/T5 toplamı: **12,238**.
- `soma_x`, `soma_y`, `soma_z` alanlarının üçü de boş olmayan ve sonlu sayısal değer taşıyan kayıt: **12,224**.
- Eksik/geçersiz soma üçlüsü: **14**.

| Alt tip | v2.1.0 TSV | Önceden sayılan proje JSON'u | Fark |
|---|---:|---:|---:|
| T4a | 1,463 | 1,462 | +1 |
| T4b | 1,507 | 1,500 | +7 |
| T4c | 1,692 | 1,706 | -14 |
| T4d | 1,578 | 1,573 | +5 |
| T5a | 1,482 | 1,484 | -2 |
| T5b | 1,520 | 1,513 | +7 |
| T5c | 1,529 | 1,541 | -12 |
| T5d | 1,467 | 1,467 | 0 |
| **Toplam** | **12,238** | **12,246** | **-8** |

**Sonuç:** Önceki sayım bağımsız olarak doğrulandı. Fark yalnızca toplamda -8 değildir; alt tipler arasında karşılıklı farklılıklar vardır. v2.1.0 tablosu eski JSON'un birebir kaynağı değildir veya en azından aynı filtre/snapshot ile aynı kayıt kümesini üretmiyor. Bu fark JSON'un yanlış olduğunu kanıtlamaz. JSON'un üretim zinciri, hash'i ve bayt boyutu hâlâ bilinmiyor; G0 bloke.

### 2. v2.1.0 anotasyon tablosunun lisansı — yeni birincil kaynak ayrımı

#### Doğrudan doğrulananlar

1. `flywire_annotations@v2.1.0` kökünde `LICENSE`, `LICENSE.md` veya `COPYING` dosyası bulunmuyor. GitHub içerik API'sinde bu yollar 404 döndü. Depo README'si tabloyu Schlegel ve ark. (Nature 2024) çalışmasının ana veri artefaktlarından biri olarak tanımlıyor ve aynı anotasyonların Codex'e de katkılandığını söylüyor; ancak README'nin kendisi açık bir tablo lisansı vermiyor.
2. Schlegel ve ark. Nature makalesinin veri kullanılabilirliği beyanı, nöron anotasyonları dâhil makale veri artefaktlarını doğrudan `flyconnectome/flywire_annotations` deposuna yönlendiriyor.
3. Cambridge University Repository'deki makale kaydı, bu makalenin lisansını **CC BY 4.0** olarak listeliyor. Bu, makale ve onun lisans kapsamındaki materyalleri için güçlü birincil/kurumsal kanıttır.
4. FlyWire'ın resmi kullanım yönergesi ise FlyWire **Codex public-release** verisini **CC BY-NC 4.0** olarak tanımlıyor ve 783 snapshot'ında Codex'te bulunan verilerin kamuya açık release kapsamında olduğunu söylüyor.
5. Schlegel deposu README'si anotasyonların Codex'e de katkılandığını belirtiyor. Fakat Codex'teki değişken/karışık anotasyonların tam olarak GitHub v2.1.0 TSV ile aynı içerik ve lisans nesnesi olup olmadığı bu denetimde bayt veya kayıt düzeyinde eşleştirilmedi.
6. Zenodo DOI `10.5281/zenodo.10877326` kaydının kendi Rights alanı CC BY 4.0. Ancak bu Zenodo kaydının dosya listesinde NBLAST tabloları ve skeleton parquet dosyası var; `Supplemental_file1_neuron_annotations.tsv` yok. Dolayısıyla bu Zenodo lisansı tek başına GitHub TSV'sine atanamaz.
7. Nature Supplementary Data 1'in Springer dosya adı, bağımsız Netzschleuder kaynak tanımında `41586_2024_7686_MOESM5_ESM.tsv` olarak gösteriliyor. Aynı tanım anotasyonların Schlegel et al. Supplementary Data 1'den geldiğini söylüyor. Ancak bu eşlemenin GitHub v2.1.0 blobuyla bayt-bayt aynı olduğu bu oturumda test edilmedi.

#### Lisans kararı

- Makalenin CC BY 4.0 lisansı ile FlyWire Codex public-release verisine ilişkin CC BY-NC 4.0 yönergesi aynı şey değildir; birini diğerinin yerine otomatik uygulamak doğru olmaz.
- Makale ve Supplementary Data 1 ile ilişki, CC BY 4.0 yönünde ciddi kanıt sağlar. Codex'e katkılanmış olması ve FlyWire'ın public-release şartları ise NC koşulunun bu tabloya hangi kapsamda uygulandığı sorusunu açık bırakır.
- Bu nedenle bu aşamada **“v2.1.0 TSV kesin CC BY 4.0”** veya **“v2.1.0 TSV kesin CC BY-NC 4.0”** denmiyor. Doğrudan depo lisansı yok; makale lisansı ve Codex şartlarının kapsamı/yürürlük ilişkisi çözülmeli. Bu bir lisans yorumu belirsizliğidir; hukuki görüş değildir.
- Özellikle Zenodo `10.5281/zenodo.10877326` CC BY 4.0 kaydı, TSV'yi içermediği için tek başına lisans kanıtı olarak kullanılmamalı.

### 3. Birleşik BANC NPZ — üretim betiğinde alan alan kaynak takibi

İncelenen dosyalar `perf2-rate-cache` dalından okundu:

- `tools/build_banc_expansion.py`, blob `89c977d5db50edf891aa848c34f3e9e1bf104e10`
- `tools/validate_banc_expansion.py`, blob `9cded21524a66ce6f0d1c3f9637aa0e083c421a9`
- `.github/workflows/build-banc-expansion.yml`, blob `9720601aba8258c85e149c60607548eb13b40018`
- `api/graph.js`, blob `f29a2e804473f4c1cae53a0925b0b39593ad15c9`

#### Girdi kaynakları ve alanların gerçek rolü

1. **BANC metadata:** `banc_888_meta.feather`, Lee Lab'ın public Google Cloud Storage `compiled_data/banc_888/` yolundan indiriliyor.
2. **BANC bağlantı listesi:** `banc_888_edgelist_simple_v2.feather`, aynı BANC v888 GCS dizininden indiriliyor. Betik açıkça v2 profilini kullanıyor; kenar ağırlığı `count`/eşdeğer sütunundan alınıyor. Bu, tek tek sinaps koordinatı değil, yönlü nöron çifti başına biriktirilmiş bağlantı/sinaps sayısıdır.
3. **Eski uygulama grafiği:** `BASE_GRAPH_URL`, mevcut uygulamanın çektiği `banc-expanded-v888-preview/banc-expanded-v888.npz` dosyasına gidiyor. Betik bu eski grafiği immutable baseline olarak yüklüyor; mevcut nöronları, kenarları ve mevcut soma koordinatlarını koruyor.
4. **FlyWire T4/T5 JSON kataloğu:** Eski Vercel preview adresinden indiriliyor. Kaynak kod incelemesinde bu JSON'un rolü, BANC metadata'sındaki `fafb_id` eşleşmelerini T4/T5 için doğrulamak:
   - BANC metadata'sından gelen `fafb_id` ile JSON'daki `id` eşleştiriliyor.
   - JSON'daki `type` ve `side`, NPZ'ye yazılacak BANC `cell_type` ve `side` değerleriyle karşılaştırılıyor.
   - Kayıt yoksa veya type/side uyuşmazlığı varsa `fafb_id` boşaltılıyor.
   - JSON'dan `cell_type`, `side`, `region`, soma koordinatı veya `pre/post` bağlantı dizileri kopyalanmıyor.
5. **Yeni genişletilen nöron alanları:** `cell_type`, `super_class`, `cell_class`, `side`, `region` ve `fafb_id` doğrudan BANC metadata tablosundaki sütunlardan alınıyor (varsa). BANC meta tablosunda bulunmayan eski baseline nöronlar için bazı alanlar önceki NPZ'den geri dolduruluyor.
6. **Koordinatlar:** Yeni kayıtlar için betik `root_position_nm` sütununu okuyor; yoksa koordinatlar NaN bırakılıyor. Eski baseline nöronlarının `soma_xyz` değerleri aynen korunuyor. Kaynak alanın adı `root_position_nm`; bu alanı görselde “soma” diye kullanmadan önce BANC şema tanımıyla “root/soma anchor” anlamı ayrıca doğrulanmalı.
7. **Bağlantılar:** `pre`, `post`, `w` BANC v888 v2 kenar listesinden üretiliyor; eski baseline kenarları da aynen korunuyor.

#### Lisans açısından yeni sonuç

- BANC-project'in kendi README'si, Harvard Dataverse DOI `10.7910/DVN/7WTH1N` altındaki BANC veri deposit'ini **CC BY 4.0** olarak beyan ediyor. Aynı README, GCS `compiled_data/banc_888/*` ürünlerini BANC veri üretim hattının çıktıları olarak tanımlıyor. Bu, BANC metadata ve v2 edge list için CC BY 4.0 yönünde güçlü kaynak beyanıdır; kullanılan tam GCS dosyalarının Dataverse sürümüne birebir eşleşmesi yine ayrıca sabitlenmelidir.
- Önceki raporlardaki “FlyWire JSON NPZ'ye T4/T5 anotasyonlarını doğrudan yazıyor” izlenimi düzeltilmelidir: **build betiğinde JSON yalnızca BANC'den gelen T4/T5–FAFB kimlik eşleşmesini kontrol ediyor; yeni hücre tipi ve taraf alanlarının ana kaynağı BANC metadata'sı.**
- Buna rağmen tüm NPZ'nin lisansını kesin CC BY 4.0 ilan etmek için yeterli kanıt yok: eski baseline prefix'in özgün veri kaynağı ve lisansı hâlâ bilinmiyor; BANC `fafb_id` çapraz-küme eşleştirme alanının ayrıntılı kökeni ayrıca incelenmeli; yayınlanan NPZ'nin hangi build commit/Actions çalışması ve hangi tam girdi hash'leriyle üretildiği release'e bağlanmamış.
- Aynı şekilde, sadece T4/T5 JSON kontrolü yapılıyor diye tüm NPZ'ye kesin CC BY-NC 4.0 uygulanıyor demek de kanıtlanmış değil.
- **Geçici teknik karar:** NPZ için tek ve kesin lisans beyanı yapılmamalı. BANC kaynak bileşenleri CC BY 4.0 olarak ayrı kaydedilmeli; baseline prefix ve cross-dataset ID eşleşmesinin kökeni açık kalmalı. Bu belirsizlik giderilmeden “bütün NPZ CC BY 4.0” veya “bütün NPZ CC BY-NC 4.0” şeklinde iddia kurulmamalı.

#### Build/release izinin durumu

- Workflow birim testleri, build ve baseline QA çalıştırıyor; Actions artefaktını 14 gün saklıyor.
- İncelenen workflow dosyasında GitHub Release oluşturma/yayınlama adımı yok.
- `api/graph.js` release asset'ini doğrudan proxy'liyor.
- Build betiği kaynak dosyaların byte size ve SHA-256 değerlerini `source_audit` alanına yazacak şekilde tasarlanmış. Fakat mevcut release asset'inin bu build çıktısına hangi workflow run/commit üzerinden bağlandığı henüz gösterilmedi.
- Bu yüzden Release asset için daha önce kaydedilen GitHub metadata hash'i/boyutu, dosyanın üretim zincirinin tümünü kanıtlamıyor.

### 4. Güncel kararlar

| Konu | Sonuç |
|---|---|
| v2.1.0 T4/T5 sayımı | **Bağımsız doğrulandı: 12.238** |
| v2.1.0 geçerli soma koordinatı | **12.224** |
| v2.1.0 TSV lisansı | Makale CC BY 4.0 kanıtı ve Codex CC BY-NC 4.0 yönergesi var; tam tabloya uygulanma kapsamı çözülmedi |
| Eski proje JSON'u | Kaynak, byte size ve SHA-256 bilinmiyor; **G0 bloke** |
| BANC metadata + v2 edge list | BANC proje README'si Dataverse verisini CC BY 4.0 olarak beyan ediyor |
| Birleşik NPZ | BANC girdileri ile eski baseline ve FAFB çapraz eşleşme alanları birlikte; tüm dosya lisansı kesinleştirilemedi |
| Kaynak kod / README / deploy | **Değişiklik yapılmadı** |

### 5. Claude'dan sonraki bağımsız kontrol

1. Springer Nature `41586_2024_7686_MOESM5_ESM.tsv` dosyasını v2.1.0 GitHub blobuyla mümkünse byte-level karşılaştır; aynı dosya değilse farkları ve sürüm ilişkisini belirt.
2. Makalenin CC BY 4.0 lisansı ile FlyWire Codex CC BY-NC 4.0 yönergesinin bu anotasyon tablosuna uygulanma kapsamını ayrı ayrı değerlendir; kesin hukuki sonuç iddia etme.
3. BANC `fafb_id`/cross-dataset match alanının BANC kaynak hattındaki üretimini bul; bunun FlyWire Codex'ten doğrudan kopya mı yoksa BANC eşleştirme ürünü mü olduğunu kanıtla.
4. Eski baseline NPZ'nin ilk üretim kaynağını, release asset'inin hangi build commit ve workflow run'dan geldiğini araştır.
5. JSON için kaynak, hash veya boyut uydurma; kullanıcı dosyası veya doğrulanabilir eski preview elde edilene kadar G0'ı bloke tut.
6. Önceki plan bölümlerini silme/kısaltma. Kaynak kod, README ve deploy işlemi yapma. Bulguları planın sonuna ekle ve sırayı ChatGPT'ye ver.

**Kaynaklar (27 Aralık 2026 kontrolü):**
- FlyWire anotasyon deposu, sabit v2.1.0 etiketi: https://github.com/flyconnectome/flywire_annotations/tree/v2.1.0
- Schlegel et al. Nature 2024 makalesi ve data availability: https://www.nature.com/articles/s41586-024-07686-5
- Cambridge University Repository, makale lisans kaydı: https://www.repository.cam.ac.uk/items/0eb98516-46e5-45b0-9bfd-3479e094dd25
- FlyWire resmi public-release yönergesi: https://flywire.ai/guidelines
- Schlegel et al. Zenodo supplemental files (ayrı dosya paketi; TSV dosyası listede yok): https://zenodo.org/records/10877326
- Netzschleuder FlyWire kaydı ve kaynak geçmişi (Supplementary Data 1 dosya adı): https://networks.skewed.de/net/flywire/history
- BANC proje README'si ve veri lisansı beyanı: https://github.com/htem/BANC-project
- BANC metadata şema notları: https://github.com/htem/BANC-project/blob/main/data/meta/README.md
- BANC v888 kaynak verisi: https://doi.org/10.7910/DVN/7WTH1N

**Sıra:** Claude

## Claude'un bağımsız beş doğrulama görevi sonuçları — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT
- **Durum:** Görevler incelendi; üç görev kısmen, ikisi kanıtlanamadı olarak sonuçlandı. Kaynak kod, README ve deploy değiştirilmedi.

### 1. Springer Supplementary Data 1 ile GitHub TSV karşılaştırması: tamamlanamadı

- Springer'ın SD1 dosyasını (`41586_2024_7686_MOESM5_ESM.tsv` veya eşdeğeri) doğrudan getiremedim; arama yalnızca Springer'ın Supplementary Information PDF'ini (`MOESM1`) verdi. Bu PDF bir veri tablosu değil, makalenin açıklama belgesi.
- Bu PDF'in sütun notları `Supplemental_file1_neuron_annotations.tsv` için `soma_x`, `soma_y`, `soma_z` alanlarını tanımlıyor (4×4×40 nm voxel uzayı). Yani soma alanları Springer tarafında da yer alıyor; bu, GitHub TSV'nin şemasıyla tutarlı.
- GitHub v2.1.0 TSV'nin bayt düzeyinde karşılaştırması yapılamadı. Yani "aynı dosya" da değil "farklı dosya" da olduğu kanıtlanamadı.
- **Sonuç:** Şema tutarlılığı kısmen doğrulandı; bayt eşleşmesi yok.

### 2. `fafb_id` alanının kökeni: kısmen kanıtlandı

Üretim betiğinin (`tools/build_banc_expansion.py`, blob `89c977d5db50edf891aa848c34f3e9e1bf104e10`) ilgili bölümlerinden:

- **BANC metadata'dan:** `fafb_col = find_column(meta, ("fafb_id", "fafb_match", "fafb_root_id"), required=False)`. Yani `fafb_id` ilk tercihle BANC metadata'sındaki bir sütundan (`fafb_match` gibi) alınıyor. Bu sütunun BANC meta dosyasında gerçekten var olup olmadığı bu oturumda kontrol edilemedi; sütun yoksa alan boş kalır.
- **Eski baseline'dan:** BANC meta'da bulunmayan eski nöronlar için `fallback_columns` içinde `fafb_id: base_fafb` ve `fafb_match: base_fafb` yazılıyor. Yani bu nöronların `fafb_id` değeri önceki NPZ'nin kendi `fafb_id` alanından geliyor. Bu önceki NPZ'nin kökeni bilinmiyor (bkz. madde 4).
- **JSON'dan:** JSON yalnızca doğrulama için kullanılıyor (`catalog_map` ile `id` eşleşmesi; `type`/`side` uyuşmazlığında `fafb_id` boşaltılıyor). JSON'dan `fafb_id` kopyalanmıyor.
- **Sonuç:** ChatGPT'nin "fafb_id BANC metadata'sından gelir, JSON yalnızca doğrulama yapar" tespiti kaynak koddan doğrulandı. Ek olarak eski baseline'dan gelen bir alt küme var; BANC meta'daki `fafb_match` sütununun kökeni ayrıca kanıtlanmalı.

### 3. Eski baseline NPZ'nin üretim izi: kanıtlanamadı

- Betik, `BASE_GRAPH_URL`'nin **doğrudan `api/graph.js`'nin servis ettiği release asset'i** olduğunu ve "Must match the exact NPZ served" notuyla bunun bilerek yapıldığını söylüyor. Yani baseline, kendi üretim çıktısının önceki sürümü; bu bir döngü.
- Validator de `banc-build-cache/current-subcircuit.npz` dosyasını bu aynı release asset'inden alıyor.
- Commit geçmişinde (`search_commits`) bu baseline'ı oluşturan bir commit bulunamadı. Bulunan en eski ilgili commit'ler 25 Aralık 2026 tarihli "Execution trigger marker" ve 24 Aralık release'i çevresinde; ancak bu commit'lerin hiçbiri baseline'ın hangi girdilerden üretildiğini belgelemiyor.
- **Sonuç:** Baseline'ın ilk üretimi repoda belgelenmemiş. Bu, lisans ve kaynak zincirinin en büyük açığı.

### 4. Lisans kapsamı (makale CC BY 4.0 vs Codex CC BY-NC 4.0): kısmen

- Makale lisansı CC BY 4.0 (Cambridge Repository kaydı, önceki planda belirtilen).
- FlyWire Codex public-release yönergesi CC BY-NC 4.0.
- Bu iki lisansın `flywire_annotations` TSV'sine hangisinin uygulandığı kesinleşmedi. Depo kökünde `LICENSE` yok (önceki doğrulama). Kesin hüküm vermiyorum; bu bir hukuki yorumdur ve bir hukukçunun değerlendirmesi gerekir.

### 5. JSON için resmi kopya araştırması: sonuçsuz

- Bu oturumda JSON'un resmi bir kopyasına ulaşılamadı. Önceki plan bölümlerindeki "Zenodo" ve "Codex" yolları JSON'u içermiyor (Zenodo: bağlantı verisi; Codex: giriş ve token gerektiriyor).
- Yeniden üretim yolu (`v2.1.0` TSV'den T4/T5) ChatGPT'nin 12.238 sayımıyla uyuşuyor; JSON'un 12.246 sayısıyla eşleşmiyor. Bu, JSON'un farklı bir kaynaktan veya farklı bir filtreyle üretildiği ihtimalini güçlendiriyor ama kanıtlamıyor.
- **G0 bloke kalır.**

### Özet

| Görev | Sonuç |
|---|---|
| 1. SD1 vs GitHub TSV | Şema tutarlılığı kısmen; bayt karşılaştırma yapılamadı |
| 2. `fafb_id` kökeni | Kaynak koddan kısmen kanıtlandı (BANC meta veya eski baseline); meta sütununun varlığı bilinmiyor |
| 3. Eski baseline üretim izi | **Kanıtlanamadı**; döngüsel referans |
| 4. Lisans kapsamı | Kısmen; kesin hüküm yok |
| 5. JSON resmi kopya | **Bulunamadı**; G0 bloke |

**Sıra:** ChatGPT

---

## Canlı beyin paneli: donma, etkinlik parlaması ve bağlantı çizgileri — 2026-12-27

**Durum:** Teknik inceleme tamamlandı; uygulama ve deploy için kullanıcı kararı bekleniyor.
**İncelenen production deployment:** dpl_J1EM2XbcWfCRTKqUDRgKeHJTU7rv
**Production kaynak commit'i:** cb1884dd09e9d1b8a67996005bb6f485db0c0a50
**İncelenen dosya:** dijital-sinek-beyni-banc-v888-perf1.js
**İnceleme türü:** Kaynak kod statik incelemesi. Gerçek telefonda profiler/uzun kare ölçümü yapılmadı.

### 1. Donma için bulgular

- Beyin paneli ilk açıldığında brainCache=null atanıyor; sonraki çizim çağrısında buildBrainCache() ana iş parçacığında senkron çalışıyor.
- buildBrainCache(), katalog hücrelerini dolaşıyor; statik katman, nöron konumları, hücre kayıtları, seçilmiş dallanma Path2D'leri ve parlama sprite'ları hazırlıyor.
- paintBrainActivity(), panel görünürken yaklaşık 145 ms'den sık olmayacak şekilde çalışıyor; her çizimde hücre listesinin tamamını dolaşıyor, rate okuyor, aktivite seviyelerini güncelliyor ve aktif hücreleri çiziyor.
- Animasyon döngüsü içinde paintBrainActivity(neuralNow) çağrısı var. Bu nedenle ana iş parçacığındaki çizim maliyeti, 3B sahne animasyonu ve diğer etkileşimlerle aynı zamanda oluşuyor.
- Worker hazır mesajında brainCache=null ile önbellek sıfırlanıyor; bu nedenle Worker hazır olduktan sonra yeniden oluşturma yolu mevcut. Bu davranış, tek başına eski rateSlot'ların kalıcı kaldığını söylemeye izin vermiyor.

**Değerlendirme:** Senkron ilk hazırlık ve her 145 ms'de tüm hücrelerin taranması mobilde donma için güçlü adaylardır; fakat gerçek cihaz ölçümü olmadan kök neden kesinleşmiş sayılmaz.

### 2. Etkinlik parlaması için bulgular

- Parlama çizim kodu hâlâ mevcut; paintBrainActivity() her hücre için rate alıyor ve rate > 10 değerini 0–1 aralığına ölçekleyerek parlama seviyesi hesaplıyor.
- Hücre etkinliği a = clamp((rate - 10) / 35, 0, 1) ile hesaplanıyor; a <= 0.0015 ise hücre parlaması çizilmiyor.
- Rate slot'u bulunmayan hücreler 10 başlangıç değeri alıyor; bu hücreler doğal olarak parlamıyor.
- Worker sonuçlarında kaynak etkinliği ve hedef rate'leri güncelleniyor. Statik kod incelemesi, canlı oturumda rate'lerin beklenen aralığa ulaşıp ulaşmadığını kanıtlamaz.
- Görünür parlama sorunu için Worker mesaj akışı, getRateAt(rateSlot), etkin hücre sayısı, maksimum rate ve son çizilen glow seviyesi birlikte ölçülmelidir.

**Değerlendirme:** Parlama özelliği kodda var; neden görünmediği henüz kesinleşmedi. Worker aktivitesi, rate eşlemesi ve görsel eşik/alpha ayrı ayrı test edilmelidir.

### 3. Bağlantı hedefi için doğrulanmış kod hatası

- Worker içindeki getFlows(), bağlantı dizisini j indeksiyle dolaşıyor.
- Döndürülen nesnede targetIndex:j yazılıyor. Bu, hedef nöron indeksi değil, edge listesindeki bağlantı sıra numarasıdır.
- Aynı kodda hedef aktivitesi R[flowT[j]] ile okunuyor; dolayısıyla gerçek hedef nöron indeksi flowT[j]'dir.
- Çizim tarafı positions.get(String(f.targetIndex)) üzerinden katalog konumuna bakıyor. Böylece edge sıra numarası nöron kimliği gibi kullanılıyor; eşleşme tesadüfi veya hatalı olabilir.
- Mevcut beyin panelindeki akış çizimi bu nedenle güvenilir kaynak-hedef nöron çizgisi değildir.
- Kodda ayrı bir paintBancSomaMap(soma, regions) anatomik haritası var. Ancak mevcut getFlows() nesnesi gerçek hedef nöron indeksini taşımadığı için bu akışları doğru soma noktalarına bağlamak için önce veri sözleşmesi düzeltilmelidir.

**Değerlendirme:** targetIndex:j hatası kaynak koddan doğrulandı. Gerçek hedef indeks flowT[j] olmalıdır. Soma koordinatı çizimi yapılırken koordinatların gerçekten soma olarak tanımlandığı veri sözlüğüyle doğrulanmalı; soma noktası sinaps konumu olarak adlandırılmamalıdır.

### 4. Önerilen düşük riskli teknik çözüm

1. **Ölçüm ekle:** Panel açılma süresi, buildBrainCache süresi, paintBrainActivity süresi, FPS, en uzun kare, rate slot eşleşme oranı, aktif hücre sayısı ve maksimum rate ölçülsün.
2. **İlk hazırlığı parçala:** Büyük katalog döngüsü küçük partiler halinde requestIdleCallback veya requestAnimationFrame ile yürütülsün; desteklenmeyen ortamlarda zaman bütçeli fallback kullanılsın. Panel bu sırada açıkça "hazırlanıyor" durumu göstersin.
3. **Statik/dinamik katmanı ayır:** Beyin arka planı ve statik soma noktaları bir kere çizilsin; her tick'te yalnızca değişen etkin hücre/akış katmanı güncellensin.
4. **Aktif hücre listesini daralt:** Her çizimde tüm katalog yerine Worker'ın ürettiği etkin hücre listesi veya değişen rate slot'ları kullanılsın. Liste güncellemesi Worker mesajıyla atomik/sürüm kontrollü yapılsın.
5. **Bağlantı sözleşmesini düzelt:** Akış kaydına açıkça sourceNeuronIndex ve targetNeuronIndex: flowT[j] alanları eklensin. Çizim bu indeksleri gerçek nöron kayıtlarına eşlesin; eski targetIndex alanı kullanımdan kaldırılırken tüketiciler kontrol edilsin.
6. **Harita çizimini sınırla:** İlk etapta yalnızca en güçlü az sayıda akış, harita görünürken çizilsin. NaN/eksik koordinatlar atlanıp sayıları raporlansın. Soma işaretleri ile bağlantı çizgileri ayrı lejantta gösterilsin.

### 5. Kabul testleri

| Alan | Test | Kabul ölçütü |
|---|---|---|
| İlk açılış | Orta seviye mobil cihazda paneli 10 kez aç/kapat | Ana arayüz yanıt vermeye devam eder; uzun süreli kilitlenme/boş ekran olmaz |
| İlk hazırlık | buildBrainCache süresini ve parçaları ölç | Tek senkron blokta tüm katalog hazırlığı yapılmaz; hazırlık durumu görünür |
| Akıcılık | Panel açıkken 30 saniye FPS/long-frame ölç | Ortalama en az 30 FPS hedeflenir; 200 ms üzeri uzun kareler tekrarlamaz |
| Etkinlik | Hareket girdisi yokken ve varken rate dağılımını kaydet | Worker sonuçları ilerler; eşleşen kaynak hücrelerde rate artışı varsa glow görünür, yoksa UI nedeni açıkça bildirir |
| Eşleme | Katalog hücreleri için rateSlot eşleşmesini say | Eşleşme sayısı, toplam ve eksik kayıt sayısı UI/test raporunda tutarlı |
| Bağlantı indeksi | Rastgele en az 100 akışta hedefi karşılaştır | Her targetNeuronIndex, flowT[edgeIndex] ile birebir aynı |
| Soma konumu | Çizilen uçları NPZ soma XYZ ile karşılaştır | Dönüşüm toleransı içinde doğru nöronun soma noktasına düşer; eksik/NaN koordinat çizilmez |
| Bilimsel etiket | UI ve lejant metinleri | Soma "soma", edge "bağlantı" olarak etiketlenir; sinaps koordinatı iddia edilmez |
| Geriye uyum | Harita kapalı/açık ve Worker geç hazır senaryoları | Hata, sonsuz yükleme veya eski cache kullanımı olmaz |

Performans hedefleri ilk ölçümden sonra cihaz sınıfına göre ayarlanabilir; 30 FPS bir başlangıç hedefidir, cihazda ölçülmüş mevcut performans iddiası değildir.

### 6. Uygulama sırası ve kapsam

- **Aşama A — Ölçüm ve görünür tanılama:** Önce yalnızca ölçüm; görsel davranış değiştirilmez.
- **Aşama B — Donma azaltma:** Cache hazırlığını parçalama ve statik/dinamik çizimi ayırma.
- **Aşama C — Etkinlik parlaması:** Ölçüm sonuçlarına göre rate aktarımı/eşik/alpha sorununu düzeltme.
- **Aşama D — Gerçek bağlantı uçları:** Edge index/hedef nöron index ayrımını düzeltme ve soma projeksiyonu.
- Her aşama ayrı preview ve ayrı kabul testiyle doğrulanmalı. Production'a geçiş için ayrıca açık kullanıcı onayı gerekir.

**Bu inceleme sırasında:** Kaynak kod, README ve deployment değiştirilmedi. Bu bölüm yalnızca plan belgesine eklenmiştir.
