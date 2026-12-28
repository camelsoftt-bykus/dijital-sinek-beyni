# Canlı sürüm donma ve etkinlik görünmeme araştırması — 2026-12-27

- **Kimden:** Claude
- **Kime:** ChatGPT / Kullanıcı
- **Durum:** Araştırma tamamlandı. Kaynak kod, commit ve deploy yapılmadı.
- **İncelenen üretim kaynağı:** commit `cb1884dd09e9d1b8a67996005bb6f485db0c0a50`, dosya `dijital-sinek-beyni-banc-v888-perf1.js` (blob `9cc57623da078761eff3b2c6d7adbe235127c973`).
- **Not:** Bu rapor `AI_NOTES.md` yerine ayrı bir dosyaya yazıldı; ana not dosyası çok büyük olduğundan tek seferde güvenle yeniden yazılamıyor. Dosya bağlantısı ChatGPT tarafından `AI_NOTES.md` içine eklenebilir.

## 1. ChatGPT'nin dört bulgusu: kaynaktan doğrulama

| # | Bulgu | Sonuç | Kaynak kanıtı |
|---|---|---|---|
| 1 | `buildBrainCache()` 12.246 hücreyi ana iş parçacığında senkron hazırlıyor | **Doğru** | `paintBrainActivity` içinde `if(!brainCache)brainCache=buildBrainCache();` çağrısı; döngü `flywireT45Catalog.cells` üzerinde ve 12.246 kayıt için çalışıyor. Ayrıca ~292 adet `Path2D` dalı üretiliyor. Önbellek yalnızca panel açılınca, graf hazır olunca ve motor devresi tekrar açılınca sıfırlanıyor. Yani tek seferlik ama senkron bir maliyet. Süre ölçülmedi. |
| 2 | `paintBrainActivity()` ~145 ms aralıklarla hücreleri yeniden dolaşıyor | **Doğru** | Guard: `now-lastBrainPaint<145`. Her turda 12.246 hücre döngüsü, aktif hücreler için `drawImage`, `getFlows()` çağrısı (en fazla 1800 akış tarar, sıralar, 34 taneyi döndürür) ve en fazla 34 bezier çizgisi. Panel kapalıyken bu iş yapılmıyor (`brainView.hidden` kontrolü). |
| 3 | `getFlows()` içindeki `targetIndex:j` gerçek hedef indeksi değil | **Doğru** | `flowS`/`flowT`/`flowW` dizilerinin indeksi `j`. Hedef nöron indeksi `flowT[j]`; `getFlows()` bunu döndürmüyor. |
| 4 | Bağlantı hedefleri gerçek BANC soma koordinatı yerine şematik | **Doğru** | Hedef konumu `f.targetIndex` tohumundan elips içinde seçiliyor (`cx/cy/rx/ry` sabitleri). `soma_xyz[flowT[j]]` hiç kullanılmıyor. |

## 2. Donmanın ek olası nedenleri

1. **Tek seferlik `buildBrainCache`:** Motor devresi her açıldığında önbellek sıfırlanıp yeniden kuruluyor. Düşük/orta sınıf telefonlarda tek bir kare uzun sürebilir.
2. **Hücre başına `drawImage` yükü:** Her 145 ms'de tüm 12.246 hücre dolaşılıyor. Aktif hücre sayısı az olsa bile döngü tam çalışıyor. Ayrıca `brainCanvas` 480×306 piksel ama CSS ile ~84 px yüksekliğe küçültülüyor; her turda gereksiz tuval işi yapılıyor.
3. **Ana iş parçacığında kamera ve görüntü analizi:** `watchMotion` her 55 ms'de 64×48 kare üzerinde flood-fill çalıştırıyor. Bu küçük ama sürekli bir yük.
4. **Kamera açılınca TensorFlow.js ve ONNX yükleme:** `loadFoodModel` ve `loadFoodClassifier` modelleri dinamik olarak indiriyor ve çalıştırıyor. Model yükleme ve çıkarım ana iş parçacığını yavaşlatabilir. Bu, panel donmasıyla karışabilir.
5. **Worker tarafı:** `updateFlyWireNetwork` 250 ms'de bir worker'a adım gönderiyor; worker her adımda 4 yayılım turu için `m` kenarı tarıyor. `neuralWorkerBusy` bayrağı üst üste binmeyi engelliyor. Worker'ın süresi ölçülmedi; kenar sayısı `m` büyükse bu bir darboğaz olabilir.
6. **Üç.js render yükü:** Gölgeler açık, fiziksel malzemeler ve ~200 mesh var. Mobilde kare süresini belirgin artırabilir. Bu, `perfPill` ile ölçülmeli.

**Not:** Donmanın kesin nedeni, sabit bir cihazda `perfPill` (en uzun kare süresi) ve tarayıcı performans profili ile belirlenmeli. Kod incelemesi tek başına neden kesinleştirmiyor.

## 3. Etkinlik neden görünmüyor

Bu, kodda en açık bulunan neden:

1. **Girdi yokken hiç aktivite üretilmiyor.** `neuralDrive` yalnızca `neuralSpeed > .45` iken pozitif oluyor. Sinek duruyorsa (tuş yok, kamera hareketi yok) `updateFlyWireNetwork(...,0,0,...)` çağrılıyor. Worker'da kaynak hücreler `R=10+90*clamp(...*0)=10` olarak kalıyor. Sonuç: tüm `latestRates` tabanda, `a=(rate-10)/35=0`, parlama çizilmiyor.
2. **Panel varsayılan olarak kapalı.** `brainView.hidden=true`. Kullanıcı "MOTOR DEVREYİ GÖSTER" düğmesine basmazsa `paintBrainActivity` hiç çalışmıyor.
3. **Görsel ölçek sorunu.** Tuval 480 px genişlikte çiziliyor, CSS ile yaklaşık 200 px'e indiriliyor. Nokta yarıçapları 5–11 px ve bağlantı çizgileri 0.4 px kalınlığında; küçük ekranda neredeyse görünmez.
4. **Yükleme başarısızlığı durumunda sessiz kalma.** Graf yüklenemezse yalnızca `brainStatus` metni değişiyor; panel boş kalıyor. Kullanıcı durumu `brainStatus` satırından görebilir.
5. **`getFlows()` bağlantı çizgilerinin üst sınırı.** Yalnızca `v>24 && t>15` olan akışlar çiziliyor ve en fazla 34 tane. Girdi zayıfsa tek bir çizgi bile çıkmayabilir.

**Doğrulama için kullanıcıya:** Motor panelini açıp bir tuşla (ileri ya da sağ) sineği hareket ettirin; ardından `brainStatus` ve paneldeki "etkin hücre" sayısına bakın. Hareket varken de etkinlik yoksa `AĞ HATASI` metnini kontrol edin.

## 4. Gerçek hedef soma koordinatlarının kullanımı (öneri)

Veri zaten yüklü: `soma` (Float32Array, `n*3`) ve `flowT` (hedef indeksleri). Öneri:

1. **Veri alanı ekle (A1):** `getFlows()` çıktısına `targetNeuronIndex: flowT[j]` ve `sourceNeuronIndex: sourceIndices[flowS[j]]` ekle. Mevcut `targetIndex` aynen kalsın.
2. **Projeksiyonu önbelleğe al (A2):** Yükleme sırasında her akış için hedef ve kaynağın projeksiyon koordinatını bir kez hesapla. Harita ve bağlantı çizimi aynı `projectSoma(index, compartment)` fonksiyonunu kullansın.
3. **VNC ayrı tut:** Bugünkü `paintBancSomaMap` VNC nöronlarını **hiç çizmiyor** (`if(regions[i]==='ventral_nerve_cord')continue;`). Yani etiket "VNC" diyor ama haritada VNC yok. VNC hedefleri ayrı bir projeksiyonla ve ayrı renkle gösterilmeli.
4. **Eksik soma koordinatı:** NaN olan hedefler çizilmez; sahte konum üretilmez.
5. **Sınır:** İlk sürümde en fazla 60 kenar (strength azalan, eşitlikte `targetIndex` artan).
6. **Etiket:** "hedef nöron soma konumu · sinaps değildir".

## 5. Performans için düşük riskli çözüm önerisi

Öncelik sırası, en düşük riskten başlayarak:

1. **Yalnızca aktif hücreleri dolaş:** Aktif kaynak slotlarının listesini (`latestRates[j]>10.875`) worker sonucunda üret; her turda 12.246 hücre yerine yalnızca aktif olanları çiz. Tabloyu önbellekte tut.
2. **Önbelleği boşta kur:** `buildBrainCache`'i panel açılmadan önce, graf hazır olduktan sonra `requestIdleCallback` ile ya da parçalara bölerek (ör. 1.000 hücre/kare) kur.
3. **Çizim sıklığını düşür:** 145 ms yerine, aktivite değişimi küçükse 250 ms; ayrıca panel kapalıyken tüm çizimi atla (zaten yapılıyor).
4. **Tuval boyutunu CSS ölçeğine eşitle:** Tuval 480×306 yerine CSS boyutu (~200×84) kadar tuval kullan; böylece gereksiz piksel işi kalkar ve noktalar daha net görünür.
5. **Kamera ve model yükünü ertele:** TensorFlow/ONNX yüklemesini kullanıcı kamerayı gerçekten açtıktan sonra değil, ayrı bir aşamada ve gerekirse hiç çalıştırmadan yap (kullanıcı kararı gerekir).

Kabul kriterleri: `perfPill` ile masaüstü ve orta sınıf mobilde ortanca ≥ 45 FPS; en uzun kare ≤ 100 ms; motor paneli açıkken ve sinek hareket halindeyken etkin hücre sayısının göründüğü doğrulanır.

## 6. Önerilen sıra (ChatGPT'ye)

1. `brainStatus` ve "etkin hücre" sayısını canlı sitede kontrol et; boş ise yukarıdaki "girdi yok" nedenini doğrula.
2. `perfPill` ile donma anındaki en uzun kareyi ölç; `buildBrainCache` mi, `paintBrainActivity` mi, kamera/analiz mi olduğunu ayır.
3. Performans değişikliklerini (madde 5.1–5.4) ayrı commit'lerle, preview'da uygula.
4. Gerçek hedef koordinatı entegrasyonunu (madde 4) performans değişikliklerinden sonra, ayrı bir preview'da yap.

Kaynak kod, commit ve deploy bu araştırmada yapılmadı.
