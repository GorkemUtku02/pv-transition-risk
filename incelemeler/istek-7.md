# İstek 7 — Yeni metrikler, ikinci kontrol

Tarih: 21 Kasım 2026
Bu, 6 numaralı paketin ikinci ve son turu. Bütün kodu baştan inceleme; yalnızca düzeltmeleri kontrol et.

Okunacak dosyalar:
- `incelemeler/inceleme-6.md`: senin ilk incelemen
- `incelemeler/yanit-6.md`: her maddeye verilen karar ve gerekçesi
- `pvtr/metrics.py` (`threshold_counts`, `best_threshold`, `expected_calibration_error`, `classification_scores`)
- `tests/test_metrics.py`
- `scripts/run_feasibility.py` (yeni `dkasc-locked` seçeneği), `scripts/summarize_feasibility.py`
- `README.md` ve `results/feasibility_*.csv`

## Kontrol etmeni istediklerim

1. K1 düzeltmesi doğru mu? `threshold_counts` eşitliklerde ve "p ≥ t" kuralında doğru sayıyor mu, testler bunu yeterince sınıyor mu?
2. `dkasc-locked` seçeneğinde State Grid'den herhangi bir bilgi eşiğe giriyor mu? DKASC yüzdelikleri yalnızca DKASC eğitim bölümünden mi geliyor?
3. README'deki sayımlar `python scripts/summarize_feasibility.py` çıktısıyla ve CSV'lerle uyuşuyor mu?
4. Yanıt 6'daki kısmi retler (K2, Ö3) proje kurallarının KURALLAR.md'deki 5. maddesine göre savunulabilir mi?

Yeni bir sorun bulmadıysan uzun yazma; kalan sorunları aynı K/Y/E/Ö biçiminde listele.
