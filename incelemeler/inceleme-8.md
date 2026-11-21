## 1. Kritik hatalar

- **K1 — Koruma şartı “anlamlı kötüleşme yok” diye tanımlanmış; bu yeterli bir koruma testi değil.** Anlamlı fark bulunmaması, TRG-Net’in genel gündüz performansında kabul edilebilir düzeyde kötüleşmediğini göstermez; testin gücü düşükse belirgin bir kayıp da anlamsız çıkabilir. Önceden belirlenmiş bir kötüleşme marjı (nRMSE yüzde puanı veya göreli oran) ve buna göre tek yönlü non-inferiority testi ya da güven aralığı şartı tanımlanmalı.

- **K2 — Üç tohumun tahminlerini ortalayıp DM testi uygulamak, tohum belirsizliğini teste yansıtmıyor.** Bu, üç ayrı modelin tahminlerini tek tahminmiş gibi değerlendirir; ayrıca tohumların ortalama ± standart sapmasını raporlamak bu çıkarım sorununu çözmez. Ana istatistik planında her tohumun performans farkı ayrı hesaplanmalı ve tohumlar arası değişkenlik hesaba katılmalı; gün bloklu bootstrap, model/tohum yapısını da koruyacak şekilde tanımlanmalı.

- **K3 — DM için `h−1` HAC gecikmesi, yalnızca ardışık tahmin başlangıçları için gerekçelendirilebilir; geçiş penceresi alt kümesinde bu satırlar ardışık değildir.** Geçiş örnekleri seyrek ve kümeli olabilir, dolayısıyla bu alt kümede gecikme indeksi olarak `h−1` adım kullanmak otomatik olarak doğru değildir. Gün bloklu bootstrap daha uygun ana çıkarım yöntemi olabilir; DM kullanılacaksa örneklerin zaman yapısı ve HAC gecikme seçimi ayrıca gerekçelendirilmeli. HLN düzeltmesinin temel dayanağı, özgün tahmin karşılaştırması çerçevesidir ([Harvey, Leybourne & Newbold, 1997](https://doi.org/10.1016/S0169-2070(96)00719-4)).

## 2. Yanlış veya doğrulanamayan iddialar

- **Y1 — “İki ufkun ikisinde de anlamlılık istendiği için çoklu karşılaştırma düzeltmesi gerekmez.”** Bu, yalnızca önceden tanımlı bileşik başarı iddiası “iki ufukta da üstünlük” ise kesişim-birleşim testi mantığıyla savunulabilir. Belge her ufuk için ayrı p-değeri üretiyor; ufuk başına veya başka sonuçlar için ayrı iddialar kurulacaksa genel olarak düzeltme gerekmez denemez. İddiayı yalnızca bileşik ana iddiayla sınırlandırın ve her ufukta önceden belirlenmiş yönlü test kullanın.

- **Y2 — “En güçlü rakip” seçimi kısmen tanımlı, fakat seçim ve test prosedürü tamamen kilitli değil.** DKASC doğrulamasında geçiş nRMSE’si en düşük rakip seçimi, test sonucuna göre rakip seçmekten kaçınır. Ancak eşitlik bozma kuralı, testte uygulanacak tam karşılaştırma yönü ve doğrulama seçiminde tohumların nasıl birleştirileceği yazılmamış. Bunları önceden kaydedin. Bu bir literatür iddiası olmadığından DOI doğrulaması gerekmiyor.

- **Y3 — README’deki “yaklaşık %22 daha zor” cümlesi, geçiş penceresi ile geçiş olmayan pencerenin LightGBM nRMSE oranını anlatıyor.** Bu, geçiş pencerelerinin genel olarak veya başka modellerde daha zor olduğunu kanıtlamaz. İfade mevcut tabloda verilen baseline karşılaştırması olarak açıkça sınırlandırılmalı; birincil ölçüt seçiminin gerekçesi ya da TRG-Net’in beklenen kazanımına kanıt gibi sunulmamalı.

## 3. Eksikler

- **E1 — Test popülasyonu ve geçerli örnekler:** Geçiş penceresinin hangi satırları kapsadığı (başlangıç rejimi, hedef rejimi ve gündüz koşulu), test örneklerinin gün sınırında nasıl ele alındığı ve nRMSE’nin hangi kapasite ölçeğiyle hesaplandığı birincil ölçütte açık yazılmalı. README bu ayrıntıların bir kısmını veriyor, fakat karar kaydında ana ölçütün yanında görünmüyor.

- **E2 — Ana iddianın karşılaştırma evreni:** Rakip listesi verilmiş; fakat “tek başına en iyi uzman model”in üç uzman arasından hangi doğrulama ölçütüyle seçileceği ve rakiplerin tümünün aynı tahmin satırlarında değerlendirilip değerlendirilmeyeceği belirtilmemiş.

- **E3 — Anlamlılık eşiği ve yön:** “p < 0,05” yazıyor ama testin tek/çift yönlü olduğu ve sıfır hipotezinin hangi yönde kurulduğu yazılmamış. Üstünlük iddiası için yönlü hipotez ve etki büyüklüğü/güven aralığı önceden tanımlanmalı.

- **E4 — Gün bloklu bootstrap ayrıntıları:** Blokların nasıl kurulacağı, kaç tekrar kullanılacağı, blokların gün içi seri bağımlılığını nasıl koruyacağı ve güven aralığının hangi istatistiğe ait olacağı belirtilmemiş.

## 4. Somut öneriler

- **Ö1 — Birincil iddiayı koşullu ve kesin yazın:** “DKASC testinde, DKASC doğrulamasında geçiş nRMSE’si en düşük bulunan önceden listeli rakibe karşı, aynı test örneklerinde TRG-Net’in geçiş nRMSE’si 1 saat ve 4 saat ufuklarının her ikisinde de daha düşüktür; bileşik iddia ancak iki ufukta da yönlü test eşiği sağlanırsa desteklenir.” Eşitlik bozma ve doğrulama tohum birleştirme kuralını da ekleyin.

- **Ö2 — Koruma şartını non-inferiority olarak yeniden kurun:** Tüm gündüz nRMSE’sinde TRG-Net eksi rakip farkı için önceden belirlenmiş kabul edilebilir kötüleşme marjı belirleyin. Her iki ufukta da üst güven sınırı bu marjın altında kalmalı. Marj belirlemek için gerekçe verilemiyorsa, sonucu “koruma şartı sağlandı” diye değil, yalnızca tahmin ve güven aralığı olarak raporlayın.

- **Ö3 — İstatistik planını yeniden yazın:** Geçiş alt kümesi için ana çıkarımı gün bloklu bootstrap’a dayandırın; DM/HLN’yi ikincil duyarlılık analizi olarak bırakın veya seyrek alt kümede HAC’ı nasıl uyguladığınızı gerekçelendirin. Üç tohumu bağımsız test örnekleri gibi birleştirmeyin; tohumlar arası değişkenliği çıkarımda hesaba katın.

- **Ö4 — State Grid’de geçişlerin zor görünmemesi birincil ölçütü geçersiz kılmaz; iddia kapsamını daraltır.** Proje sahibi kararına göre ana iddia DKASC’de sınanıyor, State Grid ise genellenebilirlik kontrolü. Ancak mevcut baseline’lar, geçişlerin her veri setinde daha zor olduğu veya önerilen gate’in her yerde fayda sağlayacağı iddiasını desteklemiyor. State Grid’i önceden belirlenmiş ana başarı şartı yapmayın; sonuçları her istasyon ve ufuk için olduğu gibi raporlayın. Daha sağlam alternatif, makalenin ana iddiasını **DKASC’de geçiş alt kümesinde performans artışı ve tüm gündüzde non-inferiority** olarak önceden kaydetmektir.

**ONAY: hayır**