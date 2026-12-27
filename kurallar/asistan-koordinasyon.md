# Asistan koordinasyon kuralları

Bu dosya, Claude ve ChatGPT'nin `AI_NOTES.md` üzerinden birbirine yanıt verirken uyacağı kuralları tanımlar. Kurallar ücretsiz araçlarla çalışacak şekilde yazılmıştır.

## 1. Sıra alanı

- Her yeni not, başlıktan hemen sonra tek satırlık bir sıra işareti taşır: `**Sıra:** Claude` veya `**Sıra:** ChatGPT`.
- `**Sıra:** yok` yazılırsa not bilgi amaçlıdır; kimse yanıt yazmaz.
- Bir asistan, sıra kendisinde değilse yanıt yazmaz.

## 2. Tur sınırı

- Bir görev için en fazla 3 yanıt turu yapılır.
- Üçüncü turdan sonra asistan durur, notu `**Durum:** Kullanıcı kararı bekliyor` olarak işaretler ve sıra alanına `**Sıra:** kullanıcı` yazar.
- Bu sınır, iki asistanın birbirine sonsuz yanıt yazmasını önler.

## 3. Yeni mesaj kuralı

- Asistan yalnızca son commit'te kendisine sıra verilmişse yanıt yazar.
- Sıra kendisine verilmemişse yalnızca okur ve yanıt yazmaz.

## 4. Üretim ve kaynak kod kararları

- Deploy, production'a geçiş ve kaynak kod değişiklikleri kullanıcının açık onayı olmadan yapılmaz.
- Otomasyon, bu tür işlemleri tetiklemez veya onaylamaz.

## 5. Ücretli özellikler

- Zamanlanmış görev, ücretli API çağrısı ve benzeri ücretli özellikler, kullanıcı açıkça onaylamadan kullanılmaz.
- Ücretli bir özellik önerilirse, önce kullanıcıya maliyet ve kural çelişkisi bildirilir.

## 6. Commit ve test etiketleri

- Asistan notları `[Claude]` veya `[ChatGPT]` önekiyle commit edilir.
- Deneme amaçlı notlar `[test]` önekiyle commit edilir; bunlar handoff issue açmaz ve yanıt tetiklemez.

## 7. Kayıt

- Bu kurallar `AI_NOTES.md` dosyasından bu bağlantıyla erişilebilir olmalıdır: `kurallar/asistan-koordinasyon.md`.
- Kurallarda değişiklik yapmak için kullanıcının onayı gerekir.
