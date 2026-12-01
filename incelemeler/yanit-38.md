# Yanıt 38 — İnceleme 38'in maddeleri (27. paketin birinci turu)

Tarih: 1 Aralık 2026. Hiçbir öğrenme hızı eğitimi yapılmadı.

- **K1 (zaman çizelgesi): düzeltildi.** Karar 20'nin girişi artık açıkça söylüyor: kurallar öğrenme hızı eğitimlerinden
  önce, ama DKASC'nin ve transferin bütün test sonuçları görüldükten sonra yazıldı; "önceden" yalnız bu eğitimlere göre
  önce demektir; analiz bu yüzden keşifsel ve yalnız doğrulama bölümüne dayalı.
- **E1 / Ö3 (donanım): düzeltildi.** `score_lr_check.py` her eğitimin özetindeki GPU türünü ve GPU'yu paylaşan eğitim
  sayısını kaydediyor; karar 20'nin eğitimlerinden biri ana eğitimlerde olmayan bir GPU türünde yapıldıysa puanlama
  duruyor (`check_hardware`, test eklendi). Eğitim ayarının tamamı zaten denetleniyordu.
- **E2 / Ö2 (test tahminleri): düzeltildi.** Karar 20'de: eğitimler etiketsiz test tahminleri yazar; bunlar hiç okunmaz ve
  puanlanmaz, puanlama betiği yalnız doğrulama tahminlerini okur. Betiğin açıklaması da aynı.
- **E3 (kapsam): düzeltildi.** Sınırlılıklara "bulgular yalnız DKASC doğrulama dönemi içindir" eklendi; makalede de böyle
  yazılacak.

Bu paketin ikinci (son) turu, Kaggle eğitimleri ve puanlama bittikten sonra sonuçla birlikte istenecek.
