## 1. Kritik hatalar

**K1 — Transferde GHI eşlemesi henüz kodla güvenceye alınmamış.** Karar 10, State Grid’de “Total solar irradiance” sütununun kullanılacağını söylüyor; fakat `windows.build()` yalnızca hazırlanan çerçevenin `TSI` sütununu alıp `ghi` girdisine dönüştürüyor. `apply_run()` da bu sütunun hangi ham sütundan geldiğini denetlemiyor. Bu nedenle kararın doğru eşlemeyi tarif etmesi tek başına yeterli değil: `load_state_grid()` eşlemeyi yanlış yaparsa transfer sessizce yanlış girdiyi kullanabilir. Test açılmadan önce ham sütun → `TSI` eşlemesini kodda ve veri sözlüğünde doğrulayın; sütun kimliğini kayıt/provenance’a yazın.

**K2 — Test betiği seçimleri kaynak skor dosyalarından tam olarak yeniden kurmuyor.** Rakip seçimleri doğrulama skor dosyalarından yeniden hesaplanıyor; λ ve sürüm seçimleri ise `lambda.json` ve `version.json` içindeki skor listelerinden hesaplanıyor. Bu, bu iki dosyadaki değerlerin kendi kaynak doğrulama skorlarıyla uyuştuğunu kanıtlamıyor. Test puanlaması bir kez yapılacağı için, λ ve sürüm seçimlerinin gerçek DKASC doğrulama çıktılarından yeniden üretildiği veya bu çıktılarla birebir karşılaştırıldığı doğrulanmalı.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — “Total solar irradiance” GHI karşılığıdır → doğrulanamadı.** Karar 10’daki öğle ortalamaları ve DKASC ile büyüklük benzerliği, alan adlarının neyi ölçtüğünü kanıtlamıyor. GHI yatay yüzeye gelen doğrudan ve yayınık bileşenleri içerir; alan adı tek başına ölçümün geometrisini ya da tanımını belirlemez. [JRC’nin güneş ışınımı tanımları](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/general-information/data-sources-calculation-methods_en) GHI/ışınım kavramlarını açıklıyor, ancak bu State Grid sütununun kimliğini doğrulamıyor. **Düzeltme:** Veri sağlayıcısının sözlüğü veya sensör belgesi bulunana kadar bunu “GHI olduğu varsayılan TSI sütunu” diye belirtin ve doğrulanamadığını açıkça yazın.

**Y2 — “Global horizontal irradiance” gerçek GHI olamayacak kadar düşük → doğrulanamadı.** 194/199/130 W/m² öğle ortalamaları tek başına alanı başka bir ışınım türü olarak tanımlamaya yetmez; ortalamaların hangi tarihler, saat dilimi, birim dönüşümü ve eksik kayıt kuralıyla hesaplandığı da dosya/kod üzerinden sunulmuyor. “DHI olabilir” ifadesi ihtiyatlı, fakat eldeki bilgiler DHI teşhisi için yeterli değil. **Düzeltme:** Bu sütunu yalnızca “adı GHI olan fakat ölçüm tanımı doğrulanmamış sütun” olarak tanımlayın; kullanılmamasını bir veri kalite kararı olarak gerekçelendirin.

## 3. Eksikler

**E1 — İnceleme 19’un kapanışı genel olarak tutarlı, fakat çalışma ağacı değişiklik içeriyor.** Yanıt kaydı, düzeltilen bootstrap p-değerini, Chronos-2 girdi farkını, BCE iddiasının kapsamını ve paper-trace düzeltmesini kayda geçiriyor. Ancak `incelemeler/inceleme-19.md` hâlâ çalışma ağacında değiştirilmiş; bu yüzden 3854eab’ın bu maddeleri kapsadığını bu depodaki commit kaydından doğrulayamıyorum.

**E2 — Paper-trace, transfer için puanlama adımının henüz gelmediğini açıkça söylüyor.** `docs/paper-trace.md`, transfer sonuçlarını “next package” içindeki puanlama adımına bağlıyor. Bu yüzden transfer eğitimi ve uygulama kodu mevcut olsa da, karar 10’daki transfer karşılaştırmalarını ve DKASC DHI katkısını üretecek/izleyecek analiz henüz bu pakette yok.

**E3 — Karar 10’daki öğle ortalaması iddiasının yeniden üretilebilir kaydı eksik.** Karar metni sayıları veriyor, fakat bu sayıları üreten komut, satır/saat filtresi, ham dosya ve birim dönüşümü izlenebilir biçimde belirtilmiyor. Bu, ışınım alanı hakkındaki sonuca güvenmeyi zorlaştırıyor.

**E4 — Mevcut testler, seçim yeniden hesabının bütün kaynaklarını doğrulamıyor.** `test_score_test_split.py` sentetik istatistik yardımcılarını sınamakta; seçim JSON’larının gerçek doğrulama skorlarıyla yeniden kurulmasını ve transferde hedef girdisinin kaynağını test etmiyor. Testleri çalıştırmadım.

## 4. Somut öneriler

**Ö1.** Ham State Grid alan adından `TSI`’ye yapılan eşlemeyi ve kaynağını puanlama öncesi sabitleyin. Veri sözlüğü bulunamazsa sütunları GHI/DHI diye kesin tanımlamayın; `TSI` eşlemesini açık bir varsayım olarak kaydedin.

**Ö2.** `score_test_split.py` içinde λ ve sürüm seçimlerini yalnızca JSON’ların gömülü skorlarından değil, seçim dosyalarının dayandığı doğrulama çıktılarından da yeniden kurup karşılaştırın. Bu mümkün değilse JSON’lardaki skorların kaynakları ve hash’leriyle eşleştiğini seçim kapısında doğrulayın.

**Ö3.** Transfer puanlama adımını ve üreteceği dosyaları paper-trace’e ekleyin; testte kullanılacak transfer girdilerinin ve seçimlerinin test etiketlerine göre ayarlanmadığını da açıkça kayda bağlayın.

### İstenen kontroller

- **`score_test_split.py`:** Ortak test satırları `scoring.common_rows()` ile veriden kuruluyor; eksik model tahmini satır düşürmek yerine hata veriyor. Üstünlük karşılaştırması geçiş pencerelerinde, koruma şartı tüm gündüz satırlarında uygulanıyor. Bootstrap günleri ve aynı seed indeksini iki model için eşleştiriyor; tohumdan bağımsız tahminleri tekrarlayarak işliyor. DM kayıp farkı zaman sıralı tüm gündüz satırlarında kuruluyor ve geçiş dışı satırlar sıfırlanıyor; gecikmeler karar 9 ile uyumlu. Bileşen havuzunun her üyesi ufuk başına karşılaştırılıp Holm’a giriyor. Birleştiriciler tüm doğrulama gündüz satırlarında öğrenilip test satırlarına uygulanıyor; LightGBM yalnızca eğitim/doğrulamada öğreniyor. Karar 9’un belirtilen istatistikleriyle genel uygulama uyumlu; test açıldıktan sonra yöntem değişikliği gerektiren ayrı bir hata saptamadım. Bununla birlikte **K2** çözülmeden “seçimlerin yeniden hesaplanması yeterli güvence” diyemem.

- **Transfer adaleti:** DHI’sız DKASC modellerinin, DHI bulunmayan State Grid girdilerine uygulanması karar 10 ile uyumlu; TRG-Net’in no-BCE karşılığı ve DKASC’de seçilen karşılaştırıcının aynı DHI’sız bileşenlerle kurulması tasarım olarak adil. `apply_run()` hedefte model/eşik/ölçek öğrenmiyor; kaynak ağırlıklarını yüklüyor, `eval()` kipinde tahmin üretiyor ve hedef verisini yalnızca pencere/tahmin üretiminde kullanıyor. Kaynak ve hedef pencere sütunlarının eşitliğini denetliyor. Bununla beraber ışınım sütunu eşlemesi **K1** nedeniyle henüz doğrulanmış değil.

- **Eğitim güvenceleri:** `run_transfer.py`, eğitimde `dkasc-locked` DKASC çerçevesinden DHI’yı pencereleri kurmadan önce çıkarıyor; normal eğitim görevlerini, kilidi, atlama ve başarısız koşu düzenini kullanıyor. `kaggle_session.py` transfer için ayrı plan ve planlanan koşuları kaydediyor. Paylaşılan duman testi uygulama akışını göstermiş; fakat gerçek transfer sonuçlarının puanlama doğruluğunu ya da GHI eşlemesini kanıtlamıyor.

ONAY: hayır