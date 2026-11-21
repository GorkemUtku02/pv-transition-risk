## 1. Kritik hatalar

- **K2 — Kısmen karşılandı.** Günleri yerine koyarak örneklemek günler arası, model başına tohum çekmek de tohum kaynaklı değişkenliği bootstrap’a dahil etmeyi amaçlıyor. Ancak yalnızca üç tohum, tohum dağılımını güvenilir biçimde tahmin etmeye yetmeyebilir; bootstrap tekrarını 10.000’e çıkarmak bu sınırlı bilgi miktarını artırmaz. Ayrıca modeller için tohumlar ayrı çekilirse, modeller arasındaki tohum eşleşmesi korunmuyor. Ana aralıkları “üç gözlenen tohum ve test günlerine koşullu” diye niteleyin; mümkünse ortak tohumları eşleştirerek çekin ve daha fazla tohumla duyarlılık kontrolü yapın.

- **K3 — DM tasarımı makul bir duyarlılık analizi, fakat gecikme gerekçesi hâlâ eksik.** Geçiş dışındaki zamanlarda kayıp farkını sıfırlayıp tam test serisinde HAC kullanmak, seyrek geçiş örneklerini alt seriymiş gibi ele alma sorununu gideriyor. Ancak geçiş göstergesi kümeli olabilir ve kayıplar `h−1` adımdan uzun bağımlılık taşıyabilir. `h−1` gecikmesinin yeterliliği gösterilmediği için DM sonucunu ikincil ve hassasiyet analizine bağlı tutun; gecikme duyarlılığını raporlayın.

## 2. Yanlış veya doğrulanamayan iddialar

- **Y2 — Tam karşılanmış değil.** Eşitlik kuralı yazılmış, ancak “fark 0,01 puandan küçükse” ifadesi, asıl ölçütün en düşük olduğu rakip yerine daha yüksek nRMSE’li bir rakibi seçebilir. Bu, “en güçlü rakip” tanımıyla çelişiyor. Seçim kuralının gerçekten bu olduğu teyit edilmeli; değilse fark eşiği kaldırılmalı veya seçilen rakip “eşdeğerlik toleransı içindeki rakip” diye adlandırılmalı. DOI gerektiren bir literatür iddiası değil.

## 3. Eksikler

- **E4 — Kısmen karşılandı.** Takvim günleri, 10.000 tekrar ve yüzdelik aralık yazılmış; fakat günlerin tüm gün satırlarını birlikte taşıyıp taşımadığı, test örneklemi uzunluğunun her tekrarda nasıl sabitlendiği ve günler arası seri bağımlılığın nasıl ele alındığı açık değil. Günleri bağımsız çekmek ardışık günler arasındaki bağımlılığı korumaz. Bu sınırı belirtin ve gerekirse ardışık çok günlük blokları duyarlılık analizi olarak kullanın.

- **E1 — Çoğunlukla karşılandı.** Test satırlarının dört koşulu ve kapasite ölçeği eklenmiş. Bununla birlikte “bütün modellerin tahmininin sonlu olduğu satırlar” test tahminlerine bağlı örnek seçimine dönüşebilir. Hangi modellerin bu kesişime dahil edildiğini ve satır eksikliğinin nasıl ele alındığını belirtin; mümkünse test skorlarından bağımsız, önceden tanımlı ortak satır kümesi kullanın.

## 4. Somut öneriler

- **Ö1 — Karşılandı.** Ana iddia, iki ufukta da yönlü testin başarılı olmasına bağlanmış; ufuk başına ayrı üstünlük iddiası kurulmadığı belirtilmiş.
- **Ö2 — Kısmen karşılandı.** Non-inferiority marjı artık açık ve başarısızlık halinde raporlama tanımlı. Fakat %2 gerekçesi, geçiş satırlarının oranı ve “daha büyük genel kayıp yöntemi pratikte işe yaramaz” yargısına dayanıyor; bu, %2’nin kabul edilebilir sınır olduğunu bağımsız biçimde doğrulamıyor. Marjı karar/yargı olarak sunun ve %1 ile %3 marjlarında duyarlılık raporlayın; sonucu gördükten sonra değiştirmeyin.
- **Ö3 — Kısmen karşılandı.** Bootstrap ana yöntem, DM ikincil yapılmış. Tohum sayısı, ortak tohum çekimi ve gün bağımlılığı sınırlamaları da protokolde açıklığa kavuşturulmalı.
- **Ö4 — Karşılandı.** State Grid başarı şartı değil; LightGBM bulgusunun kapsamı daraltılmış.

ONAY: hayır