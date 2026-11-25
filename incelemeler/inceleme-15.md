## Kritik hatalar

**K1 — Rakip seçimi, karar 2.2’deki “birebir eşitlik” kuralını uygulayamıyor.** `score_validation.py`, CSV’yi `float_format="%.4f"` ile yazıyor; `select_rival` da bu kaydedilmiş değerleri sıralıyor. Gerçek nRMSE değerleri 4 ondalık basamakta aynı görünebilir veya yuvarlama sıralamayı değiştirebilir. Böylece yapay eşitlik oluşup tüm gündüz skoru ve havuz sırası yanlış rakibi belirleyebilir. **Düzeltme:** seçimi yuvarlanmamış metriklerle yapın; tam hassasiyetli sonuçları ayrı bir makine-okur biçimde saklayın ve makalede gösterilen yuvarlak değerleri yalnızca sunum için kullanın.

## Yanlış veya doğrulanamayan iddialar

**Y1 — “Bütün modeller aynı ortak satırlarda puanlanıyor” iddiası, mevcut veri sözleşmesi açısından tutarlı görünüyor.** `power_target` gündüz, aynı bölüm ve hedef gücün bilinirliği koşullarını; `common_rows` ise pencere gözlemliliğini ve geçiş etiketini uyguluyor. `transition_target` rejimi iki uçta tanımlı ve farklı olduğunda geçiş, tanımlı ve eşit olduğunda “no transition” veriyor. Gündüz tanımı da `prepare.py`’de Pcs ve ölçülen TSI ile kurulmuş. Kodda bu kısımlara ilişkin belirgin bir mantık hatası bulmadım.

**Y2 — k’nin ortak pencere gözlem koşulundan çıkarılması savunulabilir, ancak zamanlaması seçim kaygısı doğuruyor.** k gece tanımsız olduğundan onu 24 saatlik ölçüm boşluğu kontrolüne katmak gece içeren pencereleri gereksiz yere eleyecekti. Karar metni, bu açıklamanın tüm satırlardaki doğrulama skorları görüldükten sonra yazıldığını da kaydediyor. Ortak satır puanları henüz hesaplanmadan açıklanmış olması ve henüz test puanlarının açılmamış olması riski azaltıyor; fakat doğrulamada görülen skorlar bu satır tanımından bağımsız değil. **Düzeltme:** makalede bu zamanlamayı açıkça belirtin ve test için satır kuralını aynen sabitleyin.

**Y3 — Pencere SHA-256 eşitlemesi, kullanılan pencere dizilerinin aynı olduğunu destekliyor; bağımsız deney doğrulaması sağlamıyor.** Zaman indeksini nanosaniyeye eşitlemek, pandas sürümleri arasındaki temsil farkını gideriyor. `data_fingerprint` dizi adlarını, türlerini, şekillerini, baytlarını ve indeksi kapsıyor. Bu nedenle eşleşen özet, karşılaştırılan pencere içeriklerinin eşleştiğini gösterir; kodun doğru olduğunu veya kaynak verinin kendisinin doğru olduğunu tek başına kanıtlamaz.

## Eksikler

**E1 — Sonuç dosyasının kayıt bilgisi commit’i tanımlamıyor.** `results/validation_scores.csv.meta.json` içinde `git_head: null` ve `worktree: "unknown"` yazıyor. Kod ve girdi özetleri kaydedilmiş olsa da bu çıktı belirli bir commit’e bağlanamıyor; inceleme anında kod ve sonuçlar çalışma ağacında değişiklik olarak duruyor. **Düzeltme:** kodu commit’leyin, doğrulama puanlamasını o commit’te yeniden üretin ve oluşan kaydı paper-trace sürecine alın.

**E2 — Rakip seçiminin tamamlanması için gerekli puanlama ve seçim adımları henüz mevcut değil.** Bu CSV’de kombinasyonlar B1a/B1b/B2, statik topluluk ve Chronos-2 yok. `select_rival` havuz eksikse doğru şekilde hata veriyor; fakat `score_validation.py` bu modeller için henüz puan üretmiyor ve açıklamasında adı geçen `scripts/select_rival.py` dosyası mevcut değil. **Düzeltme:** eksik modelleri aynı ortak satırlarda puanlayın; ardından her ufuk için tam hassasiyetli skorlarla seçim kaydını oluşturup doğrulayın.

**E3 — Gözlem kontrolü eksik değerleri `NaN` üzerinden algılıyor; sonsuz değerleri kapsamıyor.** `window_observed` `.isna()` kullanıyor. Karar 2.1’in “sonlu” koşulu `+inf` veya `-inf` değerleri de dışlamalı. Veri yükleyicilerinin fiziksel aralık kontrolleri bunu mevcut kaynaklarda büyük ölçüde engelliyor gibi görünse de ortak satır fonksiyonu bu kuralı doğrudan garanti etmiyor. **Düzeltme:** ölçülen seriler için sonlu değer denetimi kullanın ve sonsuz değer durumunu testlere ekleyin.

## Somut öneriler

**Ö1.** Rakip sıralamasını yuvarlanmamış skorlarla yapın; eşitlikte yalnızca gerçek metrik değerleri birebir eşitse ikincil ölçüt ve havuz sırasına geçin.

**Ö2.** Eksik rakip modellerin puanlamasını ve seçim dosyasını tamamlamadan “en güçlü rakip seçildi” sonucuna geçmeyin. Seçim dosyası, havuzun tamamlandığını ve kullanılan tam hassasiyetli sonuç dosyasını kaydetsin.

**Ö3.** Pencere gözlemliliğini sonlu değer koşuluna göre tanımlayın; sonucu commit edilmiş kodla yeniden üretip metadata ve paper-trace kaydını güncelleyin.

**Ö4.** `metrics.evaluate` kullanımı ve smart persistence referansı tutarlı: referans, `k(t) × Pcs(t+h) / kapasite`; nRMSE de kapasiteye bölünmüş güçte RMSE × 100. Tohum bazında skorların yanında tohum ortalaması tahminini raporlamak karar 2.2 ile uyumlu. Erken durdurmanın doğrulama skorlarını iyimserleştirebileceği not edilmiş; bu skorların test sonucu gibi sunulmaması gerekir.

**Ö5.** Kaggle oturum kaydı 96/96 eğitimin tamamlandığını; veri kontrolü, test adımı, eğitim ve katı provenance kontrolünün sıfır çıkış koduyla bittiğini bildiriyor. GPU başına süreç havuzu ve görev başına yeni süreç düzeni kayıtta da bulunuyor. `.pvtr` uzantısı veri kopyasında kaldırılıyor. Test raporlarını makale sayısı dışında tutmak makul; ancak kod değişince eski raporun geçmeye devam ettiği kuralı, güncel kodun test edildiğine dair kanıt sayılmamalı. Bu rapor paketi için doğrulama testlerini ben yeniden çalıştırmadım.

**Ö6.** README/kararlar/paper-trace arasında açık bir protokol çelişkisi görmedim. Paper-trace, yeni doğrulama tablosunu doğru biçimde henüz üretilmiş ama rakip seçimi tamamlanmamış çıktı olarak tanımlıyor; dosyanın mevcut kayıt durumu ise commit eşlemesini tamamlamayı gerektiriyor.

ONAY: hayır