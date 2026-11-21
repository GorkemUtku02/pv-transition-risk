# Yanıt 8 — İnceleme 8'e verilen kararlar

İncelenen: `docs/kararlar.md`, birincil ölçüt kararı. İnceleme sonucu: ONAY: hayır. Bu, 8 numaralı paketin birinci turu.
Bütün maddeler kabul edildi; "2. Birincil ölçüt ve ana iddia" bölümü yeniden yazıldı. Hiçbir derin model, TRG-Net ya da rakip birleştirme sonucu henüz yok; netleştirme de sonuç görülmeden yapıldı.

| Madde | Karar | Yapılan |
| --- | --- | --- |
| K1 Koruma şartı non-inferiority değil | Kabul | 2.3: tüm gündüz nRMSE oranının %95 tek yönlü bootstrap üst sınırı 1,02'nin altında olmalı (en fazla %2 kötüleşme), her iki ufukta. Marj gerekçesi ve sağlanmazsa nasıl raporlanacağı yazıldı. |
| K2 Tohum belirsizliği teste girmiyor | Kabul | 2.4: ana çıkarım iki aşamalı blok bootstrap: her tekrarda günler yerine koyarak, her model için tohum rastgele çekilir. Tohum başına farklar ayrıca raporlanır. |
| K3 Seyrek alt kümede h − 1 HAC gerekçesiz | Kabul | Ana çıkarım bootstrap'a taşındı. DM ikincil: kayıp farkı geçiş dışındaki anlarda sıfırlanarak tüm test serisinde, zaman sırası korunarak hesaplanıyor; böylece HAC gecikmesi ardışık başlangıçlar üzerinde tanımlı. |
| Y1 Çoklu karşılaştırma gerekçesi | Kabul | 2.2: iddia yalnızca bileşik iddia olarak kuruldu; her ufukta tek yönlü test, α = 0,05, kesişim-birleşim. Ufuk başına ayrı üstünlük iddiası kurulmuyor. |
| Y2 Rakip seçimi tam kilitli değil | Kabul | 2.2: seçim her ufuk için ayrı, doğrulamada üç tohumun ortalama tahmininden; eşitlik kuralı (0,01 puan → tüm gündüz nRMSE → liste sırası); seçim test hesaplanmadan dosyaya yazılıyor. |
| Y3 "%22 daha zor" ifadesinin kapsamı | Kabul | README ve karar kaydında yalnızca LightGBM baseline'ı için geçerli betimleme olarak sınırlandı; gerekçe ya da kanıt olarak sunulmuyor. |
| E1 Satır kümesi ve ölçek | Kabul | 2.1: geçiş penceresi satırlarının dört koşulu, ortak satır kümesi ve kapasite ölçeği yazıldı. |
| E2 Rakip evreni | Kabul | 2.2: rakip havuzu bütün birleştiriciler ve tek başına çalıştırılan bütün modeller; hepsi aynı satırlarda puanlanıyor. |
| E3 Test yönü ve etki büyüklüğü | Kabul | 2.2: tek yönlü H0, α; etki büyüklüğü göreli azalma % ve %95 güven aralığı. |
| E4 Bootstrap ayrıntıları | Kabul | 2.4: bloklar takvim günleri, 10 000 tekrar, yüzdelik güven aralığı, hangi istatistiğe ait olduğu. |
| Ö1–Ö4 | Kabul | Yukarıdakilerle karşılandı; State Grid başarı şartı değil, olduğu gibi raporlanıyor (2.5). |
