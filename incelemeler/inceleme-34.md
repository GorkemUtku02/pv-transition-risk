## 1. Kritik hatalar

**K1 — Transfer sıralamasındaki “xLSTM was the worst in five of the six cases” yanlış.** [T4 tablosundaki](</C:/Users/gutku_zfmr6br/Desktop/pv-transition-risk/results/paper/tables/T4_transfer_scores.csv>) altı istasyon-ufuk karşılaştırmasının yalnızca dördünde xLSTM en kötü. State Grid 2’de 1 saatte TRG-Net daha kötü; State Grid 6’da 4 saatte Mamba daha kötü. Bu sayı makalenin transfer sonucunu yanlış özetliyor. “Dört durumda en kötüydü” diye düzeltin.

**K2 — Gönderim kaynaklarının yolu mevcut dosya düzeniyle uyuşmuyor.** Makale `figures/` dizininden şekil arıyor; repoda şekiller `results/paper/figures/` altında görünüyor, `paper/figures/` altında değil. Gönderim listesi de ayrı şekil dosyalarını `paper/figures/` diye tarif ediyor. Bu haliyle kaynak derlemesi şekilleri bulamayabilir; gönderilecek pakette yolları ve dosyaların gerçekten bulunduğunu doğrulayın.

**K3 — Gönderim belgeleri hâlâ taslak ve eksik.** İletişim yazarı e-postası boş, ön yazıda üç hakem adı/kurum/e-postası yer tutucu olarak duruyor; gönderim listesinde ORCID’ler de doldurulmamış. Bunlar tamamlanmadan gönderim paketi hazır sayılmaz.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — Literatür genellemesi yeterince desteklenmiyor.** “Most use a single site or retrain at each site, and few ask whether the gains exceed what the choice of test days alone could produce” ifadesi, ardından verilen birkaç örnekle alanın çoğunluğu hakkında sonuç çıkarıyor. Kaynaklar bu yaygınlık iddiasını tek başına doğrulamıyor; “test günlerinin seçiminin etkisini” inceleyen çalışmaları taradığına dair de görünür bir dayanak yok. Daha dar ve kaynaklara bağlı yazın veya arama kapsamı ve ölçütlerini açıkça verin. Örneğin, [Zhu ve diğerleri, DOI: 10.1016/j.solener.2025.113819](https://doi.org/10.1016/j.solener.2025.113819) tek bir Kanada tesisi örneğini destekler; alanın çoğu hakkındaki genellemeyi değil.

**Y2 — DKASC veri kaynağı proje kaynak kuralına uymuyor.** Metinde `dkasc2026data` bir web veri sayfası olarak atıf alıyor. Proje kuralı, model ve istatistik yöntemi orijinal kaynakları dışında, makalede atıf yapılan tüm kaynakların Q1/Q2 dergilerden olmasını istiyor. Veri kaynağı istisna kapsamında değil. Kaynak kuralını açıkça değiştirmeden bu atfı mevcut haliyle bırakmak kural ihlali; proje sahibinin veriyi doğrudan atıfla tanıma kararını belgeleyin ya da Q1/Q2 dergi kaynağıyla destekleyin. State Grid veri makalesinin Q1 olduğu denetim notunda belirtilmiş: [DOI: 10.1038/s41597-022-01696-6](https://doi.org/10.1038/s41597-022-01696-6).

**Y3 — “most of them were also biased low” veriyle uyumlu.** Ek tabloda nMBE, tahmin eksi gözlem olarak tanımlı; 1 sa geçişlerinde 29 modelin 24’ünde nMBE negatif. Düşük tahmin yönü bu tanıma göre doğru. Proje kaynağı olarak eklenen dergiler için son mevcut yıl 2025’te SCImago Q1 doğrulaması: [Solar Energy](https://www.scimagojr.com/journalsearch.php?clean=0&q=13333&tip=sid), [Scientific Reports](https://www.scimagojr.com/journalsearch.php?+exact=no&+tip=sid&q=21100200805), [Energy Conversion and Management](https://www.scimagojr.com/journalsearch.php?clean=0&q=29372&tip=sid), [Computers (MDPI)](https://www.scimagojr.com/journalsearch.php?clean=0&q=21100886391&tip=sid).

**Y4 — Yeni dergi kaynakları için içerik kontrolü kısmen sınırlı.** Dört Solar Energy kaynağının tam metinlerinin okunduğu proje notunda kayıtlı; Scientific Reports ve Computers kaynağının DOI/künye eşleşmesi web’de doğrulanıyor ([Chen ve diğerleri, DOI: 10.1038/s41598-026-53170-7](https://doi.org/10.1038/s41598-026-53170-7); [Mauladdawilah ve diğerleri, DOI: 10.3390/computers15080474](https://doi.org/10.3390/computers15080474)). Ancak bazı ifadeler yalnızca özet veya başlık incelemesine dayanıyor; bunları makalenin tam metniyle doğrulanmış gibi sunmayın. Özellikle “Dai 2025” için denetim kaydında yalnızca başlık kontrolü yazıyor.

## 3. Eksikler

**E1 — Yapay zekâ beyanının başlığı güncel Elsevier ifadesiyle eşleşmiyor.** Mevcut bölüm başlığı “...manuscript preparation process”; Elsevier’in güncel yönergesi örnek başlık olarak “Declaration of generative AI and AI-assisted technologies in the manuscript preparation process” veriyor ve beyanın kaynakçadan hemen önce olmasını istiyor. Bölüm şu an `declarations.tex` içinde, kaynakçadan önceki konumda; başlık metnini [güncel politika](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) ile aynı yapın. Ayrıca Claude’un kod yazma, deney çalıştırma ve analizdeki rolü yöntem bölümünde açıklanmalı; Elsevier, araştırma sürecindeki AI kullanımının yöntemlerde belirtilmesini söylüyor.

**E2 — Kaynakça denetim notunda “SCImago check in inspection 34” ibaresi belirsiz.** İstenen inceleme 34, bu dosya içindeki denetim turu; okuyucu için doğrulanabilir kayıt olarak SCImago bağlantısı ve yıl/kategori bilgisi doğrudan ilgili satırlarda verilmelidir. Dört derginin 2025 Q1 sonucu doğrulanıyor; notu kalıcı bağlantılarla güncelleyin.

## 4. Somut öneriler

**Ö1.** xLSTM transfer cümlesini “dört altı durumun en kötüsü” olarak düzeltin; gerekirse T4 tablosundan altı vakanın sıralamasını yeniden kontrol edin.

**Ö2.** Gönderim kopyasında şekil dosyalarını LaTeX’in aradığı dizinde bulundurun veya `\graphicspath` yolunu gerçek konuma göre düzeltin; ana ve ek PDF’yi derleyip görsellerin göründüğünü kontrol edin.

**Ö3.** Literatür genellemesini sınırlandırın. “Bu çalışmalardan bazıları tek tesiste değerlendirme yapıyor…” gibi, atıf verilen makalelerin gerçekten gösterdiği kapsamda kalın; “çoğu/azı” ifadelerini sistematik tarama kanıtı olmadan kullanmayın.

**Ö4.** Gönderim öncesi e-posta, ORCID ve üç hakem önerisini tamamlayın; hakemlerin bağımsızlık ve dergi kurulunda olmama koşullarını kılavuzdaki ölçütlerle doğrulayın. Highlights maddeleri 3–5 sınırına uyuyor; karakter uzunlukları 74–85 aralığında. Anahtar kelime sayısı altı ve kaynak biçimi numaralı.

**Ö5.** Keşifsel analizlerin sonradan tanımlandığı açıkça belirtilmiş; sınırlılıklar bölümünde yeniden çerçeveleme ve test sonuçlarına sonradan bakılması da açıklanıyor. Bu dürüstlük açıklamaları korunmalı.

ONAY: hayır