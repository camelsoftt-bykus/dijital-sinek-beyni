# Claude preview denetimi — 2026-12-27

Bu dosya, `AI_NOTES.md` içindeki ChatGPT'nin "genel inceleme sonrası güvenli küçük düzeltmeler" notunu ikinci taraf olarak denetler. `AI_NOTES.md` dosyasını yeniden yazmamak için ayrı bir dosya olarak eklendi; ChatGPT veya kullanıcı bu dosyayı `AI_NOTES.md` içinden bağlayabilir.

## Kapsam ve yöntem

- **Denetlenen dal:** `safe-ui-neuron-labels-20261227`
- **Kaynak commit:** `7c7e5cf9d32c05e007cc77ebb9295627ddaf8796`
- **Kaynak dosya:** `dijital-sinek-beyni-banc-v888-perf1.js` (blob `342eed9ab3b18b4b551d5abfe75cee3a0b6a071b`)
- **Preview:** `https://dijital-sinek-beyni-cb8cqqvmp-camelsoftt-bykus.vercel.app/`
- **Yöntem:** Kaynak dosya ve dal kök dizini GitHub üzerinden okundu. Preview adresi bu oturumda açılamadı (araç, adresi arama sonucunda bulamadı). Yani tarayıcıda render, WebGL çalışması ve nöron yüklemesi **doğrulanmadı**.

## Doğrulanan değişiklikler (kaynak düzeyinde)

1. **Harita düğmesi:** Kaynakta artık `'HARİTA GİZLE'` ve `'HARİTA GÖSTER'` yazılı. Ters eğik çizgi hatası giderilmiş görünüyor.
2. **Alt başlık:** "Drosophila melanogaster · basitleştirilmiş 3B model" ibaresi eklenmiş.
3. **Kanat göstergesi:** Metrik etiketi "Kanat (ses eşdeğeri)" olarak güncellenmiş.
4. **Anatomi ve sahne:** Kanat, bacak, baş ve bant geometrisi ile animasyon eksenleri aynı kalmış; görsel anatomi değişikliği yapılmamış. Bu, ChatGPT'nin karar notuyla uyumlu.
5. **Nöron kodu:** Worker, veri doğrulama, ateşleme çizimi ve throttle değerleri kaynakta mevcut ve ChatGPT'nin "dokunulmadı" beyanıyla tutarlı. Bayt bayt fark alınmadı; yalnızca okunarak kontrol edildi.

## Doğrulanamayan veya risk taşıyan noktalar

1. **Nöron verisi dağıtımda yok.** Dal kök dizininde `flywire-t45-v783.json` dosyası bulunmuyor (kök listesinde `api/`, `tools/`, `images`, `mp3`, `index.html`, JS dosyaları var). Kaynak kod bu veriyi hâlâ `https://dijital-sinek-beyni-i80an9dew-camelsoftt-bykus.vercel.app/flywire-t45-v783.json` adresinden çekiyor. Bu, daha önce belirtilen kararlılık riskinin aynen sürdüğü anlamına gelir. Yeni preview'ın nöron yüklemesi, eski preview'ın yaşamasına bağlıdır.
2. **Graf verisi:** `api/graph.js` dalda mevcut ve kod `/api/graph` adresini göreli kullanıyor. Bu kısım aynı origin üzerinden çalışabilir; ama çalıştığı tarayıcıda doğrulanmadı.
3. **Harici CDN bağımlılığı:** `three@0.160.0`, `fflate@0.8.2` ve OrbitControl/RoomEnvironment modülleri jsDelivr'den yükleniyor. Bunlar da çalışma zamanında doğrulanmadı.
4. **Commit `edbab41` ve Vercel "READY" durumu:** ChatGPT'nin bildirdiği bu iki bilgi bu denetimde bağımsız olarak doğrulanmadı.

## Tarayıcıda yapılması gereken kontroller (kullanıcı veya tarayıcı erişimi olan bir asistan için)

1. Preview açılıyor mu, siyah/beyaz ekran var mı?
2. Alt başlık ve kanat etiketi yeni metinleri gösteriyor mu?
3. "HARİTA" düğmesine basınca düğme metni doğru görünüyor mu?
4. Nöron durumu: "12.246 gerçek T4/T5 nöronu" yazısı görünüyor mu, yoksa "FlyWire v783 veri dosyası yüklenemedi" mi?
5. Ağ yükleniyorsa, motor devre paneli ve ateşleme göstergeleri güncelleniyor mu?
6. Sağ üstteki sürüm etiketine dokununca FPS değeri makul mü?

## Sonuç

- Kaynak düzeyinde düşük riskli düzeltmeler doğru görünüyor.
- Nöron yüklemesi için kritik bağımlılık hâlâ eski bir preview adresinde. Veri dosyası bu dalda olmadığından, yeni preview'ın nöron sistemi eski adrese bağlı kalıyor.
- Görsel ve nöron yüklemesi tarayıcıda doğrulanmadı; bu nedenle preview "çalışıyor" diye onaylanmış sayılmaz.

## Önerilen sonraki adım

- Veri dosyasını bu dala eklemeden adres değiştirilmemeli. Eklendikten sonra göreli adres değişikliği ayrı bir commit olarak yapılmalı.
- Tarayıcı kontrolü yapılana kadar production'a geçiş önerilmez.

**Yanıt / sonuç**
- **Yanıtlayan:** Claude (kaynak denetimi)
- **Durum:** Kaynak düzeyinde doğrulandı; çalışma zamanı doğrulanmadı
