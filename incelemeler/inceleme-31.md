## Kritik hatalar

K1. **Kaynak denetimi tamamlanmamış.** [Kaynak denetimi notu](docs/kaynak-denetimi.md) ilgili çalışmalar bölümündeki her kaynak için Q1/Q2 kontrolünün henüz bitmediğini söylüyor. Bu, “atıf yapılan tüm kaynaklar Q1 veya Q2 olmalı” kuralını doğrulamayı engelliyor. Gönderimden önce ilgili çalışmalardaki her kaynak için DOI, dergi ve SCImago çeyreklik bilgisini doğrulayın; kontrol edilmeyen kaynakları kullanmayın.

## Yanlış veya doğrulanamayan iddialar

Y1. **MCS duyarlılık cümleleri:** “DLinear joins at 4 h” üç günlük blok duyarlılığı için doğru; “DLinear, B1a and B1b join at 4 h” bağımsız tohum indeksleri duyarlılığı için doğru. Ana günlük blok-bootstrap sonucunda bu modeller küme dışında kalıyor. Bu ayrım hem [sonuçlarda](paper/sections/results.tex) hem [README’de](README.md) doğru aktarılmış.

Y2. **MCS’nin kaynak ve yayın bilgisi:** Hansen, Lunde ve Nason’ın *The Model Confidence Set* makalesi 2011’de *Econometrica*’da yayımlanmıştır; DOI **10.3982/ECTA5771** açılıyor. SCImago listesi dergiyi Q1 gösteriyor. [Yayıncı kaydı](https://onlinelibrary.wiley.com/doi/10.3982/ECTA5771), [SCImago sıralaması](https://www.scimagojr.com/journalrank.php?category=2002). Metin, uygulamanın makaledeki yöntemin birebir tekrarı değil, uyarlaması olduğunu açıkça belirtiyor.

## Eksikler

E1. Çerçevenin test sonuçları görüldükten sonra değiştiği ve tüm modeller arasında önceden belirlenmiş bir üstünlük iddiası olmadığı, [protokolde](paper/sections/protocol.tex) ve [girişte](paper/sections/introduction.tex) açıklanıyor. Planlanan TRG-Net testi de sonuçlarda ayrı raporlanmış. Bu konuda yanıltıcı bir önceden belirleme izlenimi görmedim.

E2. MCS sayıları JSON ile uyumlu: ana analizde 1 ve 4 saatte 20 model; üç günlük bloklarda 20 ve 21; bağımsız tohum indekslerinde 20 ve 23. README’deki ana sonuç tablosu da [üretilmiş sonuç tablosuyla](results/paper/tables.md) uyumlu.

E3. “İlk on sekiz yaklaşık yarım yüzde puan içinde” ifadesi T1 ile uyumlu: en iyi değer 11,15, on sekizinci değer 11,66; fark yaklaşık 0,51 puan. En düşük nokta değerlerinin uzman birleşimlerinden geldiği, ardından Mamba ve TCN-BiLSTM’in yer aldığı iddiası da T1 ile tutarlı.

## Somut öneriler

Ö1. Kaynak denetimini tamamlayın; doğrulanmamış veya Q1/Q2 koşulunu karşılamayan ilgili çalışma kaynaklarını gönderim metninden çıkarın. MCS bulguları, yeni çerçeve ve README’nin ana sonuçları açısından belirgin bir tutarsızlık bulmadım.

ONAY: hayır