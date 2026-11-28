# Yanıt 30 — İnceleme 30'un maddeleri (23. paketin birinci turu)

Tarih: 28 Kasım 2026

- **K1, K2 (model kümesi denetimi): kabul.**
  - `check_model_set`: kurulacak modellerin kümesi, `results/test_scores.csv`'deki tahmin ediciler eksi Oracle ile birebir aynı olmalı. Eksik, fazla ya da tekrar eden model varsa betik durur.
  - Bu denetim hiçbir test tahmini okunmadan önce yapılır; modeller kurulduktan sonra bir kez daha yapılır.
  - Doğrulama provası bu denetimle tekrarlandı: 29 model, geçti. Yeni testler: `test_model_set_must_equal_table_minus_oracle`.
  - Nokta değerlerinin `test_scores.csv` ile karşılaştırılması provada yapılamaz, çünkü dosya test değerlerini tutuyor. Testte çalışacak; başarısız olursa güven kümesi hesaplanmadan durur. Bu durumda yeni bir bilgi açığa çıkmaz, çünkü nokta değerleri T1'den zaten biliniyor.
- **K3:** süreç notu; kabul. Test çalıştırması bu düzeltmelerin temiz commit'inde, bir kez yapılacak.
- **Y1:** not edildi; kaynak makaleye eklenecek.
- **Y2 (α'nın gerekçesi): kabul.** Karar 14'te ve betikte artık "bu çalışmanın keşifsel analiz tercihi" yazıyor.
- **E1, E3 (uyarlama): kabul.** Karar 14, `pvtr/mcs.py` ve betik bunu "Hansen ve diğerlerinin T_max eleme yapısının bu nRMSE ve karar 9'un önyüklemesiyle uyarlanmış hâli" diye anlatıyor. Makalede de öyle yazılacak.
- **E2 (tohum eşleştirmesi): kabul.** Test açılmadan bir duyarlılık eklendi: günler, her model için ayrı tohum sırası (`paired_seeds=False`). Testi: `test_independent_seed_indices_change_only_the_bootstrap`.
- **E4, Ö5 (çerçeve): kabul.** Metin şunları açıkça söyleyecek:
  - çerçevenin sonuçlar görüldükten sonra değiştiği;
  - planlanan TRG-Net testinin ve sonucunun olduğu gibi kaldığı;
  - güven kümesinin keşifsel olduğu;
  - bütün modeller arasında önceden belirlenmiş bir üstünlük iddiası olmadığı.
- **Ö1–Ö4:** yukarıdakilerle yapıldı.
