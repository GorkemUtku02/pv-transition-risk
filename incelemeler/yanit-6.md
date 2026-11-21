# Yanıt 6 — İnceleme 6'ya verilen kararlar

İncelenen: yeni metrik kodu. İnceleme sonucu: ONAY: hayır. Bu, 6 numaralı paketin birinci turu.

| Madde | Karar | Gerekçe / yapılan |
| --- | --- | --- |
| K1 MCC hesabında precision = 0 iken FP sıfır sayılıyor | Kabul | Hata gerçekti. `best_threshold` artık `precision_recall_curve`'den türetmiyor; yeni `threshold_counts` her farklı olasılık değeri için "p ≥ t" kuralının TP, FP, FN ve TN sayılarını doğrudan sayıyor. Eşitlikte en yüksek eşik seçiliyor. Etkisi: bu hata raporlanan hiçbir sonucu değiştirmemişti. Yeniden üretilen dosyalarda bütün seçilen eşikler ve MCC değerleri öncekiyle aynı. |
| K2 State Grid'de yüzdelik eşik hesaplamak kuralı ihlal ediyor | Kısmen ret, yeni protokol eklendi | Yanıt 5, K1 ile aynı konu. Yüzdelik kural (50. ve 75. yüzdelik) önceden sabitlendi ve her istasyonun yalnızca eğitim bölümüne uygulanıyor. Bu, yöntemin yeni bir sahaya uygulanma biçimi (tekrar); State Grid sonucuna bakarak seçilmiş bir şey yok. İnceleyicinin istediği katı kontrol de eklendi: `--thresholds dkasc-locked`, DKASC eğitim yüzdeliklerini (0,014 / 0,073) hiç değiştirmeden bütün veri setlerine uyguluyor (`results/feasibility_dkasc_locked.csv`). Sonuç: tam model 8 hücrenin 8'inde ROC-AUC, PR-AUC, Brier ve log-loss'ta önde; MCC'de 7/8, kalibrasyon hatasında 6/8. State Grid istasyon 2, 4 saatte gerçek bir üstünlük yok (ROC-AUC 0,732'ye 0,732; MCC 0,28'e 0,38). README'de "bağımsız" ifadesi kaldırıldı; iki kullanım "tekrar" ve "katı kontrol" olarak adlandırıldı. Hangi yorumun esas alınacağı Görkem'in onayında. |
| Y1, Y2 Sayımlar | Değişiklik yok | İnceleyici sayımların CSV'lerle uyuştuğunu doğruladı; yorum sınırı K2 ile ele alındı. |
| Y3 Test sızıntısı | Değişiklik yok | İnceleyici eşik seçiminde test sızıntısı olmadığını doğruladı. |
| E1 MCC uç durum testleri yok | Kabul | Eklenen testler: çok sayıda eşitlik içeren rastgele veride her eşik için sayımların ve seçilen eşiğin scikit-learn `confusion_matrix`, `matthews_corrcoef` ve `f1_score` ile kaba kuvvet karşılaştırması; ters sıralı tahmin (en yüksek eşiklerde precision 0); tek değerli olasılık. |
| E2 p = 0 / p = 1 testi yok | Kabul | Kendinden emin yanlış tahminlerde log loss ve log-loss skill'in sonlu kaldığını ve skill'in negatif çıktığını kontrol eden test eklendi. |
| E3, Ö4 ECE `bins` kontrolü yok | Kabul | `bins` pozitif tam sayı değilse `ValueError`; kutu sınırları docstring'e yazıldı; geçersiz değerler için test eklendi. |
| E4 ECE kutulamaya bağlı; eşik aralığı kontrolü yok | Kabul | Bütün sonuçlarda 10 kutu kullanıldığı README'ye ve docstring'e yazıldı. `classification_scores` [0, 1] dışındaki eşiği reddediyor; test eklendi. |
| Ö1, Ö2 | Kabul | K1 ve E1 ile karşılandı. |
| Ö3 | Kısmen ret | K2 ile aynı gerekçe; DKASC'de kilitli sonuçlar ayrıca raporlanıyor. |
| Ö5 Sayımlar yeniden üretilebilir olsun | Kabul | `scripts/summarize_feasibility.py` README'deki bütün sayımları CSV'lerden yazdırıyor; README bu betiğe atıf yapıyor. |

Testler: 46 test geçti (bulutta Python 3.13).
