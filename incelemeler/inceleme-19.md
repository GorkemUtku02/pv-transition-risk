## 1. Kritik hatalar

**K1 — Holm’a verilen “p” değerleri geçerli p-değerleri değil.** `superiority()` içindeki `p`, bootstrap tekrarlarında farkın sıfır veya üstünde çıkma oranı. Bu, sıfır hipotezi altında kalibre edilmiş bir p-değeri değil; eşit tahminlerde bile `p=1` çıkması bunu gösteriyor. Bu oranla `holm()` uygulamak, karar 9’daki bileşen karşılaştırmalarının düzeltilmiş p-değerlerini ve bunlara dayalı çıkarımı savunulamaz kılar. Üst güven sınırına dayalı ana karar kuralı bundan ayrı; bu kusur onu tek başına geçersiz kılmaz. Holm’dan önce her karşılaştırma için geçerli bootstrap test p-değerleri hesaplanmalı; mevcut oran kullanılacaksa “p-değeri” ve “Holm düzeltmeli p” olarak raporlanmamalı. Değişiklikten önce test bölümü açılmamalı.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — Chronos-2 API kullanımı doğrulandı.** Resmî API, her girdide `target`, geçmiş eş değişkenleri ve bunlarla aynı adlı gelecekte bilinen eş değişkenleri kabul ediyor; `predict()` tahmin dağılımlarını kantiller halinde veriyor. Kodun `pcs` değişkenini hem geçmişte hem gelecekte vermesi ve 0,5 kantilini kullanması bu API ile uyumlu. [Chronos-2 resmî pipeline API’si](https://github.com/amazon-science/chronos-forecasting/blob/main/src/chronos/chronos2/pipeline.py)

**Y2 — Gelecek açık-gök zarfında sızıntı bulmadım.** `pvtr/clearsky.py` her günün zarfını yalnızca önceki 30 günden kuruyor; `run_chronos.py` de tahmin anından sonraki zarf değerlerini eş değişken olarak veriyor. Bu, karar 8’deki “t anında bilinir” varsayımını destekliyor. Pencere uzunluğu ve hedef ufukları ortak; ancak Chronos-2’ye ham ölçümlerin yanında açık-gök zarfı verilirken diğer derin modellerde `k`, gündüz bayrağı, takvim kodlamaları ve eksik güç bayrağı da var. Bu bilgi farkı gizlenmemeli; Chronos-2’yi ortak pencere/ölçümler üzerinde farklı özellik gösterimine sahip zero-shot kıyas olarak tanımlayın. Resmî API girdilerin biçimini doğruluyor, bu özellik farkının performansa etkisini doğrulamıyor.

**Y3 — No-BCE gözlemi doğrulama sonucudur, gözetimin genel etkisini kanıtlamaz.** Verilen örnekler iki çiftte ve farklı ufuklarda yön değiştiğini gösteriyor. Bu nedenle makalede üç çiftin ve iki ufkun tamamı, sayısal doğrulama sonuçlarıyla betimsel/keşifsel sunulmalı; “BCE yalnızca üç dallı modelde faydalıdır” gibi genelleyici bir iddia kurulmamalı. Testte gözetim katkısı, karar 9’daki seçilmiş üç dallı sürüm ile eşlenik no-BCE kontrolünün karşılaştırmasıyla değerlendirilmelidir; bunun diğer mimari çiftlere genellenemeyeceği belirtilmeli.

## 3. Eksikler

**E1 — README test sayısı eski.** README 107 test diyor; istek 19 toplamı 122 olarak bildiriyor. Yeni testler ve oturum test kaydıyla tutarlı olması için sayı güncellenmeli.

**E2 — Paper-trace’te seçim adımının açıklaması yanıltıcı.** `select_rivals.py` doğrulama puanlarından seçim yapıyor; test bölümünü açmıyor. `docs/paper-trace.md` satırındaki “(DKASC validation; opens the test split)” ifadesi, testin bu betikte açıldığı izlenimini veriyor. Teste geçişi açıklayan ayrı puanlama adımına bağlanmalı.

**E3 — Karar 9 ve `pvtr/stats.py` arasındaki yorum farkı açıklanmalı.** Güven sınırına göre reddetme ile bootstrap tekrarlarında pozitif fark oranı aynı çıkarım ölçüsü değil. Holm maddesi bu farkı özellikle kritik kılıyor (K1). Puanlama betiği henüz eklenmediğinden, seçim dosyalarını yeniden kurup doğrulama ve test skorlarını karşılaştırma güvencesini bu turda denetleyemedim.

## 4. Somut öneriler

**Ö1.** Holm uygulanacak her bileşen karşılaştırması için sıfır hipotezi altında geçerli tek yönlü p-değeri üretin; alternatif olarak bootstrap oranını yalnızca betimsel “farkın pozitif olduğu tekrar payı” diye adlandırın ve Holm’dan çıkarın. Karar 9’a tanımını, ana çıkarım kuralından ayrı biçimde ekleyin.

**Ö2.** BCE katkısını üç dal çifti × iki ufuk tablosunda, bütün sonuçları göstererek raporlayın. Doğrulama bulgusunu keşifsel olarak etiketleyin; testte yalnızca seçilmiş sürümün no-BCE kontrolüyle kıyasından çıkarım yapın.

**Ö3.** README’deki test sayısını güncelleyin. Paper-trace’te rakip seçiminin doğrulama üzerinde kaldığını, test puanlamasının daha sonraki ayrı adım olduğunu açıkça yazın.

**Ö4.** Chronos-2 için ortak pencere/ölçüm bilgisini ve modele özgü özellik setini yöntem bölümünde belirtin. Gerçek Hugging Face ağırlıklarıyla Kaggle çalışması henüz yapılmadığından, model indirme ve gerçek ağırlıklarla `predict()` akışı henüz doğrulanmış sayılmıyor; 5. oturumdan sonra kayıtları inceleyin.

**Ö5.** K1’in kapanışını kabul ediyorum: `training_parts()` sınıflandırıcıyı eğitim günlerinin ilk %90’ında eğitip son %10’unda erken durduruyor; böylece doğrulama/test etiketleri bu olasılıkları etkilemiyor. İnceleme 18’in K1 ve rampa/uyarlama maddeleri kapanmış; 4. Kaggle oturumunda 18/18 koşu tamamlanıp sıkı kontrolden geçmiş ve sürüm seçimi karar 6 kuralıyla uyumlu. Yalnızca K1 istatistik sorunu çözülmeden test çıkarımını onaylayamam.

ONAY: hayır