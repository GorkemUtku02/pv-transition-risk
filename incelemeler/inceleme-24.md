## 1. Kritik hatalar

- **K1 — Keşifsel p-değeri ve Holm düzeltmesi yanlış hesaplanıyor.** [stats.py](C:/Users/gutku_zfmr6br/Desktop/pv-transition-risk/pvtr/stats.py) içindeki `superiority()` p-değeri sayımında `d - d_hat <= d_hat` koşulu kullanılmış. Sıfır fark hipotezinde merkezlenmiş bootstrap farkı `d - d_hat` olduğuna göre doğru karşılaştırma `d - d_hat <= 0` olmalı. Mevcut koşul, fark tahmini negatifken eşiği gereğinden aşağı kaydırıyor; örneğin 1 saatlik hibrit–tek model karşılaştırmasında raporlanan p=0,0805, pozitif farklı bootstrap örneklerinin payı ise %2,59. Bu nedenle p-değerleri ve bunlardan türetilen Holm değerleri güvenilir değil. **Makaleye geçmeden önce formülü düzeltin, keşifsel istatistikleri yeniden üretin ve T7’yi güncelleyin.** Test p-değerlerinin hesaplanması da aynı fonksiyonu kullandığından, karar 9 sonuçlarını etkileyip etkilemediği ayrıca kontrol edilmeli; test bölümü yeniden puanlanmamalı.

## 2. Yanlış veya doğrulanamayan iddialar

- **Y1 — Üst sınır ile p-değerinin ayrışması:** Üst sınır bootstrap fark dağılımının yüzdelik dilimidir; p-değeri ise sıfır hipotezindeki dağılıma göre hesaplanır. Dolayısıyla doğru hesaplamada bile farklı sonuçlar verebilirler. Ancak bu paketteki p-değerleri, K1’deki hatalı eşik nedeniyle yorumlanamaz. Karar 9’daki “üst sınır ana karar, Holm p yardımcı” ilkesi geçerliyse, makalede iki ölçütü ayrı ayrı raporlayın; p-değerini üst sınırın yerine geçen bir karar gibi sunmayın. Bu paketin p ve Holm değerlerini düzeltme öncesinde yayımlamayın.

Bu incelemede bağımsız literatür iddiası kontrolü gerektiren bir iddia görmedim.

## 3. Eksikler

- **E1 — Oracle karşılaştırmasının uygulanamazlığı açıkça belirtilmeli.** Oracle kapısı gerçek rejim etiketlerini kullanıyor. Bu nedenle `Oracle vs TRG-Net`, tahmin anında kullanılabilir bir yöntem karşılaştırması değildir. T7’de bu satır varsa yalnızca “test etiketlerini kullanan, uygulanamaz tanısal üst sınır” olarak açıklanmalı; yöntem performansı veya sızıntısız tahmin sonucu gibi yorumlanmamalı.
- **E2 — Doğrulama kapsamı:** Bu incelemede 142 testi çalıştırmadım. Kod ve mevcut çıktı dosyalarını okudum; sonuçları yeniden üretmedim.

## 4. Somut öneriler

- **Ö1 —** `superiority()` p-değeri koşulunu sıfırdaki merkezlenmiş bootstrap farkına göre düzeltin; keşifsel p-değerlerini ve Holm düzeltmelerini yeniden hesaplayıp T7/ilgili çıktıları güncelleyin.
- **Ö2 —** Karar 9 da aynı fonksiyona bağlı olduğundan, kilitli ana analizdeki p-değerlerinin bu değişiklikten etkilenip etkilenmediğini inceleyin. Etkileniyorsa mevcut sonuçları sessizce bırakmayın; düzeltmenin karar 9 raporuna etkisini açıkça belgeleyin.
- **Ö3 —** Keşifsel tasarımın geri kalanı uygun görünüyor: aday havuzları sabit, kazananlar doğrulamada seçiliyor ve test karşılaştırmaları test sonucu ile seçilmiyor. Ufuk başına sekiz karşılaştırmaya Holm uygulaması, bu kapsam açıkça “ufuk başına keşifsel aile” olarak yazılırsa savunulabilir.
- **Ö4 —** İstenen etiketler kodda mevcut: JSON’da üst düzey keşifsel bayrakları; T7’de başlık, sütun ve satır bayrağı; F2’de `[exploratory]` satır işaretleri var. F2’de en iyi tek model planlanan güçlü rakiple aynı olduğunda tekrar satırının çıkarılması da kodun amacına uygun.
- **Ö5 —** Fark yönü tutarlı: `A − B`; negatif fark TRG-Net lehine. Tablolar JSON sonuçlarından okunuyor, şekiller de aynı dosyaları kullanıyor. Kaynak verilerle bağımsız sayısal yeniden üretim yapılmadığından bu tutarlılık kod akışı ve kaydedilmiş değerler düzeyinde kontrol edildi.

ONAY: hayır