# Yanıt 10 — İnceleme 10'a verilen kararlar

İncelenen: `docs/teklif.md`. İnceleme sonucu: ONAY: hayır. Bu, 10 numaralı paketin birinci turu.
Bütün maddeler kabul edildi. Teklif (claude.ai dokümanı, revizyon 30) ve repodaki kopyası güncellendi. Hâlâ hiçbir derin model sonucu yok.

| Madde | Karar | Yapılan |
| --- | --- | --- |
| K1 Serbest kapı, risk sinyali ile ortak eğitimin etkisini ayırmıyor | Kabul | Serbest kapı yeniden tanımlandı: TRG-Net'in aynı mimarisi ve aynı ortak eğitimi, λ = 0 (risk başlığı duruyor, gözetim yok). Katkıyı ayıran karşılaştırma TRG-Net ile serbest kapı arasında; yalnızca gözetim farklı. Model seçimi dokümanındaki satır da aynı tanıma çekildi. |
| K2 Geçme ölçütü karar kaydıyla tam eşleşmiyor | Kabul | Özet ve geçme ölçütü paragrafı karar kaydıyla aynı: iki ufukta da (1) geçiş penceresinde tek yönlü test, α = 0,05, gün ve eşleşmiş tohum bootstrap'ı; (2) tüm gündüz nRMSE oranının tek yönlü %95 üst sınırı 1,02'nin altında. |
| Y1, Y4 "Hiçbir çalışma" iddiası fazla kesin | Kabul | İddia arama kapsamına bağlandı (FastTrack/OpenAlex, 2025–2026 PV tahmin literatürü, 21 Kasım 2026). Iqbal, Ding ve Wang W. (ADrift) için kapı ayrıntılarının tam metinden kontrol edilmesi gerektiği yazıldı; o zamana kadar bunun aramamız hakkında bir ifade olduğu belirtildi. Araştırma boşluğu cümlesi "aradığımız literatürde" ile başlıyor. |
| Y2 TimeXer yeniliği | Kabul | Model seçimi belgesinde zaten "aramamızda bulunamadı" ve "daha geniş aramada da doğrulanırsa" biçiminde; teklifte TimeXer için ayrı bir yenilik iddiası yok. Katkı 3, arama kapsamıyla sınırlı. |
| Y3, Ö5 Konferans makaleleri ve DKASC portalı | Kabul (karar 3 ile) | Mimari makaleleri için istisna proje sahibinin kararı olarak `docs/kararlar.md`'ye yazıldı (karar 3) ve teklifte "Citation rule" olarak açıkça belirtildi. Konferans makaleleri Q1–Q2 dergi gibi gösterilmiyor. DKASC portalı kaynakçadan çıkarılıp veri erişim notuna taşındı. |
| E1 Etiket ve tahmin ayrımı | Kabul | Gösterim ayrıldı: kapı yalnızca p̂(t, h) görüyor; y(t, h) yalnızca risk başlığının eğitim kaybında. Sızıntı kurallarına ayrı madde olarak eklendi. |
| E2 Ablasyonda eğitim düzeni | Kabul | Ablasyon tablosuna "Experts" sütunu eklendi (ayrı eğitilip dondurulmuş ya da kapıyla birlikte eğitilmiş). |
| E3 C-ramp tanımsız | Kabul | C-ramp ana tablodan çıkarıldı; ancak Iqbal'ın rampa etiketi tam metinden birebir yeniden üretilebilirse eklenecek. |
| E4 TRG-Net ayrıntıları eksik | Kabul | Sonuç görülmeden sabitlendi: 24 saatlik giriş penceresi (96 adım, bütün modellerde aynı); her dal üç ufuk için doğrudan çıktı; risk başlığının iki çıktısı (1 sa, 4 sa); kayıp = üç ufkun eşit ağırlıklı ortalama MSE'si + λ × iki risk çıktısının ortalama BCE'si; 15 dakikada kapı yalnızca kodlayıcı durumunu kullanıyor. |
| E5 Q1–Q2 doğrulama izi | Kabul | Kaynakçaya denetim tablosu eklendi (SCImago 2025, en iyi kategori, tür). Çeyreğin en iyi kategoriye göre değerlendirileceği karar 3'e yazıldı. Kaynakçadaki 11 kaydın hepsi Q1, Iqbal (CMES) Q2. |
| Ö1–Ö4, Ö6 | Kabul | Yukarıdakilerle karşılandı. |

Açık iş: Iqbal, Ding ve Wang W. (ADrift) çalışmalarının tam metinden kapı ayrıntılarının kontrolü.
