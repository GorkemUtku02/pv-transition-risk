# Yanıt 15 — İnceleme 15'e verilen kararlar

İncelenen: Kaggle eğitimleri, içe alma, 13. paketten sonra incelemesiz yapılan düzeltmeler ve doğrulama puanlaması. İnceleme sonucu: ONAY: hayır. Bu, 15 numaralı paketin birinci turu. Bu düzeltmelerin kontrolü bir sonraki paketin (TRG-Net) isteğine eklenecek; ikinci tur ayrı yapılmayacak.

| Madde | Karar | Yapılan |
| --- | --- | --- |
| K1 Rakip seçimi 4 basamağa yuvarlanmış skorlarla yapılıyordu; yapay eşitlik ya da sıra değişikliği olabilirdi | Kabul | `results/validation_scores.csv` artık tam hassasiyetle yazılıyor (`float_format` kaldırıldı). `select_rival` bu değerlerle sıralıyor. Yuvarlama yalnızca sunum için. |
| Y1 Ortak satırlar tutarlı | Bilgi | Değişiklik yok. |
| Y2 k'nin dışarıda bırakılmasının zamanlaması | Kabul | `docs/kararlar.md` 2.1'e eklendi: test bölümü aynı satır kuralıyla, değiştirilmeden puanlanır; makale açıklamanın ne zaman yazıldığını belirtir. |
| Y3 SHA-256 eşleşmesi yalnızca pencerelerin aynı olduğunu gösterir | Kabul | `score_validation.py` açıklaması buna göre daraltıldı: eşleşme pencerelerin aynı olduğunu gösterir; verinin ya da kodun doğru olduğunu göstermez. |
| E1 Sonuç kaydında commit yok (`git_head: null`) | Kabul | Puanlama bulutta, `.git` olmadan üretilmişti. Düzeltme iki commit'le yapılıyor: önce kod commit'lenecek; sonra doğrulama skorları ve bulut test raporu o commit'in dosya listesiyle yeniden üretilecek. Böylece kayıt commit'i ve `worktree: clean`'i gösterecek. Bu sonuçlar ikinci commit'te depoya girecek. Eski dosya depoya girmeden kenara alındı (`runs/eski/`). |
| E2 Havuz eksik; `select_rival.py` yok | Kabul | Docstring'deki var olmayan betik adı kaldırıldı. Seçim, kombinasyon rakipleri ve Chronos-2 puanlandıktan sonra TRG-Net paketinde yapılıp kaydedilecek. `select_rival` havuz eksikken hata veriyor. |
| E3 Gözlem kontrolü ±sonsuzu kapsamıyor | Kabul | `window_observed` artık `np.isfinite` kullanıyor; test'e sonsuz değer durumu eklendi. Karar 2.1'deki ifade "NaN ya da ±sonsuz olmayan" diye netleştirildi. |
| Ö1–Ö3 | Kabul | K1, E2, E3 ve E1'de. |
| Ö4 Doğrulama skorları iyimser | Bilgi | Zaten yazılı; makalede test sonucu gibi sunulmayacak. |
| Ö5 Eski test raporu, güncel kodun test edildiğinin kanıtı değil | Kabul | Doğru. Bulut test raporu her pakette yeniden kaydediliyor; Kaggle GPU raporu her oturumda. Kural `docs/paper-trace.md`'de (kural 5). |
| Ö6 Belgeler tutarlı | Bilgi | Değişiklik yok. |

Testler: 95 (sonsuz değer durumu mevcut teste eklendi).
