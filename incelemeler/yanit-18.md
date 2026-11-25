# Yanıt 18 — İnceleme 18'e verilen kararlar

İncelenen: 17. paketin birinci turu (karar 7, `pvtr/combiners.py`, `scripts/score_combiners.py`, `select_version.py`, `select_rivals.py`). İnceleme sonucu: ONAY: hayır; gerekçe K1. Not: paketin kodu inceleme sırasında 759c55f olarak commit'lenmişti; o commit'in mesajı yanlışlıkla bir önceki commit'in mesajı ("3. Kaggle oturumu…"). İçeriği 17. paketin kodu ve istek-18.

| Madde | Karar | Yapılan |
| --- | --- | --- |
| K1 C ve C-ramp'in sınıflandırıcıları doğrulama etiketleriyle erken duruyor; katlar dışı skorlar gerçekten katlar dışı değil | Kabul | `combiners.training_parts`: sınıflandırıcılar eğitim günlerinin ilk %90'ında öğreniyor, erken durma son %10'unda; hiçbir doğrulama etiketi girmiyor. Karar 7 güncellendi (sızıntı düzeltmesi, ayar değil). Test: bütün doğrulama ve test etiketleri değiştirilince olasılıklar aynı kalıyor. Birleştirme skorları düzeltilmiş kodun commit'iyle yeniden üretilecek; ön skorlar kullanılmayacak. |
| K2 Test kapısı erişim denetimi değil, prosedürel | Bilgi | Zaten öyle anlatılıyor. E3'teki öneri test puanlama paketinde uygulanacak: puanlama betiği `rival.json`'daki seçimleri skor dosyalarından kuralla yeniden hesaplayıp karşılaştıracak. (`runner.py` 96 eğitimin kaydında olduğu için `check_selection`'a dokunulmuyor.) |
| Y1 3 adımlık rampa 45 dakika, Iqbal'in 15 dakikası değil | Kabul | Karar 7 ve `origin_ramp` docstring'i: "3 adımlık (45 dakikalık) rampa; adım sayısı korunuyor, süre değil". Makalede böyle anlatılacak. |
| Y2, Y4 Uyarlamalar; B1b ve C Iqbal'in yönteminin aynısı değil | Kabul | Karar 7, "Zamanlama" maddesi: "veri çözünürlüğüne ve mevcut ölçümlere göre uyarlandı"; B1b ve C fikrin uyarlaması. |
| Y3 İnceleme 16 ve 17 kapandı | Bilgi | — |
| E1, Ö3 B2'nin doğrulamanın 4/5'iyle öğrenilmesi | Kabul | Makalede: uzmanlar donmuş; ağırlık, meta-model, eşik ve uzman seçimi doğrulamada katlar dışında öğreniliyor, skorlar katlar dışı. |
| E2, Ö4, Ö5 Kod ve belgeler K1 yüzünden tutarsız; yeniden üretim | Kabul | K1 düzeltildi; README ve `paper-trace.md`'deki "out-of-fold" ifadesi artık doğru. Skorlar, kayıtları ve seçimler düzeltilmiş kodun commit'iyle yeniden üretilecek. |
| E3 Sıralama doğru; seçim kuralı kod tarafında doğrulanmıyor | Kabul | K2'deki gibi test puanlama paketinde. |
| E4, E5 B1b eşiği katlar içinde; 15 dakikada C = B2 | Bilgi | — |
| E6 Kod commit'lenmemiş | Bilgi | 759c55f'te commit'lendi (mesajı yanlış, yukarıdaki not). |

Testler: 114.
