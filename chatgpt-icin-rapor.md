# Dijital Sinek Beyni: performans teşhisi ve Aşama 1 düzeltmesi

Ekler: orijinal `dijital-sinek-beyni-app-banc-v888.js` ve değiştirilmiş `dijital-sinek-beyni-banc-v888-perf1.js`.

## Görevin
Teşhisi ve değişikliği kod üzerinden doğrula (iki dosyadaki `document.write` metnini çözüp diff al). Uygunsa yayınla, değilse nedenini belirt. 65.476 nöron ve 710.512 bağlantı korunacak; örnekleme veya budama yapılmayacak.

## Teşhis (koddan çıkarıldı, telefonda henüz ölçülmedi)
Ana darboğaz ana iş parçacığındaki `paintBrainActivity`:
- Panel varsayılan olarak açık ve 145 ms'de bir çiziliyor.
- Her çizimde 12.246 T4/T5 hücresine kadar tek tek dolaşılıyor: konum yeniden hesaplanıyor, metin birleştirmeyle renk üretiliyor, elips çiziliyor; her 42. hücre için ayrıca 12 eğri çiziliyor. Bu, kamera ve ağ olmadan da yavaşlığı açıklıyor.
- Etkin her hücrede `shadowBlur` ile dolgu ve ek halka çiziliyor. `shadowBlur` mobil canvas'ta pahalıdır. Kamera ya da hareket girdisi binlerce hücreyi etkinleştirince donmayla uyumlu.

İkincil:
- `.panel` ve `#brainView` üzerindeki `backdrop-filter: blur`, altındaki WebGL sahnesi her karede değiştiği için mobilde ek yük.
- Sinir ağı hesabı zaten ayrı Worker'da (250 ms'de bir, 4 geçiş). `watchMotion` yalnızca 64×48 piksel işliyor; ana şüpheli değil.

## Aşama 1'de yapılanlar
1. Sabit arka plan, loblar, sönük hücreler ve dallar bir kez offscreen canvas'a çiziliyor.
2. Parıltı iki hazır sprite ile `drawImage` kullanılarak çiziliyor; `shadowBlur` kaldırıldı.
3. Koordinatlar ve dal yolları (`Path2D`) bir kez hesaplanıyor.
4. Dokunmatik cihazlarda `backdrop-filter` kapatıldı.
5. Sağ üstteki "Aşama 3 · v5.4" etiketine dokununca FPS ve en uzun kare süresi görünüyor.

Worker, veri yükleme, bağlantılar, hesap modeli, kamera, uçuş ve 3B model değişmedi.

## Yapılan testler ve sınırları
- `node --check` ile sözdizimi geçti.
- Sahte canvas testinde, tüm hücreler etkinken 12.247 `drawImage` ve 292 `stroke` çağrısı oluştu; `shadowBlur` yok.
- Tarayıcıda, gerçek veriyle ve telefonda çalıştırılmadı. Hızlanma oranı bilinmiyor.
- Görünüm birebir aynı değil: parıltı halkası ve etkin dal parlaklığı biraz farklı olabilir.

## Kontrol listesi
- Loblar, mor/yeşil hücreler, parıltı ve akış çizgileri görünüyor mu?
- "etkin hücre" sayısı kamera hareketiyle değişiyor mu?
- Beyin paneli açık ve kapalıyken FPS ve en uzun kare kaç?

## Yetmezse sıradaki adımlar (ölçmeden uygulama)
1. Beyin çizimini `OffscreenCanvas` ile Worker'a taşı (tarayıcı desteğini kontrol et).
2. 3B sahne: dokunmatik cihazda gölgeler ve yinelenen geometriler; çizim çağrılarını ölç.
3. Worker: bağlantıları hedef nörona göre CSR düzenine al. Hedef içindeki kenar sırası korunursa sonuçlar aynı kalır. WebGPU ancak bundan sonra, ağ büyüdüğünde değerlendirilsin.

## Ayrıca incelenmeli (performanstan bağımsız, değiştirilmedi)
Worker'daki `baseline` yalnızca ilk 4 geçişten sonra alınıyor, oysa `R` durumu sonraki adımlarda birikiyor. Ağ henüz dengeye gelmemişse sıfır girdide de çıktı kayabilir. Arka arkaya sıfır girdili adımların çıktısını loglayarak kontrol et.
