## 1. Kritik hatalar

**K1 — C ve C-ramp’in doğrulama girdileri OOF değil.** `classifier_probability()` içindeki `models._fit()` LightGBM sınıflandırıcısını eğitim bölümünde eğitiyor, ama ağaç sayısını **bütün doğrulama etiketleriyle erken durdurma** yoluyla seçiyor. Sonra bu olasılıklar aynı doğrulama satırlarında C/C-ramp birleştirmelerine girdi oluyor. Birleştiricinin kendisi beş katlı olsa da, girdideki sınıflandırıcı doğrulama hedeflerini zaten kullanmış durumda. Bu, C/C-ramp’in OOF skorlarını ve rakip seçimini iyimserleştirebilir; karar 7’deki kat dışı doğrulama güvencesini bozar. Düzeltme: doğrulama katı dışarıda tutularak sınıflandırıcı/erken durdurma da kat içinde yeniden kurulmalı; ya da eğitim içinde belirlenen sabit ağaç sayısı kullanılmalı. Test için tüm doğrulama ile ayarlama yapılabilir, fakat doğrulama OOF puanlaması için yapılamaz. İlgili kod: [combiners.py](C:/Users/gutku_zfmr6br/Desktop/pv-transition-risk/pvtr/combiners.py), [models.py](C:/Users/gutku_zfmr6br/Desktop/pv-transition-risk/pvtr/models.py).

**K2 — Teste erişim betik düzeyinde engellenmiyor.** `check_selection()` yalnızca dosyanın varlığını, provenance kaydını, “validation” ifadesini ve `rival` altında iki ufkun adlandırılmasını kontrol ediyor. `train_models.py`/`runner.py` ise eğitim sırasında test tahminlerini zaten üretiyor; koruma yalnızca `load_test_forecasts()` üzerinden okuyan kod için geçerli. Depoda başka bir `np.load(test_forecasts...)` yolu bulmadım, ayrıca mevcut pakette `rival.json` yok. Dolayısıyla bu pakette testin açıldığına dair kanıt yok; fakat kapı yanlışlıkla yanlış seçim dosyasıyla aşılabilir ve dosyalar doğrudan okunabilir. Bunu erişim denetimi diye sunmayın; makaledeki mevcut “prosedürel koruma, erişim denetimi değil” açıklaması yerinde.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — “B1a, Iqbal’in 15 dakikalık rampası” ifadesi bu çözünürlükte aynı fiziksel süreyi anlatmıyor.** Kod `P(t)-P(t-3)` kullanıyor. Örnekleme 15 dakika olduğundan bu 45 dakikalık rampadır; Iqbal makalesinin özeti ve tam metni 5 dakikalık örneklemede 15 dakikalık rampayı tarif ediyor. Adım sayısını korumak, formülün yapısını aktarır ama süreyi korumaz. Bu uyarlama açıkça karar olarak kaydedilmiş; savunulabilir, ancak makalede “Iqbal’in 15 dakikalık rampası” diye aynen adlandırılmamalı. “Üç örnek aralıklı, başlangıçta biten güç değişimi” denmeli ve 45 dakika olduğu yazılmalı. Makalenin DOI’si açılıyor; yazarlar, başlık ve dergi bilgisi yayıncı sayfasıyla eşleşiyor. Dergi SCImago 2025’te Q2 görünüyor. [Makale](https://doi.org/10.32604/cmes.2026.087379), [SCImago dergi kaydı](https://www.scimagojr.com/journalsearch.php?q=28642&tip=sid).

**Y2 — Açık gök zarfı ve difüz oranı uyarlamaları gerekçelendirilebilir; teklif tanımıyla birebir aynı değiller.** Karar 7’de hedef anın güneş yüksekliği/açık gök ışınımı yerine açık gök güç zarfı ve saat kodlaması kullanılıyor. DHI olmayan State Grid’de difüz oranı çıkarılıyor. Bunlar mevcut ölçüm ve veri kullanılabilirliğiyle uyumlu, test bilgisi gerektirmeyen uyarlamalar. Teklif sadakatini “aynen uygulandı” olarak değil, “girdiler veri çözünürlüğüne/veri mevcudiyetine göre uyarlandı” olarak anlatın.

**Y3 — Önceki turların maddeleri belge düzeyinde kapatılmış görünüyor.** Karar 4’ün doğrulama sonuçları görüldükten sonra yeniden tanımlanan keşifsel analiz olduğunun makalede açıklanması eklenmiş. Karar 6’da seçim havuzu, eşitlik kuralı, testte yalnızca seçilen sürüm için ana test ve diğer sürümlerin keşifsel sunumu netleştirilmiş. Bu, inceleme 16 ve 17’deki açık maddeleri kapatıyor; ancak bu paketin kod incelemesinde C/C-ramp OOF kusuru ayrıca bulundu.

**Y4 — Karar 7’nin “C sınıflandırıcısı doğrulamada erken durur” tanımıyla kod uyumlu ama OOF amacıyla uyumsuz.** Teklifteki stacking/fallback yaklaşımı C için ayrı sınıflandırıcı ve regresyon birleşimini destekliyor. Kodun erken durdurma kullanması kayıtlı karara uyuyor; sorun bunun doğrulama OOF tahminlerini üretirken bütün doğrulama hedeflerine bakması. Kaynak olarak Iqbal’ın “gelecek rampası” tanımı doğrulanıyor; B1b ve C’nin bu makaledeki bir yöntemin aynısı olduğu iddiası doğrulanmıyor. [Iqbal ve ark.](https://doi.org/10.32604/cmes.2026.087379).

## 3. Eksikler

**E1 — B2’nin 4/5 doğrulama satırında öğrenilmesi tek başına haksızlık değil.** Bu, kat dışı tahmin üretmenin beklenen bedeli: her doğrulama satırının puanı, o satırı görmeyen birleştiriciden geliyor. Uzmanlar eğitim bölümünün tamamında eğitilmiş donmuş tahminciler; B2’nin doğrulama katlarının 4/5’inde öğrenmesi farklı bir öğrenme aşaması. Makalede B2’nin meta-öğrenmesinin doğrulamada yapıldığını ve skorun OOF olduğunu açıkça yazın. Ancak bütün doğrulama satırları B2’nin erken durdurma girdisine girerse, bu adalet açıklaması K1’i çözmez.

**E2 — Kod ve belge tutarlılığı K1 nedeniyle henüz sağlanmıyor.** `docs/kararlar.md` C sınıflandırıcılarını eğitimde, doğrulama erken durdurmasıyla öğrenilmiş tanımlıyor; `combiners.py` bunu yapıyor. Fakat aynı sınıflandırıcı olasılıkları doğrulama OOF puanlamasına taşındığı için `paper-trace.md`’deki “out-of-fold on validation” ifadesi gerçekte tüm yönteme uygulanmıyor. OOF sınıflandırıcıları düzeltildikten sonra tekrar üretilmeli.

**E3 — Sürüm → karşılaştırılan model → test sırası kodda kurulmuş; λ adımı da doğru sırada.** `select_version.py` λ kaydını sıkı kontrolden geçiriyor; `select_rivals.py` sürüm kaydını ve üç skor dosyasını sıkı kontrolden geçirip havuz eksikse duruyor. `rival.json`’daki `rival` anahtarları `check_selection()`’ın beklediği `1h` ve `4h` ile uyumlu; ayrıca karşılaştırılan modeli `comparator` altında kaydediyor. Ancak Chronos-2 skor dosyası henüz olmadığı için rakip seçimi çalışamaz ve test kapısı henüz açılmamış durumda. Sonraki işlemde dosyanın gerçek seçim kurallarını da kod tarafında doğrulamak gerekir; mevcut kontrol bunu yapmıyor.

**E4 — B1b F1 eşiği yalnızca öğrenme satırlarında seçiliyor.** `cross_fit()` her kat için eşik ve uzman seçimini diğer dört doğrulama bloğunda öğreniyor; eşitlikte yüksek eşiği seçen `metrics.best_threshold()` fonksiyonu burada önemli değil, çünkü eşitlik kuralı yalnızca eşik seçiminin sonucu. Bu kısım karar 7’ye uygun. B1b lojistik kapısı eğitim bölümünde eğitiliyor ve karar anında ölçülebilen hedef saat, zarf, geçmiş ölçümler ve DKASC’de DHI’yi kullanıyor.

**E5 — 15 dakikada C ve C-ramp’in B2 ile aynı olması kodla uyumlu.** `risk=False` olduğunda ek olasılık girdisi `None`; `fit` ve `predict` bu nedenle yalnızca B2 girdilerini kullanıyor.

**E6 — Bu pakette kod değişiklikleri commit edilmemiş.** `git status` inceleme-17 dosyasındaki değişiklik ve inceleme-18 taslağını gösteriyor. 3. oturum/λ kaydının önceki commit’te olması ve mevcut anlatım birbiriyle uyumlu; ancak 17. paketin skorları henüz bu commit edilmemiş kodla yeniden üretilecek olarak belirtilmiş. Çalışan iki dallı eğitimlerin sonuçları bu pakette olmadığından sürüm seçimi ve sonuçları hakkında hüküm verilemiyor.

## 4. Somut öneriler

**Ö1.** C ve C-ramp için doğrulama katı dışarıda tutan iç içe eğitim/erken durdurma uygulayın; yoksa OOF doğrulama iddiasını kaldırın ve bu skorlarla rakip seçmeyin.

**Ö2.** B1a’yı makalede 45 dakikalık, üç örnek aralıklı rampa olarak tanımlayın. Iqbal ile karşılaştırmayı algoritmik fikre (rampa kapısı) sınırlayın.

**Ö3.** “Doğrulamada öğrenme” açıklamasında uzman tahminlerinin donmuş olduğunu; ağırlık, meta-model, eşik ve uzman seçiminin doğrulama katları dışında öğrenildiğini yazın. B2 için 4/5 eğitim oranını ve bunun nedenini belirtin.

**Ö4.** OOF düzeltmesinden sonra sonuç dosyalarını, provenance kayıtlarını ve seçim betiklerini yeni kodla yeniden üretin. `rival.json` yazılmadan ve sıkı kayıttan geçmeden test puanlamasına geçmeyin.

**Ö5.** README ve paper-trace’in OOF açıklamasını güncelleyin; K1 çözülene kadar `paper-trace.md`’deki doğrulama birleştirme skorlarını makaleye hazır sonuç gibi işaretlemeyin.

ONAY: hayır