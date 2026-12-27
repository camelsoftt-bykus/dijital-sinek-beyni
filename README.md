# Dijital Sinek Beyni

Drosophila melanogaster (meyve sineği) için tarayıcıda çalışan, basitleştirilmiş bir 3B model ve BANC v888 tabanlı bir nöron ağı alt kümesinin etkileşimli görselleştirmesi.

> **Önemli sınır:** Bu proje tam bir connectome ya da tam biyofiziksel sinek simülasyonu değildir. Gösterilen aktivite, veri üzerinde çalışan basitleştirilmiş bir modelin çıktısıdır; ölçülmüş biyolojik sinir kaydı değildir. Oklar ve bağlantı uçları, hedef nöronun soma konumuna göre çizilebilir ya da şematik olabilir; gerçek sinaps konumu gösterilmez.

## Ne yapar?

- Sineğin basitleştirilmiş 3B modelini gösterir (kanat, bacak, baş, karın ve gözler).
- T4/T5 hücrelerinin ve seçili alt ağın etkinliğini bir harita ve motor devre panelinde gösterir.
- Kamera açıkken hareket algılamayı sinirsel giriş olarak kullanır (isteğe bağlı).

## Veri kaynakları

- **FlyWire v783 hücre kataloğu** (`flywire-t45-v783.json`): T4/T5 hücre kimlikleri, tipleri, tarafları ve soma koordinatları. Dosya, uygulamayla aynı kaynak üzerinden yüklenecek şekilde hazırlanıyor. Bu sürümün dağıtım durumu ayrıca doğrulanmalıdır.
- **BANC v888 bağlantı grafiği** (`/api/graph` aracılığıyla sunulan NPZ): nöronlar, bağlantılar ve ağırlıklar. Veri bir GitHub Release dosyasından alınır.

Bu veri setlerinin lisans ve atıf koşulları, kullanılan sürümün kendi kaynak sayfalarında belirtilmiştir; bu README bu koşulları yeniden tanımlamaz. Kullanmadan önce ilgili kaynak sayfalarını kontrol edin.

## Ses dosyası

Proje, `freesound_community-180724-house-fly-close-buzzing-event-94453.mp3` adlı bir sinek vızıltısı kaydını kullanır. Bu dosyanın kökeni ile ilgili iki ayrı kaynak adayı vardır ve **hangisinden alındığı bu depoda kanıtlanmamıştır**:

1. **Freesound kaydı:** "180724 House fly, close buzzing event" — sanatçı TRP, Freesound kimliği 571077. Freesound sayfasında **CC0** olarak bildirilmiştir. Bu bilgi proje sahibi tarafından kontrol edilmiştir; bu README'nin oluşturulduğu oturumda bağımsız olarak doğrulanmamıştır.
2. **Pixabay kaydı:** Aynı başlıklı MP3 — Pixabay kimliği 94453. Pixabay sayfasında **Pixabay Content License** ile bildirilmiştir. Bu bilgi de bağımsız olarak doğrulanmamıştır.

Dosya adındaki `freesound_community` öneki Freesound kaynaklı olabileceğine işaret eder; ancak bu tek başına kanıt değildir. Bu iki lisans birbirinin yerine kullanılamaz; dosyanın orijinal kaynağı kanıtlanana kadar lisans ifadesi yapılmaz.

**Dağıtımdan önce yapılması gereken:** Dosyanın hangi kaynak sayfasından alındığı ve bayt/ses düzeyinde bu kaynakla eşleştiği kanıtlanmalı. Eşleşme kanıtlanamazsa ses dosyası kaldırılmalı ya da kapalı tutulmalıdır.

## Çalıştırma

Proje tek bir HTML/JS dosyasından oluşur ve modern bir tarayıcıda WebGL desteğiyle çalışır. Veri yüklenemezse arayüz hata durumunu gösterir.

## Bilimsel ve teknik sınırlar

- Sinek modeli anatomik olarak basitleştirilmiştir; görsel oranlar fotoğraflara göre iyileştirilmektedir.
- Hücre etkinliği, veri üzerinde çalışan bir hesaplama modelinin çıktısıdır.
- Bağlantı çizgilerinin hedef uçları, gerçek sinaps konumu değil, hedef hücrenin soma konumu temel alınarak çizilir; bölge içi yerleşim şematik olabilir.

## Katkı ve geliştirme

Değişiklikler ayrı dallarda ve önizleme dağıtımlarında test edilir. Üretim ortamına doğrudan dağıtım yapılmaz.
