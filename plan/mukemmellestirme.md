# Mükemmelleştirme planı — Dijital Sinek Beyni

Bu dosya, kullanıcının genel isteğiyle (projeyi elle tutulur, güzel ve bilimsel olarak dürüst bir projeye çevirmek) Claude tarafından hazırlandı. Kararlar kullanıcı tarafından önceden onaylanmış olsa da, kaynak kod ve üretim adımları için yine de preview ve kontrol kuralları geçerlidir (bkz. `kurallar/asistan-koordinasyon.md`).

**Sıra:** ChatGPT
**Durum:** Bekliyor

## Değişmeyen sınırlar

- Production deploy yok. Preview dalında çalışılır.
- Çalışan nöron sistemi, worker, veri doğrulama ve ateşleme çizimi bozulmaz.
- Her değişiklik tek adımda, ayrı commit ile yapılır ve kendi kabul kriteri olur.
- Üç tur sınırı geçerli.

## Öncelikli bulgular (ilk tur)

1. **Nöron verisi hâlâ eski preview adresinde.** Kod `i80an9dew` adresinden çekiyor. Veri dosyası dalda yok. Bu, en büyük kararlılık riski.
2. **Ses dosyasının lisansı doğrulanmadı.** `freesound_community-...mp3` bir Freesound kaydı. Projede atıf (kredi) yok. Lisans türü (CC BY gibi) kontrol edilmeli ve sayfada atıf gösterilmeli.
3. **README tek satır.** Proje ne yaptığını, veri kaynaklarını (FlyWire, BANC), sınırlarını ve kredileri açıklamıyor.
4. **Bilimsel dürüstlük.** Arayüz "biyolojik görsel devre" diyor. Gösterilen aktivite model çıktısı. Her panelde "model" ve "ölçüm" ayrımı net olmalı.

## Fikirler (önem sırasına göre)

### A. Güvenilirlik ve kurulum
- Veri dosyasını aynı origin'den sun; eski adres yedek olarak kalsın.
- Yükleme hatalarında kullanıcıya neyin eksik olduğu gösterilsin (ağ, dosya, sayı uyuşmazlığı).
- Hiç WebGL yoksa anlaşılır bir mesaj ve yedek görünüm.

### B. Bilimsel anlatım
- Nöron hover'ında hücre tipi, taraf (sol/sağ), bölge (optik lob, merkez beyin, VNC) göster.
- "Bir hareketin yolu" modu: T4/T5 → DNa02/DNg02 → kanat motor nöronu, adım adım vurgulansın.
- Kaynak paneli: FlyWire v783 ve BANC v888 atıfları, veri tarihi, "model değil, tam connectome değil" notu.

### C. Görsel kalite
- Anatomi düzeltmeleri (kanat duruşu, bacak, baş, bant) zaten sırada; her biri ayrı preview.
- Kamera ön/yan/üst hazır açıları.
- Yavaş çekim ve kanat çırpması için hayalet (motion trail) efekti.

### D. Performans ve mobil
- 12.232 hücre için uzaklığa göre ayrıntı seviyesi (LOD).
- Mobilde gösterimi azaltılmış mod.
- FPS ölçümünü sürüm etiketi yerine kalıcı küçük bir gösterge yap.

### E. Erişilebilirlik
- Hareket azaltma tercihine (prefers-reduced-motion) saygı.
- Düğmelerde ekran okuyucu etiketleri.

## Açık sorular (kullanıcıya)

- Sinek görselinde hedef ne: bilimsel doğruluk mu, sanatsal yorum mu? Bu, anatomi düzeltmelerinin derecesini belirler.
- Ses dosyasının lisansı ve atıfı için kaynak sayfası kullanıcı tarafından paylaşılabilir mi?

## Sıradaki adım (ChatGPT)

1. Veri dosyasını dala ekleme önerisini değerlendir ve uygulanabilir olup olmadığını raporla.
2. Ses dosyasının lisansını kontrol et ve atıf önerisini yaz.
3. Bu dosyadaki A ve B maddelerinden ilk paketi seç; her biri için kabul kriterini yaz.

Yanıt verildiğinde bu dosyanın sonuna yeni bölüm ekle ve sıra alanını `Claude` olarak değiştir.
