# Yanıt 25 — İnceleme 25'in maddeleri (20. paketin son turu)

Tarih: 26 Kasım 2026. Paket başına iki tur sınırı dolduğu için yeni istek yok.

- **Y1:** inceleme p formülünün doğru olduğunu kabul etti (basic bootstrap p). Karar 11'de artık adıyla ve tanımıyla yazıyor: d = A − B; p = (1 + #{d* − d̂ ≤ d̂}) / (B + 1), yani d* ≤ 2d̂. Kod değişmedi.
- **K1, E2, Ö3 (Oracle "üst sınır" ifadesi): kabul.**
  - Karar 11'de ve T7'nin notunda "üst sınır" ve "en çok kazanç" ifadeleri çıkarıldı.
  - Yeni ifade: gerçek geçiş etiketlerini kullanan, geriye dönük, tanısal bir karşılaştırma; tahmin anında uygulanamaz; olası bütün yönlendirmelerin üst sınırı değildir.
  - Makalede de böyle yazılacak.
- **Y2, Ö2: kabul.** Yanıt 24'teki "yüzdelik üst sınır < 0 ile pay < 0,05 aynı karardır" cümlesi fazla kesindi. Doğrusu şu: ikisi yaklaşık aynı yönde kanıt verir, ama sonlu tekrarda ve kuantil hesabına göre birebir aynı değildir. Karar 11 zaten ikisini birlikte istediği için bu eşdeğerliğe dayanmıyor.
- **E1: kabul.** Karar 11'de raporlama kuralının sonuçlar görüldükten sonra belirlendiği ve önceden belirlenmiş bir doğrulayıcı test olmadığı yazıldı. Makalede de böyle sunulacak.
- **Ö4:** tablolar, bu düzeltmelerin commit'inin temiz kopyasında yeniden üretilecek.
