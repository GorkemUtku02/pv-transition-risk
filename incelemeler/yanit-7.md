# Yanıt 7 — İnceleme 7'ye verilen kararlar

İncelenen: yeni metrikler, ikinci tur. İnceleme sonucu: ONAY: hayır. 6 numaralı paket bu turla kapatıldı (paket başına en fazla iki tur).

| Madde | Karar | Gerekçe / yapılan |
| --- | --- | --- |
| K1 Tümü-negatif eşik aday değil | Ret (hata yok) | En düşük aday eşik `p ≥ min(p)` her örneği pozitif sayar; bu durumda TN = FN = 0 olduğu için MCC = 0'dır ve bu aday her zaman listededir. Dolayısıyla seçilen eşiğin MCC'si hiçbir zaman 0'ın, yani tümü-negatif tahminin altına düşemez. F1'de tümü-negatif tahmin 0 verir, tümü-pozitif tahmin pozitif F1 verir. Bu özelliği gösteren test eklendi (`test_threshold_never_worse_than_all_negative`, ters ilişkili tahminlerle 5 tohum). Kodda değişiklik gerekmedi. |
| K2 State Grid'den türetilen eşikler ana sonuç olamaz | Kabul (proje sahibinin kararıyla) | Görkem 21 Kasım 2026'da karar verdi. Ana protokol: DKASC eğitim yüzdelikleri (0,014 / 0,073) bütün veri setlerine değiştirilmeden uygulanıyor (`scripts/_common.py`, `load_protocol`). `run_feasibility.py` ve `run_baselines.py` varsayılan olarak bunu kullanıyor. İstasyonun kendi yüzdelikleri ve mutlak 0,05 / 0,10 yalnızca duyarlılık analizi. State Grid'de kilitli ayarlarla yeniden eğitim (tekrar) ve transfer, proje sahibinin kararıyla ikisi birden raporlanıyor. KURALLAR.md'nin 5. maddesi buna göre yeniden yazıldı. |
| Y1 Sayımlar | Değişiklik yok | İnceleyici sayımların CSV'lerle uyuştuğunu doğruladı. |
| E1, Ö1 Tümü-negatif testi | Kabul (test) | K1'deki test eklendi. |
| Ö2 Ana bulgular DKASC'de kilitli eşiklerle | Kabul | README'nin sonuç bölümü ana protokolle yeniden yazıldı. |

## Bu değişiklikle ortaya çıkan bulgu

Ana protokolde LightGBM'in geçiş pencerelerindeki hatası, pencere dışındakinden DKASC'de yaklaşık %22 yüksek; State Grid'de ise %7 düşük ile %14 yüksek arasında. Önceki 0,05 / 0,10 eşikleriyle görülen %60–69'luk DKASC farkı bu eşiklere bağlıymış. Sonuç README'de üç protokolün yan yana tablosuyla raporlandı. Ana protokol, hangi sonucun daha iyi göründüğüne göre değil, "State Grid'den hiçbir değer öğrenilmez" kuralına göre seçildi.

Testler: 51 test geçti.
