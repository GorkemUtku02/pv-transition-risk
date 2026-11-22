## 1. Kritik hatalar

**K1 — Kaggle paketi yalnızca commit’teki dosyalardan oluştuğunu garanti etmiyor.** `make_kaggle_package.py` temizliği `code_files()` ile denetliyor; bu kapsam `kaggle/`, `tests/`, `README.md` ve `results/data_checksums.txt` dosyalarını içermiyor. Buna karşın betik bunları çalışma ağacından ZIP’e ekliyor. Dolayısıyla notebook veya test dosyaları commit’ten farklı ya da commit dışı olsa bile paket üretilebilir. Bu, Kaggle’da gerçekte hangi notebook’un çalıştığına ilişkin kanıtı zayıflatır. Pakete giren her dosyayı commit’in dosya listesi ve blob kimliğiyle doğrulayın.

**K2 — “Mühürlü” test tahminleri teknik olarak mühürlü değil.** `test_predictions.sealed.npz`, tahminlerle birlikte `target` ve `transition` etiketlerini de içeriyor. Hiçbir kodun puanlamadığına dair kural yazılı, ancak etikete doğrudan erişilebiliyor ve önceden puanlama yanlışlıkla fark edilmeyebilir. Test bilgisiyle rakip seçimi veya ayar değişikliği yapılması sonuçları geçersiz kılar. Seçim kaydı oluşana kadar test etiketlerini ayrı tutun ya da puanlamayı yalnızca seçimi kilitleyen betiğin erişebildiği bir aşamaya bırakın.

**K3 — Yarım kalan koşuların yeniden denenmesi ve önceki sonuçların atlanması yeterince güvenli değil.** `is_done()` yalnızca `summary.json.meta.json` dosyasının varlığına bakıyor. Kaggle notebook’u önceki oturum çıktılarından bu dosya mevcut koşu klasörlerini kopyalıyor; sonuç dosyaları veya kayıt bozulmuş olsa bile koşu tamamlanmış sayılıp atlanabilir. Sonuç özeti, dosya SHA-256’ları ve provenance kaydı yeniden doğrulanmadan koşuyu tamamlanmış kabul etmeyin. Notebook’un sonundaki `check_provenance.py` de `--strict` olmadan çağrılıyor ve hataları yok sayıyor.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — CNN-BiLSTM-Attention kodunun atıfları uygulanan mimariyi doğrulamıyor.** Kodda iki konvolüsyon, BiLSTM ve zaman adımları üzerinde toplamsal attention var. Docstring’deki Lei et al. (2026) çalışmasının özeti ise CNN–LSTM ile SE tabanlı dikkat mekanizmasını anlatıyor; bu, koddaki attention yapısıyla aynı değil. Nadour et al. (2026) kaynağı CNN-biLSTM hibritini destekliyor, fakat aynı attention uygulamasını doğrulamıyor. Bu nedenle bu uygulamayı ilgili çalışmalardaki mimarinin aynısı gibi sunmayın; kendi referans uygulamanız olarak açıkça tanımlayın. [Lei et al., DOI 10.3390/en19071747](https://doi.org/10.3390/en19071747), [Nadour et al., DOI 10.1016/j.egyr.2026.109119](https://doi.org/10.1016/j.egyr.2026.109119). *Energy Reports* için SCImago 2025 Q1 sonucu doğrulanabiliyor; bu, makalenin diğer kaynaklarının çeyreklerini doğrulamaz. [SCImago](https://www.scimagojr.com/journalsearch.php?clean=0&q=21100389511&tip=sid)

**Y2 — TCN-BiLSTM atfı doğrulanabilir biçimde verilmemiş.** `references.py` yalnızca “Zhang M. et al. 2024 on DKASC” diyor; DOI veya tam kaynak yok. Aramada DKASC ile ilgili bir TCN makalesi bulundu, ancak sonuçlar bunun aynı Zhang çalışması olduğunu doğrulamıyor. İddia doğrulanamadı; tam bibliyografik kaynağı ve DOI’si eklenmeden bu atfı kullanmayın. [Arama sonucu: DKASC’de TCN-Transformer çalışması](https://www.hdpower.net/EN/Y2024/V46/I11/10)

**Y3 — Ortak çıkış katmanı karşılaştırmayı standartlaştırıyor, fakat modelleri özgün benchmark’larıyla eşdeğer yapmıyor.** PatchTST ve DLinear yalnızca güç geçmişini; iTransformer ise tüm sütunları değişken jetonları olarak görüyor ve güç jetonunu temsil olarak kullanıyor. Bu, mimari tercihlerle uyumlu ve aynı giriş penceresi/eğitim döngüsü/çıkış katmanı karşılaştırması olarak savunulabilir. Ancak aynı bilgi girdisiyle yapılan karşılaştırma değildir. Sonuçları “özgün PatchTST/iTransformer/DLinear” değil, bu çalışmadaki tanımlı encoder uyarlamaları olarak raporlayın. Özellikle yalnızca güç girdili modellerin çok değişkenli modellere karşı kıyasını bu sınırlamayla yorumlayın.

**Y4 — Kaynak çeyreği denetimi tamamlanmış değil.** Proje kuralı makaledeki tüm atıfların Q1/Q2 dergilerden olmasını istiyor. Bu incelemede yalnızca bazı kaynaklar için doğrulama yapıldı; kod docstring’lerinde ve belgelerde adı geçen her kaynağın DOI, yayın bilgisi ve SCImago 2025 çeyreği tek tek doğrulanmış değil. Mimari makaleleri istisnası proje kararında tanımlı olsa da, ilgili çalışmalar bölümündeki tüm kaynaklar için kaynak denetim tablosu hâlâ gerekli.

## 3. Eksikler

**E1 — İnceleme 12 düzeltmelerinin çoğu kanıtla kapatılmış, ancak provenance’ın kapsam sınırı açık kalmış.** `yanit-12.md`’deki girdilerin rol/yol/hash ile kaydı, `--strict`, test ve veri doğrulama kayıtları, üçüncü taraf MANIFEST testleri, TimeXer kaynak kaydı ve bölüm sınırı testi mevcut. Linux CPU test raporu 81 test, 0 hata ve 0 atlama gösteriyor. Ancak `used_code_files()` yalnızca çalışma anında yüklü modülleri ve üçüncü taraf kayıt dosyalarını yakalar; betiğin kullandığı veri önbelleğinin kendisini hash’lemez. Ham veriler ile veri hazırlama modüllerinin kaydedilmesi bu boşluğu azaltıyor, fakat önbelleğin hangi girdilerden üretildiğini doğrudan doğrulamaz. Önceki oturumdan gelen sonuçlarda da mevcut provenance kaydı koşu atlanmadan denetlenmiyor.

**E2 — “Doğrusal tahmin” hız etiketi düzeltilmiş görünüyor; ama makaleye taşınmama kuralı kullanıcı tarafından tarif edilen planlama kaydıyla uyumlu.** `paper-trace.md`, pilot timing’in `--strict` denetiminden kasıtlı olarak geçmediğini ve makaleye alınmayacağını belirtiyor.

**E3 — Paralellikte aynı koşunun aynı yola yazdırıldığı görünmüyor; GPU ataması ise vaat edilenden daha sıkışık.** Her `(veri, model, seed)` tekil bir çıktı klasörü alıyor; aynı argümanlarla iki ayrı eğitim süreci başlatılırsa çakışma önleyen kilit yok. Notebook dört worker ve iki GPU kullanıyor; cihaz döngüsü nedeniyle aynı GPU’da iki iş eşzamanlı çalışabilir. Bu bir dosya çakışması değil, bellek taşması veya koşu başarısızlığı riski. Süre bütçesi dolunca koşu ancak epoch sonunda iptal ediliyor; bu beklenen davranış. Tohumlar başlangıç ağırlığı ve batch sırası için ayarlanmış, fakat deterministik algoritmalar uyarı modunda olduğundan GPU’da tam tekrarlanabilirlik garanti edilmiyor.

**E4 — NWP ve eğitim/test sınırı açısından incelenen yol uyumlu görünüyor.** Derin modeller geçmiş pencereyi ve önceden hesaplanmış gökyüzü zarfını kullanıyor; açıklamaya göre zarf yalnızca geçmiş günlerden türetiliyor. Normalizasyon ve kapasite/percentile eşikleri eğitim verisine dayalı. Hedeflerin aynı gün ve aynı bölümde kalmasına yönelik regresyon testi var. Bu incelemede sızıntı gösteren bir kod yolu bulmadım.

**E5 — Gizli bilgi taramasında paketleme kapsamı dışındaki dosyalar kontrol edilmiyor.** `.env` dosyaları `.gitignore`’da; paket betiği bilinen dosya kümelerini seçiyor ve gizli bilgi içeren bir dosyanın paketlendiğine dair kanıt yok. Ancak Kaggle dosyalarının ve testlerin commit’ten farklı olabilmesi K1’de belirtilen paket bütünlüğü sorununu oluşturuyor.

## 4. Somut öneriler

**Ö1.** Kaggle ZIP’ine giren tüm dosyaları commit dosya listesi ve blob kimliğiyle karşılaştırın; notebook ve test dosyalarını da provenance/test kayıt kapsamına alın.

**Ö2.** Test tahmin arşivinden hedef ve geçiş etiketlerini çıkarın veya ayrı, seçim kilidi sonrasında erişilen bir dosyada saklayın. “Mühürlü” adını ancak etiket erişimi gerçekten engellendiğinde kullanın.

**Ö3.** `is_done()` için tamamlanma kaydını tek başına yeterli saymayın: özetin işaret ettiği dosyaların SHA-256’larını ve koşu provenance kaydını kontrol edin. Önceki oturum sonuçlarını kopyaladıktan sonra strict doğrulamadan geçmeyen koşuları yeniden çalıştırın; notebook strict kontrol hatasını başarısızlık saymalı.

**Ö4.** CNN-BiLSTM-Attention ve TCN-BiLSTM için tam atıf ve DOI ekleyin; kod uygulamasını kaynak makaledeki mimariden farklı kılan noktaları belgede açıkça ayırın.

**Ö5.** Makale taslağı öncesinde her literatür kaynağı için DOI, yazar/yıl/dergi ve SCImago 2025 çeyreğini kapsayan bir kaynak denetim tablosunu tamamlayın.

ONAY: hayır