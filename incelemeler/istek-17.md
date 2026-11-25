# İstek 17 — Danışma: TRG-Net'in sürüm seçimi (karar 6)

Tarih: 25 Kasım 2026
Bu bir kod incelemesi değil, bir yöntem danışmasıdır. Kod değişmedi (17b807f). Sorulan: `docs/kararlar.md` karar 6. Bu karar henüz commit'lenmedi ve iki dallı sürümlerin hiçbir sonucu yok. Test bölümü hiçbir model için açılmadı.

## Durum

- **Karar 5'in kuralıyla λ seçildi:** 0,1 (`results/selection/lambda.json`; adaylar 0,001, 0,01, 0,1).
  - Sıralama: 0,1: 6,954; 0,01: 7,016; 0,001: 7,087.
  - λ büyüdükçe hata düşüyor; seçilen değer ızgaranın kenarında.
- **DKASC doğrulaması** (3 tohumun ortalaması, ortak satırlar, geçiş penceresi nRMSE %):

| | 1 sa geçiş | 4 sa geçiş | 1 sa tüm gündüz | 4 sa tüm gündüz |
|---|---|---|---|---|
| Üç dallı TRG-Net (λ = 0,1) | 6,37 | 7,54 | 5,65 | 7,10 |
| Aynı ağ, no-BCE kontrolü (λ = 0) | 6,50 | 7,73 | 5,78 | 7,25 |
| xLSTM | 6,28 | 7,55 | 5,59 | 7,31 |
| xLSTM+Mamba ortalaması | 6,27 | 7,58 | 5,58 | 7,12 |
| Mamba | 6,45 | 7,87 | 5,70 | 7,23 |
| CNN-BiLSTM-Att (bileşen değil) | 6,29 | 7,45 | 5,58 | 7,04 |

- **Risk başlığı ve kapı:** risk başlığının doğrulama ROC-AUC'si λ = 0,1'de 0,82–0,85, no-BCE'de 0,3–0,7. Kapıda çökme yok. 4 saatte ağırlığın çoğu Mamba ve xLSTM'de, TimeXer'de %3–22.
- **B1a, B1b, B2 ve statik topluluk** henüz hesaplanmadı. Karşılaştırılan model bu yüzden henüz seçilmedi.

## Karar 6 (taslak)

- **Proje sahibinin isteği:** iki dallı ve üç dallı sürümlerin hepsi eğitilsin, iyi olan seçilsin, makalede de bu yazılsın.
- **Sürümler:** üç dallı TRG-Net ve üç iki dallı sürüm (xLSTM+Mamba, xLSTM+TimeXer, Mamba+TimeXer).
  - Hepsi λ = 0,1 ile; iki dallılar için λ yeniden aranmıyor.
  - Her sürüm no-BCE kontrolüyle; DKASC'de, üç tohumla (18 yeni eğitim).
- **Seçim kuralı:** λ'nın kuralıyla aynı.
  - DKASC doğrulamasında 1 sa ve 4 sa geçiş nRMSE ortalaması en düşük olan seçilir.
  - Eşitlikte üç dallı sürüm.
  - Seçim State Grid eğitimlerinden, karşılaştırılan modelin seçiminden ve testten önce dosyaya yazılır.
- **Sonrası:**
  - State Grid ve Oracle eğitimleri yalnızca seçilen sürümle yapılır.
  - DKASC testinde bütün sürümler raporlanır; ana iddia seçilen sürümle test edilir.
  - Karşılaştırma havuzu değişmez (üç uzman, üç ikili ortalama, statik topluluk, B1a, B1b, B2).

## Soruların

1. Sürümü bu şekilde, DKASC doğrulamasında seçmek savunulabilir mi? Yoksa üç dallı sürümü ana model olarak bırakıp iki dallıları yalnızca keşifsel ablasyon olarak mı raporlamalıyız? Hakem açısından hangisi daha güçlü?
2. İki dallı sürümlerde λ'yı yeniden aramamak (üç dallıda seçilen 0,1'i kullanmak) doğru mu?
3. Doğrulamada TRG-Net en iyi bileşeni 1 saatte geçemiyor, 4 saatte berabere. Ama aynı kapasitedeki no-BCE kontrolünü %2 geçiyor. Bu durumda makalenin ana iddiası ve çerçevesi nasıl olmalı? Ana testi yine karar 4'teki gibi yapıp sonucu ne çıkarsa raporlamak mı, yoksa başka bir çerçeve mi?
4. λ'nın ızgaranın kenarında seçilmesi: ızgarayı genişletmeli miyiz (ör. 0,3 ve 1, keşifsel olarak), yoksa sınırlılık olarak mı yazmalıyız?
5. Doğrulamada art arda yapılan seçimler (λ, sürüm, karşılaştırılan model): bunlar nasıl raporlanmalı? Test istatistiğinde sürüm sayısı için ek bir düzeltme gerekir mi?
6. Karar 6'nın yazılışında eksik ya da yanlış bir şey var mı?

Kısa yaz. Bulguları K/Y/E/Ö biçiminde ver, en sonda her soruya bir cümlelik önerini ve ONAY: evet/hayır (karar 6 olduğu gibi uygulanabilir mi) yaz.
