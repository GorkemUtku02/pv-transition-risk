# Yanıt 19 — İnceleme 19'a verilen kararlar

İncelenen: 17. paketin ikinci ve son turu (K1 düzeltmesi, Chronos-2, test istatistiği, sürüm seçimi). İnceleme sonucu: ONAY: hayır; gerekçe K1 (istatistik). İnceleme 18'in maddeleri kapandı (Ö5). Bu, paketin son turuydu; düzeltmelerin kontrolü test puanlama paketinin isteğinde.

| Madde | Karar | Yapılan |
| --- | --- | --- |
| K1 Holm'a verilen "p" gerçek bir p değeri değil (farkın ≥ 0 olduğu tekrarların oranı) | Kabul | `stats.superiority`: p artık sıfıra kaydırılmış bootstrap ile, p = (1 + #{d* − d̂ ≤ d̂}) / (B + 1). Holm bu p'yi kullanıyor. Eski oran "share of replicates with difference >= 0" adıyla yalnızca betimsel. Ana karar kuralı (yüzdelik üst sınır < 0, 2.4) değişmedi. Karar 9'a yazıldı; test açılmadan. Test: fark yokken p < 0,05 oranı düşük kalıyor. |
| Y1 Chronos-2 API kullanımı doğru | Bilgi | — |
| Y2, Ö4 Chronos-2'nin girdi gösterimi derin modellerden farklı | Kabul | Karar 8'e "Bilgi farkı" maddesi: makalede "ortak pencere ve ölçümler üzerinde, kendine özgü girdi gösterimiyle zero-shot kıyas". Gerçek ağırlıklarla çalışma 5. oturumda; kayıtları sonra incelenecek. |
| Y3, Ö2 No-BCE gözlemi doğrulama sonucu, genellenemez | Kabul | Karar 9'a "Etiket gözetiminin sürümler arasında tutarlılığı": dört sürüm × iki ufuk tablosu, keşifsel; çıkarım yalnızca seçilen sürüm ile no-BCE'si. |
| E1, Ö3 README test sayısı eski | Kabul | 123. |
| E2, Ö3 paper-trace "opens the test split" yanıltıcı | Kabul | Satır: seçim yalnızca doğrulamada; test ayrı puanlama adımında. |
| E3 Puanlama betiği henüz yok | Bilgi | Bir sonraki pakette; seçimleri yeniden hesaplayıp karşılaştıracak. |
| Ö1 | Kabul | K1'de. |
| Ö5 İnceleme 18 kapandı | Bilgi | — |
