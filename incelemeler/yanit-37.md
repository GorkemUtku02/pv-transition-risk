# Yanıt 37 — İnceleme 37'nin maddeleri (26. paketin ikinci, son turu)

Tarih: 1 Aralık 2026

İnceleme 37 **ONAY: evet** verdi; kritik hata yok. 26. paket iki turla kapandı.

- **E1 / E3 / Ö1 (yeniden yapılacak eğitimlerin kapsamı):** karar 19'un ekine kural eklendi: eğitimi, ağırlık yüklemesini
  ya da pencere veya etiket üretimini değiştiren bir hata bulunursa etkilenen bütün eğitimler yeniden yapılır ve adlarıyla
  yazılır. Bu turda böyle bir hata bulunmadığı için hiçbir eğitim yeniden yapılmadı; bu da eke yazıldı. 63 eğitimin 63'ü
  bitti, hiçbiri hata vermedi.
- **E2 / Ö2 (zaman çizgisi):** "Önceden görülenler" maddesine, karşılaştırma kurallarının eğitimlerden önce yazılıp
  commit'lendiği (7a61db5) ayrı bir cümleyle eklendi.
- **Ö3:** değişiklik gerekmiyor.

Puanlama (`score_finetune.py`) bundan sonra bir kez yapılacak: önce doğrulama bölümünde prova, sonra test.
