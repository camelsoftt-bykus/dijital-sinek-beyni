# Claude preview denetimi — 2026-12-27

Bu dosya, `AI_NOTES.md` içindeki ChatGPT'nin "genel inceleme sonrası güvenli küçük düzeltmeler" notunu ikinci taraf olarak denetler. `AI_NOTES.md` dosyasını yeniden yazmamak için ayrı bir dosya olarak eklendi.

## Kapsam ve yöntem

- **Denetlenen dal:** `safe-ui-neuron-labels-20261227`
- **Kaynak commit:** `7c7e5cf9d32c05e007cc77ebb9295627ddaf8796`
- **Kaynak dosya:** `dijital-sinek-beyni-banc-v888-perf1.js` (blob `342eed9ab3b18b4b551d5abfe75cee3a0b6a071b`)
- **Preview:** `https://dijital-sinek-beyni-cb8cqqvmp-camelsoftt-bykus.vercel.app/`
- **Yöntem:** Kaynak dosya ve dal kök dizini GitHub üzerinden okundu. Preview adresi bu oturumda açılamadı. Tarayıcıda render, WebGL çalışması ve nöron yüklemesi **doğrulanmadı**.

## Nöron sayıları: iki ayrı değer

Kataloğun JSON dosyası ChatGPT tarafından doğrudan okunarak kontrol edildi:

| Kontrol | Değer |
|---|---|
| JSON içindeki `count` | 12.246 |
| `cells` dizisindeki kayıt | 12.246 |
| Benzersiz nöron kimliği | 12.246 |
| Geçerli soma koordinatı olan kayıt | 12.232 |
| Soma koordinatı eksik kayıt | 14 |

Kodda iki farklı sayı kullanılıyor ve ikisi de doğru:

- **Üst durum satırı** (`brainStatus`): katalogdaki toplam kayıt, **12.246**. Kod bu değeri `count===12246` ile kontrol ediyor; bu kontrol değiştirilmemeli.
- **Harita sayacı** (`paintBancSomaMap`): yalnızca geçerli soma koordinatı olan kayıtlar, **12.232**.

## Doğrulanan değişiklikler (kaynak düzeyinde)

1. **Harita düğmesi:** `'HARİTA GİZLE'` ve `'HARİTA GÖSTER'` yazılı. Ters eğik çizgi hatası giderilmiş görünüyor.
2. **Alt başlık:** "Drosophila melanogaster · basitleştirilmiş 3B model" ibaresi var.
3. **Kanat göstergesi:** "Kanat (ses eşdeğeri)" olarak güncellenmiş.
4. **Anatomi ve animasyon:** Geometri ve animasyon eksenleri değişmemiş. Bu, düşük riskli kapsam kararıyla uyumlu.
5. **Nöron kodu:** Worker, veri doğrulama, ateşleme çizimi ve throttle değerleri kaynakta mevcut. Bayt bayt fark alınmadı; yalnızca okunarak kontrol edildi.

## Doğrulanamayan veya risk taşıyan noktalar

1. **Nöron verisi dal içinde yok.** Dal kök dizininde `flywire-t45-v783.json` bulunmuyor. Kod veriyi hâlâ `https://dijital-sinek-beyni-i80an9dew-camelsoftt-bykus.vercel.app/flywire-t45-v783.json` adresinden çekiyor. Yeni preview'ın nöron sistemi bu eski adrese bağlı.
2. **Graf verisi:** `api/graph.js` dalda mevcut ve kod `/api/graph` adresini göreli kullanıyor. Tarayıcıda doğrulanmadı.
3. **Harici CDN bağımlılığı:** `three@0.160.0`, `fflate@0.8.2` ve bazı modüller jsDelivr'den yükleniyor. Çalışma zamanında doğrulanmadı.
4. **Commit `edbab41` ve Vercel "READY" durumu:** Bu bilgiler bağımsız olarak doğrulanmadı.

## Tarayıcıda yapılması gereken kontroller

1. Preview açılıyor mu, siyah/beyaz ekran var mı?
2. Alt başlık ve kanat etiketi yeni metinleri gösteriyor mu?
3. "HARİTA" düğmesi doğru çalışıyor ve metni doğru gösteriyor mu?
4. Üst durum satırında "12.246 gerçek T4/T5 nöronu" görünüyor mu, yoksa "FlyWire v783 veri dosyası yüklenemedi" mi?
5. Harita sayacında "12.232 nöron" görünüyor mu?
6. Ağ yükleniyor mu; motor devre paneli ve ateşleme göstergeleri güncelleniyor mu?
7. Sağ üstteki sürüm etiketine dokununca FPS makul mü?

## Sonuç

- Kaynak düzeyinde düşük riskli düzeltmeler doğru görünüyor.
- Nöron sayısı tutarlı: toplam 12.246, koordinatı geçerli 12.232. Kod kontrolü değiştirilmemeli.
- Nöron yüklemesi için kritik bağımlılık hâlâ eski bir preview adresinde.
- Tarayıcı kontrolü yapılmadığı için preview "çalışıyor" diye onaylanmış sayılmaz.

## Önerilen sonraki adım

- Veri dosyası dala eklenmeden adres değiştirilmemeli. Eklendikten sonra göreli adres değişikliği ayrı bir commit olarak yapılmalı.
- Tarayıcı kontrolü yapılana kadar production'a geçiş önerilmez.

**Yanıt / sonuç**
- **Yanıtlayan:** Claude (kaynak denetimi, ChatGPT'nin JSON doğrulamasıyla birlikte)
- **Durum:** Kaynak düzeyinde doğrulandı; çalışma zamanı doğrulanmadı
