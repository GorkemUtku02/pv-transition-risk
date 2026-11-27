## Kritik hatalar

**K1 — İkili hibrit analizi henüz sonuç dosyalarıyla doğrulanamıyor.** `results/exploratory_pairwise.json` ve T8 tablosu depoda yok; dolayısıyla yeni analiz için sayıların ve üretilen LaTeX’in makaleyle tutarlılığını kontrol etmek mümkün değil. Betik bu çıktılar olmadan test sonuçlarını hesaplamaz; `make_paper_tables.py` da eksik JSON yüzünden çalışamaz. Testte bir kez çalıştırılmadan önce bu eksikliği giderin, ardından T8 ve LaTeX çıktılarının 24 karşılaştırmayı içerdiğini doğrulayın.

**K2 — “Test bölümü bir kez açıldı” ifadesi fazla kesin.** İlk resmi çalıştırmada puan hesaplanmadan önce test tahminlerinin yüklendiği yazıyor; bu nedenle test tahminleri teknik olarak açılmıştı. Özetteki “test split opened once” ifadesini, örneğin “test sonuçları ilk puanlamada üretildi; önceki çalıştırma puanlama hatasıyla sonuçsuz kaldı” diye netleştirin.

## Yanlış veya doğrulanamayan iddialar

**Y1 — İkili hibritler için “aile sonuçlar görülmeden sabitlendi” denemez.** Karar kaydı, T1’deki test nokta değerlerinin zaten görüldüğünü açıkça belirtiyor. Karşılaştırma ailesinin *bu ek analiz için* sabitlenmesi ve bütün ailenin raporlanması seçim yanlılığını sınırlar; fakat araştırma sorusunun bu sonuçlar görüldükten sonra önerilmesi analizi keşifsel kılar. Makalede bu zamanlamayı açıkça yazın: “T1 nokta değerleri görüldükten sonra tanımlandı; aile sonuçlar hesaplanmadan sabitlendi; analiz keşifseldir.”

**Y2 — “TRG-Net transferred better than its comparator” fazla genelleyici.** Sonuçlar istasyon ve ufka göre karışık: istasyon 1 ve 2’de nokta tahmini daha iyi, istasyon 6’da daha kötü; istatistiksel ölçütler de tüm hücrelerde aynı sonucu vermiyor. Özet ve tartışmadaki ifadeyi “iki istasyonda daha düşük nokta hatası verdi; karşılaştırmalar betimseldir ve tutarlı üstünlük göstermez” diye sınırlandırın.

**Y3 — Mamba ve Chronos-2 kaynakları arXiv ön baskısı.** Kaynakçada Mamba, arXiv:2312.00752; Chronos-2, arXiv:2510.15821 olarak verilmiş. Chronos-2 başlığı ve yazarları arXiv kaydıyla eşleşiyor; özet de sıfır-atış çok değişkenli ve kovaryatlı tahmin iddiasını destekliyor ([arXiv kaydı](https://arxiv.org/abs/2510.15821)). Ancak proje kuralı ilgili çalışmalar bölümünde arXiv kullanımını dışlıyor. Bu kaynakları mimari tanıtımının yapıldığı yöntem bölümüne taşıyın ya da ilgili çalışmalar bölümündeki kullanımlarını kaldırın. İncelenen kaynakların geri kalanı için DOI/yazar/yıl ve SCImago çeyreklerinin tamamını doğruladığımı söyleyemem; kaynak denetim tablosu hâlâ gerekli. Örneğin kontrol edilen 2025 verisinde *Energies* Q1, *CMES* Q2 görünüyor ([SCImago Energies](https://www.scimagojr.com/journalsearch.php?clean=0&q=62932&tip=sid), [SCImago CMES](https://www.scimagojr.com/journalsearch.php?q=28642&tip=sid)).

## Eksikler

**E1 — Yeni analiz metne bağlanmamış.** `make_latex.py`, `tab_pairwise.tex` ile `PairwiseN`/`PairwiseSig` üretmek üzere hazırlanmış; fakat makale dosyalarında bunları kullanan bir `\input` veya makro referansı görünmüyor. T8’in makalede yer alacağı konumu ve kısa sonuç anlatımını ekleyin.

**E2 — Bulguların özeti mevcut test tablolarına dayanıyor, ama yeni analiz için tamamlanmış denetim izi yok.** Prova yalnızca doğrulama bölümünde yapılmış; test çıktısı ve üretilen T8 mevcut değil. Testte çalıştırma öncesinde bu inceleme, yürütme doğrulaması sayılmaz.

## Somut öneriler

**Ö1 —** Pairwise betiğinde uzman tahminleri, ortak satırlar, tohum bazlı tahmin ortalaması ve ikili ortalama kurulumu `score_test_split.py` ile aynı fonksiyonları kullanıyor. Aile de 3 ortalama + 3 iki dallı TRG-Net, her hibritin iki bileşeni ve iki ufuk biçiminde 24 karşılaştırmaya karşılık geliyor; Holm düzeltmesi tüm 24 p-değerine uygulanıyor. Bu kod yolu ve kapsam tutarlı görünüyor.

**Ö2 —** “Significant” kuralı betikte yüzdelik üst sınırın sıfırın altında olmasını ve Holm-düzeltilmiş p-değerinin 0,05’in altında olmasını birlikte şart koşuyor. Ancak aile sabitlenirken T1 nokta değerleri biliniyordu; sonuçları gördükten sonra sorulmuş bir soruyu geriye dönük olarak önceden belirlenmiş hipotez gibi sunmayın.

**Ö3 —** Transfer bölümünde “four of six” ve “xLSTM worst in five of six” iddiaları tablo T4’ten kolayca yeniden hesaplanabilir, fakat bu incelemede ham T4’ün tüm hücrelerini yeniden sıralayıp bağımsızca doğrulamadım. Son metne geçmeden önce sayıların tabloyla hücre hücre eşleşmesini kontrol edin.

**Ö4 —** Protokol, 25 Kasım’daki ana iddia değişikliğini, doğrulama sonuçlarının görülmüş olduğunu ve ana testin doğrulayıcı/ön-kayıtlı olmadığını açıkça belirtiyor. İki dallı sürümlerin sonradan eklendiği ve testte seçilmediği de belirtilmiş. Oracle’ın test etiketlerini kullanan geriye dönük tanı olduğu doğru biçimde sınırlandırılmış; transferde TSI varsayımı ve ağırlık kontrolü de açıklanmış.

**Ö5 —** Makaledeki “NWP kullanılmadı” ifadesi yöntem açıklamasıyla uyumlu. Pairwise analizi testte çalıştırılmadan ve T8 çıktısı makaleye bağlanmadan bu taslağı onaylamak doğru olmaz.

ONAY: hayır