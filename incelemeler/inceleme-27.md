## Kritik hatalar

**K1 — Kaynak kuralları karşılanmıyor.** `related.tex` içindeki mimari tanıtımında Mamba ve Chronos-2’ye arXiv ön baskılarıyla atıf yapılmış. Proje kuralları ilgili çalışmalar bölümünde arXiv’i yasaklıyor ve atıf yapılan tüm kaynakların Q1/Q2 dergilerden olmasını istiyor. Mamba kaydı arXiv ön baskısıdır ([DOI: 10.48550/arXiv.2312.00752](https://doi.org/10.48550/arXiv.2312.00752)); Chronos-2 kaydı da teknik rapor/ön baskı olarak listeleniyor ([DOI: 10.48550/arXiv.2510.15821](https://doi.org/10.48550/arXiv.2510.15821)). Karar 3’teki mimari makalesi istisnası, bu açık proje kurallarıyla çelişiyor; karar kaydı bu çelişkiyi kendiliğinden ortadan kaldırmıyor. **Düzeltme:** bu atıfları ilgili çalışmalar bölümünden çıkarın; Q1/Q2 şartını da uygulayacaksanız kaynakçada tutmak için proje sahibiyle kuralı açıkça uzlaştırın.

## Yanlış veya doğrulanamayan iddialar

**Y1 — “xLSTM+Mamba ile Mamba 1 saatte başa baştı” ifadesi yuvarlamaya dayanıyor.** T8’in ham değerlerinde ortalama 11.27996, Mamba 11.27871; hibrit yaklaşık 0,00125 yüzde puanı daha kötü. İki değer tabloda 11,28’e yuvarlandığı için eşit görünüyor. Bu küçük fark sonucu değiştirmiyor, ancak metindeki “level” kesin eşitlik izlenimi verebilir. **Düzeltme:** “rounded values were equal” ya da “virtually tied, with a 0.001-point higher error” deyin.

**Y2 — Karar 3’ün Y3’e yanıtı proje kuralları açısından yeterli değil.** Karar 3 modelin orijinal yayınına atıf istisnası tanımlıyor; mevcut inceleme kuralları ise arXiv’i ilgili çalışmalardan çıkarıyor ve tüm kaynaklar için Q1/Q2 şartı koyuyor. Üstelik atıflar `related.tex` içindeki “Related work” bölümünde duruyor. **Düzeltme:** bu atıfları bölümden kaldırın; Q1/Q2 kaynak kuralıyla istisna arasındaki çelişkiyi gönderimden önce çözün.

## Eksikler

**E1 — Test puanlama zamanlaması hâlâ kısa ifadelerde fazla geniş anlatılıyor.** 6.4 ve protokol, ikili karşılaştırmaların T1 nokta değerleri görüldükten sonra tanımlandığını, 24’lük ailenin hesaplamadan önce sabitlendiğini ve tüm karşılaştırmaların raporlandığını dürüstçe açıklıyor. Fakat özette ve sonuçta “test scores were computed once” ifadesi, sonradan yapılan keşifsel analizleri de kapsıyormuş gibi okunabilir. **Düzeltme:** bunun ana test puanlama çalıştırması olduğunu belirtin; keşifsel test analizlerinin daha sonra yapıldığını aynı yakınlıkta söyleyin.

**E2 — Gönderim öncesi beyanlar tamamlanmamış.** Yazar bilgileri, CRediT rolleri, fon beyanı ve depo erişimi hâlâ bekliyor. Yaklaşık 340 kelimelik özet de hedef dergiye göre kısaltılmalı. Bunlar analitik bulgular değil, fakat gönderim dosyasını tamamlamak için gerekli.

## Somut öneriler

**Ö1 — T8 ile 6.4’ün sayısal iddiaları genel olarak tutarlı.** Tabloda 24 karşılaştırma var; `PairwiseN`/`PairwiseSig` anlatımıyla uyumlu. Holm sonrası ve üst sınır ölçütlerini birlikte sağlayan tek karşılaştırma, 1 saatte Mamba+TimeXer ortalamasının TimeXer’e karşılaştırması; TimeXer daha zayıf bileşen. xLSTM+TimeXer ortalamasının 1 saatte her iki bileşene karşı üst sınırı sıfırın altında, ancak Holm ölçütünü geçmiyor. Hiçbir hibrit iki bileşenini birden anlamlı biçimde geçmiyor; hiçbir iki dallı TRG-Net de bileşenlerinden herhangi birini geçmiyor.

**Ö2 — Zamanlama ve keşifsel etiket yeterince şeffaf.** 6.4 ve protokol 5.6, analizin test sonuçları ve T1 nokta değerleri görüldükten sonra eklendiğini, ailenin çıkarım hesaplanmadan önce sabitlendiğini ve tüm testlerin raporlandığını söylüyor. Bu açıklama karar 11 ekiyle uyumlu.

**Ö3 — K2 ve Y2 düzeltmeleri yeterli.** Ana metin, TRG-Net’in iki istasyonda daha düşük, birinde daha yüksek nokta hatası verdiğini ve karşılaştırmaların betimsel olduğunu belirtiyor. Transfer üstünlüğü iddiası artık genellenmiyor. K2’nin esas açıklaması protokolde var; yalnızca özetteki “once” ifadesini ana puanlama çalıştırmasıyla sınırlayın.

**Ö4 — Y3 itirazı geçerli.** Karar 3’teki istisna bu incelemenin açık kaynak koşullarını karşılamıyor. Bu nedenle ilgili çalışmalar bölümündeki iki arXiv atfı gönderimden önce çözülmesi gereken bir uyumsuzluk.

**Ö5 — Hedef dergiye gönderim öncesi diğer bekleyen işler:** beyanları ve erişilebilir depoyu tamamlayın, özet uzunluğunu dergi sınırına uyarlayın ve arXiv atıflarının kural uyumunu karara bağlayın. Bu incelemede sızıntı veya T8’in ana metinle sayısal çelişkisi bulmadım.

ONAY: hayır