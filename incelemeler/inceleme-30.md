## Kritik hatalar

- **K1 — Hâlâ ana testte çalıştırmaya hazır değil.** Prova sırasında tahminler, `val_predictions.npz` ve doğrulama satırlarına yönlendirilmiş; ayrıca tablo karşılaştırması atlanmış. Bu, test tahminlerinin `score_test_split.py` ile aynı kurulduğunu kanıtlamıyor. Üstelik `model_confidence_set.py` her model için nokta kaybını `test_scores.csv` ile doğruluyor ama T1’deki model listesinin eksiksiz ve birebir olduğunu doğrulamıyor. Test bölümünde çalıştırmadan önce, tahminleri gerçekten aynı test yordamlarıyla kuran ve küme-model kümesini T1 − Oracle ile karşılaştıran bir kontrol eklenmeli; ardından doğrulama provası bu kontrollerle yeniden yapılmalı.

- **K2 — Betik 29 tahmin ediciyi ürettiğini kontrol etmiyor.** Koddaki `fc` listesi bileşen modelleri, TRG-Net varyantlarını, Chronos-2’yi, eşit ağırlıklı çiftleri, persistence yöntemlerini, LightGBM’yi ve birleştiricileri ayrı ayrı kuruyor; fakat `len(fc) == 29` veya `set(fc) == T1 − {Oracle}` doğrulaması yok. Nokta kayıplarının eşleşmesi tek başına yeterli değil: eksik bir model ya da beklenmedik ekstra model testte hata üretebilir. Sabit bir model-listesi kontrolü eklenmeli.

- **K3 — Sonuç anında yazarın deney durumuna göre karar verilmeli.** Kullanıcı talebindeki bilgiye göre MCS henüz doğrulama provası aşamasında. Test tahminlerini açan çalıştırma, ancak K1 ve K2 kontrolleri geçtikten ve önceden sabitlenmiş analiz olarak temiz çalıştırma kaydı oluşturulduktan sonra yapılmalı. MCS kararının test sonuçlarından sonra yazıldığı açıkça kayda geçirilmiş; bu nedenle analiz keşifsel olarak sunulmalı ve önceden belirlenmiş doğrulayıcı sonuç gibi tanıtılmamalı.

## Yanlış veya doğrulanamayan iddialar

- **Y1 — Hansen–Lunde–Nason atfı doğrulandı.** “The Model Confidence Set”, Hansen, Lunde ve Nason, *Econometrica* 79(2), 453–497 (2011), DOI `10.3982/ECTA5771`; DOI ve bibliyografik bilgiler doğrulanıyor. *Econometrica* SCImago’da Q1. [Makalenin DOI kaydı](https://doi.org/10.3982/ECTA5771), [SCImago dergi kaydı](https://www.scimagojr.com/journalsearch.php?clean=0&q=19482&tip=sid).

- **Y2 — “α = 0,10, Hansen ve diğerlerinin önerdiği düzey” ifadesi doğrulanmadı.** Makalenin bulunması MCS yöntemine atfı doğrular, ancak bu özel α düzeyinin yazarların önerisi olduğunu doğrulamaz. Dergi Q1 olsa da ifade bu haliyle temelsiz. “Bu çalışmada keşifsel analiz için α = 0,10 seçildi” diye değiştirin veya makalede açıkça önerildiğini gösteren sayfa/bölüm ekleyin.

## Eksikler

- **E1 — Bootstrap ve T_max hesabı koşullu olarak tutarlı görünüyor, ancak makale karşılığı satır düzeyinde doğrulanmadı.** Kod, yaşayan modellerin kayıplarını takım ortalamasından merkezliyor; bootstrap farklarının varyansını merkezlenmiş örneklerden hesaplıyor; en büyük öğrencilendirilmiş farkı çıkarıyor ve her modelin MCS p-değerini çıkarılmasına kadarki en büyük test p’si olarak veriyor. Bu, karar metnindeki T_max tarifine uyuyor. Ancak burada gözlenen kayıpların model düzeyinde (per-seed nRMSE ortalaması) olması ve tek aşamalı gün/seed bootstrap’ı, Hansen–Lunde–Nason’un zaman indeksli kayıp serileri üzerindeki standart kurulumunun doğrudan aynısı değil; proje kararıyla seçilmiş keşifsel bir uyarlama. Makalede “HLN yöntemi aynen uygulandı” değil, “T_max eleme yapısı kullanıldı; belirsizlik karar 9’un gün/seed bootstrap’ıyla hesaplandı” denmeli.

- **E2 — Eşleştirilmiş seed sırası yalnızca aynı eğitim seed’lerinin karşılaştırıldığı modeller için savunulabilir.** Kod bütün modeller için aynı seed indeksini örnekliyor. Bu, aynı seed’lerin ortak rastgelelik/başlatma düzeniyle eşleştiği varsayımına dayanır; seedsiz modeller ise tek tahminini her indekste tekrarlar. Bunun tüm modeller arasında doğal bir eşleşme olduğu gösterilmemiş. Aynı günlerin kullanılması eşleştirilmiş karşılaştırma için makul; seed eşleştirmesinin etkisi ve seedsiz modellerin tekrarlanması sınırlılık olarak belirtilmeli veya seed indeksleri bağımsız örneklenen bir duyarlılık hesabı sunulmalı.

- **E3 — nRMSE’nin bootstrap içindeki yeniden hesaplanması ve nokta değerinin tablo ortalamasıyla eşleşmesi mantıken tutarlı.** `replicates` her seed için toplam SSE ve payda üzerinden nRMSE hesaplıyor, sonra seed başına nRMSE’leri ortalıyor; bootstrap örneklerinde de aynı seçilen seed indeksi bütün modellere uygulanıyor. Bu yüzden loss, karar 14’teki “seed başına nRMSE ortalaması” tanımıyla örtüşüyor. Yine de prosedür, günlük kayıplara standart MCS uygulaması değil: nRMSE doğrusal olmayan bir toplam ölçüt olduğu için MCS’nin hedefi “ortalama günlük kayıp” değil, bu özel bootstrap altında ortalama nRMSE’dir. Sonuçlar bu kapsamla adlandırılmalı.

- **E4 — Sunuş çerçevesi değişikliği kabul edilebilir, şeffaflık koşuluyla.** Test edilmiş tüm modelleri karşılaştırmanın merkezine almak, TRG-Net’in önceden planlanan ve olumsuz sonuçlanan testini silmeden raporlamak dürüst raporlamayla uyumludur. Metin, araştırma sorusu/çerçevesinin test sonuçları görüldükten sonra değiştirildiğini açıkça açıklamalı; önceki planı, TRG-Net testlerini ve sonuçlarını korumalı; MCS’yi keşifsel diye işaretlemeli. Yeni açılış, bütün modeller arasında önceden belirlenmiş bir üstünlük iddiası varmış izlenimi vermemeli.

## Somut öneriler

- **Ö1 — Test çalıştırmasından önce** model adları kümesini T1’deki bütün tahmin ediciler eksi Oracle ile tam eşitlik kontrolüne bağlayın; sayı kontrolünü tek başına yeterli saymayın. Eksik veya fazla modelde durdurun.
- **Ö2 — Prova kapsamını tamamlayın.** MCS betiğini doğrulama verisine yönlendiren test düzeninde, ana skor betiğiyle aynı model kurulumunu, gate kontrollerini ve skor tablosu karşılaştırmasını çalıştırın. İstenen doğrulama eşitliklerini kodda etkin kontrol haline getirin.
- **Ö3 — Makale yöntemini hassas tarif edin.** Gün/3 günlük blok bootstrap’ı, ortak gün ve seed indeksleri, tek tahminli modellerin tekrarı, loss’un seed başına nRMSE ortalaması ve bunun keşifsel/uyarlanmış bir MCS uygulaması olduğunu belirtin.
- **Ö4 — Karar 14’teki “Hansen ve diğerlerinin önerdiği düzey” gerekçesini kaldırın veya sayfa/bölümle belgeleyin.** Şimdilik α = 0,10’ı çalışmanın analiz tercihi olarak yazın.
- **Ö5 — Sonuç çerçevesinde zamanlamayı görünür kılın.** Değişikliğin test sonuçları görüldükten sonra yapıldığını, planlı TRG-Net testlerinin korunduğunu ve MCS’nin keşifsel olduğunu giriş/yöntem veya sonuç notunda açıkça söyleyin.

ONAY: hayır