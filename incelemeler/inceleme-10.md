## 1. Kritik hatalar

**K1 — TRG-Net ile karşılaştırmalar, geçiş riskinin katkısını tek başına sınamıyor.** Ablasyon açıklamasına göre A–C-ramp sürümleri önceden eğitilmiş uzmanları sabit tutup birleştirme katmanı öğrenirken, TRG-Net uçtan uca eğitiliyor. Böylece TRG-Net’in olası kazancı; risk sinyalinden, uzmanların ortak eğitiminden veya ikisinden kaynaklanabilir. “Free gate” bir kontrol sağlıyor, fakat mevcut tanımda TRG-Net’ten hem risk başlığının hem BCE gözetiminin kalktığı anlaşılıyor; bu da iki etkiyi birbirine karıştırıyor.

**Düzeltme:** TRG-Net ile aynı uzmanları ve aynı ortak eğitim düzenini kullanan, yalnızca gelecekteki geçiş etiketinde BCE kaybı almayan bir kontrol tanımlayın. Böylece geçiş riskine yönelik gözetimin katkısı daha doğrudan ölçülür.

**K2 — Birincil geçme ölçütü karar kaydıyla tam operasyonel eşleşmiyor.** Teklif, “bir yönlü bootstrap testi, α = 0,05” ve genel nRMSE’de “%2 kötüleşme sınırı” diyor. Karar kaydı ise geçiş penceresi farkı için gün blokları ve tohumları eşleştiren iki aşamalı bootstrap’ı; genel performans için TRG-Net/rakip oranının tek yönlü %95 üst sınırının **1,02’nin altında** olmasını tarif ediyor. Bunlar çelişmek zorunda değil, ancak teklifte test istatistiği, eşleştirme ve iki ufkun birlikte başarı koşulu yeterince açık değil.

**Düzeltme:** Karar kaydındaki bootstrap ve başarı tanımını özet bölümüne aynen aktarın: iki ufkun ikisinde de üstünlük testi geçmeli; her ikisinde de genel nRMSE oranının tek yönlü %95 üst sınırı 1,02’nin altında olmalı.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — “None we found trains the gate with a forecast of future regime change” / “Our literature searches … found no such study.”** Bu iddialar, özellikle Iqbal ve Ding çalışmalarının ayrıntılı yöntem metinleri görülmeden fazla kesin. Teklifte Iqbal için öğrenilebilir lojistik kapı, Ding için mixture-of-experts örneği var; bunların gelecekteki rejim değişimini tahmin edip kapı eğitiminde kullanmadığı kaynak metin üzerinden sistematik biçimde doğrulanmış görünmüyor. Model seçim belgesi de bu taramanın FastTrack/OpenAlex’e dayandığını, bazı kayıtların yalnızca özet veya başlıktan incelendiğini belirtiyor.

**Düzeltme:** İddianın kapsamını daraltın: “İncelediğimiz ve erişebildiğimiz çalışmalarda, ölçüm geçmişinden tahmin edilen ufuk içi rejim-değişim olasılığını kapı için yardımcı hedef olarak kullanan bir yöntem bulamadık.” Arama veri tabanlarını, tarih aralığını ve dahil etme ölçütlerini belirtin. Iqbal ve Ding’in tam metinleri incelenmeden “hiçbir çalışma” demeyin. Iqbal kaydı için DOI/dergi sayfası arama sonuçlarında bulunuyor; bu, yöntem ayrıntılarını tek başına doğrulamıyor. [CMES yayıncı kaydı](https://doi.org/10.32604/cmes.2026.087379)

**Y2 — Model seçim notundaki “TimeXer PV’de yenidir” sonucu, arama kapsamıyla sınırlı ifade edilmeli.** Not, PV dergi makalesi bulunamadığını söylüyor; bu, daha geniş bir literatürde veya konferans/ön baskılarda PV uygulaması olmadığı anlamına gelmez. Ayrıca TimeXer’in özgün makalesi dergi makalesi değil, NeurIPS konferans makalesidir. [NeurIPS 2024 makalesi](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0113ef4642264adc2e6924a3cbbdf532-Abstract-Conference.html)

**Düzeltme:** “Taradığımız kaynaklarda PV uygulaması bulamadık” biçiminde sınırlandırın; bunu “ilk” ya da kesin yenilik iddiasına çevirmeyin.

**Y3 — Q1–Q2 koşulunun bütün kaynakça girdileri için sağlandığı doğrulanmış değil.** Teklif kaynakçasındaki DKASC web sayfası dergi makalesi değildir; xLSTM, Mamba ve TimeXer’in özgün yayınları da dergi makalesi değil konferans yayınıdır. xLSTM ve TimeXer için konferans kayıtları açıkça NeurIPS’te yayımlandıklarını gösteriyor. [xLSTM, NeurIPS 2024](https://papers.nips.cc/paper/2024/hash/c2ce2f2701c10a2b2f2ea0bfa43cfaa3-Abstract-Conference.html), [TimeXer, NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/0113ef4642264adc2e6924a3cbbdf532-Abstract-Conference.html). Mamba’nın bulunan özgün kaydı arXiv sürümüdür; dergi yayını doğrulanmadı. [Mamba kaydı](https://arxiv.org/abs/2312.00752)

Ayrıca teklif/model seçim notunda çeşitli dergiler için SCImago 2025 çeyrekleri belirtilmiş olsa da, bu incelemede kaynakçadaki her derginin ilgili kategoride Q1 veya Q2 olduğu bağımsız olarak teyit edilemedi. Dergilerin farklı kategorilerde farklı çeyrekleri olabilir.

**Düzeltme:** Konferans/ön baskıları makalenin kaynakçasına Q1–Q2 dergi kaynağı gibi eklemeyin. Bu kısıt altında mimarilerin PV uygulamalarını gösteren uygun Q1–Q2 dergi makalelerine atıf yapabilirsiniz; ancak bunlar özgün xLSTM/Mamba/TimeXer yöntem makalelerinin yerine geçmez. Kaynakçada her derginin çeyreğini **yıl ve kategoriyle** belgeleyin. DKASC veri portalını bibliyografik kaynak yerine veri erişim/availability notunda verip veri makalesine atıf yapmayı değerlendirin.

**Y4 — “Araştırma boşluğu” için incelenen altı çalışma, “bulunamadı” sonucunu tek başına kanıtlamıyor.** Bu tablo yararlı bir yakın çalışmalar özeti; ancak model seçim belgesinde birçok kaydın yalnızca başlık/özet üzerinden incelendiği yazıyor. Bu nedenle tablodaki “geçiş tahmin ediyor mu?” ve kapı eğitimi hakkındaki kesin çıkarımların tam metin teyidi eksik.

**Düzeltme:** Her ilgili çalışmanın yöntem bölümünü kontrol edin ve özellikle Iqbal, Ding ve ADrift için kapının hangi zamanda hangi girdilerle üretildiğini kaynak göstererek açıklayın. Tam metne erişemediğiniz çalışma için “doğrulanamadı” notu kullanın.

## 3. Eksikler

**E1 — Gelecek geçiş etiketi ile risk başlığının eğitim/çıkarım akışı netleştirilmeli.** Metin, risk başlığının tahminini kapıya verdiğini söylüyor; bu, tek başına sızıntı değildir. Risk başlığı gelecekteki etiketi yalnızca eğitim kaybında kullanabilir. Ancak bunun açıkça garanti edilmesi gerekir: kapıya hiçbir zaman gerçek geçiş etiketi verilmemeli; doğrulama/test gelecek etiketleri eğitim veya model seçimine girmemeli. Ortak kodlayıcıya BCE gradyanının geri yayılması normal çok görevli eğitimdir, doğrudan etiket sızıntısı değildir.

**Düzeltme:** Formülde kapının girdisini `p̂(t,h)` olarak yazın; BCE hedefini ayrı `y(t,h)` olarak gösterin. `y`’nin yalnızca eğitim kaybında kullanıldığını, çıkarımda ve kapı girdisinde bulunmadığını açıkça belirtin.

**E2 — Ablasyon sürümlerinin eğitim adaleti açıklanmamış.** A–C-ramp için “aynı girdiler ve aynı uzman aileleri” deniyor; fakat uzmanların eğitim örnekleri, eğitim kayıpları, erken durdurma ve uzman başına eğitim düzeni tam tanımlı değil. TRG-Net uçtan uca ortak eğitimliyken karşılaştırma sürümlerinin dondurulmuş uzman kullanması ana sonucu yorumlamayı zorlaştırıyor.

**Düzeltme:** Her sürüm için uzmanların nasıl eğitildiğini ve hangi parametrelerin güncellendiğini tabloya ekleyin. Ana kıyaslamada ortak eğitimli gate kontrolleri kullanın.

**E3 — “C-ramp” kontrolü yeniden üretilebilir biçimde tanımlanmamış.** “Iqbal’ın ramp etiketi” deniyor; ramp eşiği, pencere uzunluğu, yönü ve bu etiketin tahmin anında kullanılabilir olup olmadığı teklif içinde yok.

**Düzeltme:** Ramp hedefini matematiksel olarak tanımlayın ve geçmiş gözlemlerden tahmin edilen olasılığın kullanıldığını belirtin. Bu ayrıntılar sabitlenemiyorsa C-ramp’ı ana ablasyon tablosundan çıkarın.

**E4 — TRG-Net mimarisinin kapasitesi ve eğitim düzeni uygulanabilirlik için yetersiz tarif edilmiş.** “Küçük zamansal kodlayıcı”, “üç dal” ve `MSE + λ BCE` dışında pencere uzunluğu, dal çıkışlarının biçimi, risk başlığının iki ufuk çıktısı, ufuklara göre kayıp ağırlıkları ve 15 dakikalık tahminde kapının ne yaptığı belirtilmemiş.

**Düzeltme:** Bu ayrıntıları teklif veya yöntem ekinde sabitleyin. Özellikle 15 dakikada risk tahmini yokken gate’in sabit, öğrenilmiş statik veya ayrı bir çıktı kullanıp kullanmadığını yazın.

**E5 — Q1–Q2 doğrulama izi eksik.** Model seçim notu “en iyi kategori” yaklaşımını kullanıyor; proje kuralı kategori belirtmiyor. Bu nedenle Energies gibi farklı alanlarda farklı çeyrek alabilen dergilerde hangi kategorinin kabul edildiği açık olmalı. Ayrıca kaynakçadaki Diebold–Mariano dergi kaydı ve bazı diğer kayıtların çeyrekleri teklif içinde belgelenmemiş.

**Düzeltme:** Kaynakça denetim tablosu ekleyin: kaynak, yayın türü, DOI, SCImago yılı, kategori ve çeyrek. “En iyi kategori” kullanılacaksa bunun proje kuralıyla uyumunu açıkça teyit edin.

## 4. Somut öneriler

**Ö1.** `docs/kararlar.md` birincil ölçüt metnini teklife aktarın; iki ufuk için eşleştirilmiş gün-blok/tohum bootstrap’ı ve 1,02 non-inferiority sınırını kesin biçimde yazın.

**Ö2.** Ablasyona ortak eğitimli, aynı mimarili bir kontrol ekleyin: yalnızca gelecek geçiş etiketi için BCE gözetimini kaldırın. Böylece “gelecek geçiş riskini öğretmenin” katkısı sınanabilir.

**Ö3.** TRG-Net yöntem tanımına eğitim ve çıkarım akışını ekleyin: gerçek gelecek etiketi yalnızca eğitim BCE hedefidir; gate yalnızca modelin tahmin ettiği olasılığı görür.

**Ö4.** Araştırma boşluğu cümlelerini arama kapsamıyla sınırlayın; Iqbal/Ding gibi yakın çalışmaların tam metin yöntemi doğrulanmadan evrensel “hiçbir çalışma” iddiası kurmayın.

**Ö5.** xLSTM, Mamba ve TimeXer için konferans yayınlarını kaynakçada Q1–Q2 dergi makalesi gibi göstermeyin. Q1–Q2 PV uygulama makalelerine atıf yapın ve özgün mimari makalelerinin bu kurala uymadığını not edin; konferans atfına izin verilecekse bu, proje kuralında açık istisna olmalı.

**Ö6.** DKASC portalı gibi dergi dışı veri kaynaklarını ayrı veri erişim notunda tutun; her akademik kaynak için DOI ve SCImago yılı/kategorisi/çeyreğini doğrulayın.

ONAY: hayır