# Yanıt 9 — İnceleme 9'a verilen kararlar

İncelenen: `docs/kararlar.md`, ikinci tur. İnceleme sonucu: ONAY: hayır. 8 numaralı paket bu turla kapatıldı (paket başına en fazla iki tur). Kalan maddelerin hepsi kabul edildi ve karar kaydına işlendi; hâlâ hiçbir derin model, TRG-Net ya da rakip birleştirme sonucu yok.

| Madde | Karar | Yapılan |
| --- | --- | --- |
| K2 Üç tohum yetersiz; tohumlar eşleşmiyor | Kabul | Tohumlar indeksle eşleştirildi: her tekrarda tek bir tohum indeksi çekilip bütün modellere uygulanıyor. Güven aralıklarının üç tohuma ve test günlerine koşullu olduğu "Sınırlar" maddesinde yazıldı. Bütçe yeterse TRG-Net ve seçilen rakip için 5 tohumla duyarlılık. |
| K3 DM'de h − 1 gecikmesinin gerekçesi | Kabul | DM ikincil kaldı; h − 1, 2h ve Newey–West otomatik bant genişliğiyle raporlanacak. |
| Y2 0,01 puanlık tolerans "en güçlü rakip" tanımıyla çelişiyor | Kabul | Tolerans kaldırıldı; en düşük doğrulama geçiş nRMSE'si seçiliyor, yalnızca birebir eşitlikte ikincil kurallar devreye giriyor. |
| E4 Bootstrap ayrıntıları ve günler arası bağımlılık | Kabul | Blok bir takvim gününün bütün satırları; her tekrarda test günü sayısı kadar gün. Günlerin bağımsız çekilmesinin sınırı yazıldı; ardışık 3 günlük hareketli bloklar duyarlılık analizi. |
| E1 Ortak satır kümesi test tahminlerine bağlı | Kabul | Ortak satır kümesi artık yalnızca veriye göre tanımlı (dört koşul + hedef ve ortak giriş penceresi sonlu). Giriş penceresi uzunluğu eğitimden önce sabitlenecek. Bir modelin bu satırlarda tahmin üretememesi hata sayılıyor, satır atılmıyor. |
| Ö2 %2 marjının gerekçesi | Kabul | Marjın bir yargı olduğu açıkça yazıldı; %1 ve %3 duyarlılık raporlanacak, karar %2'ye göre ve değiştirilmeden verilecek. |
| Ö3 | Kabul | K2, K3 ve E4 ile karşılandı. |
| Ö1, Ö4 | Değişiklik yok | İnceleyici karşılandığını doğruladı. |
