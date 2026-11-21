## 1. Kritik hatalar

**K1 — `best_threshold`, tüm olasılıkları “negatif” sınıflandıran eşiği değerlendirmiyor.** `threshold_counts` her benzersiz olasılık için `p >= t` kuralını doğru sayıyor; eşit olasılıklar birlikte sayılıyor. Ancak en yüksek olasılık eşiği bile en az bir örneği pozitif tahmin eder. Bütün aday eşikler negatif MCC verirse, tüm örnekleri negatif tahmin etmenin MCC’si 0 olsa bile seçilemez ve daha kötü bir eşik dönebilir. Mevcut ters sıralı test bu açığı yakalamıyor. **Düzeltme:** tüm-negatif tahminini de MCC/F1 adayları arasına ekleyin ve eşik davranışını test edin.

**K2 — Kısmi ret, KURALLAR.md 5. maddeyle savunulamıyor.** `dkasc-locked` seçeneğinin eşikleri DKASC eğitim yüzdeliklerinden alıp State Grid’e aynen uygulaması kurala uygun. Fakat “tekrar” protokolünde State Grid istasyonlarının kendi eğitim yüzdeliklerinden eşik hesaplanması, State Grid verisinde eşik ayarıdır; kural tüm eşik kararlarının yalnızca DKASC’de verilmesini şart koşuyor. Üstelik mutlak eşiklerin State Grid yüzdelikleri görüldükten sonra seçildiği README’de yazıyor. Bu protokollerin sonuçlarını raporlamak veya K2/Ö3’ü kısmen reddetmek, sonradan ayar değiştirilmediği gerekçesiyle kurala uygun hâle gelmiyor. **Düzeltme:** State Grid’den eşik türeten percentile protokolünü ve State Grid sonuçlarını etkileyen sonradan seçilmiş mutlak eşik sonuçlarını kurala uygun ana sonuçlar olarak sunmayın; DKASC’de kilitlenmiş eşiklerle elde edilen sonuçları kullanın.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — README’deki feasibility sayımları.** `python scripts/summarize_feasibility.py` çıktısı, ilgili CSV’lerle ve README’deki yüzdebirlik, duyarlılık ve `dkasc-locked` sayımlarıyla uyuşuyor. Ancak K2 nedeniyle yalnızca DKASC’de kilitlenen eşik sonuçları kural kapsamındaki State Grid değerlendirmesi olarak sunulabilir.

## 3. Eksikler

**E1 — MCC/F1 eşik testlerinde tüm-negatif aday yok.** Eşik testleri eşit olasılıkları, `p >= t` sayımlarını ve tek değerli olasılığı inceliyor; fakat hiçbir örneği pozitif tahmin etmeyen seçeneğin optimal olabileceği durumu kapsamıyor. K1’deki düzeltmeyle birlikte brute-force karşılaştırmasına bu adayı da ekleyin.

## 4. Somut öneriler

**Ö1.** K1’de belirtilen tüm-negatif adayını değerlendirin ve ters sıralı, tüm aday pozitif eşiklerin negatif MCC verdiği bir test ekleyin.

**Ö2.** K2 ve Ö3’ü tam kabul edin; `dkasc-locked` sonuçlarını kurala uygun State Grid değerlendirmesi olarak ayırın ve README’de kural dışı eşik protokollerinin sonuçlarını ana bulgulardan çıkarın.

ONAY: hayır