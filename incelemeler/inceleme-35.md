## 1. Kritik hatalar

**K1 — Şekil 1, analizlerin zamanlamasını yanlış gösteriyor.** Girişteki şekil açıklaması “Every choice was made on DKASC validation data … before the test split was opened” diyor. Oysa protokol ve karar kaydı, tüm modellerin karşılaştırması ile model güven kümesi dahil çoğu analizin test açıldıktan sonra tanımlandığını söylüyor. Bu çelişki, keşifsel analizleri önceden belirlenmiş gibi gösterebilir. Açıklamayı, yalnızca önceden sabitlenen seçimleri ayıracak şekilde düzeltin; örneğin “The primary metric and planned test were fixed before the test split was opened; analyses defined later are labelled exploratory.”

**K2 — TRG-Net’in “önerilen” yöntem izlenimi ön yazıda hâlâ var.** Makalenin özeti, katkıları ve sonuçları TRG-Net’i karşılaştırılan modellerden biri olarak sunuyor; ana metinde önerilen model diye öne çıkarıldığına dair bulgu görmedim. Ancak ön yazı, “practitioners a clear recommendation” diyerek belirli yöntemleri uygulayıcılara öneriyor. Bu, karar 17’de istenen nötr karşılaştırma çerçevesiyle uyuşmuyor ve sonuçların desteklediğinden daha güçlü bir uygulama önerisi gibi okunabilir. Bu cümleyi, çalışmanın karşılaştırmalı bulgular sunduğunu belirtecek şekilde değiştirin.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — “xLSTM … highest error … in five of six cases” iddiası doğrulanıyor; kapsamı doğru okunmalı.** T4’te DKASC’de eğitilmiş modeller arasında, persistence hariç, xLSTM beş vakada en yüksek hataya sahip; altıncı vakada SG6–4 saat için Mamba en yüksek. SG2–1 saat için TRG-Net’in xLSTM’den düşük hatalı olması da tabloyla tutarlı. Bu ifade persistence’ı veya Chronos-2’yi de kapsayacak biçimde genişletilmemeli.

**Y2 — Üç yeni/düzeltilmiş kaynağın künyeleri doğrulanıyor.** xLSTM çalışması Scientific Reports’ta yayımlanmış ve özeti sekiz tesis ile 1–4 saat ufuklarını destekliyor ([DOI 10.1038/s41598-026-60654-z](https://doi.org/10.1038/s41598-026-60654-z)). Guarino ve arkadaşlarının Chronos-2 çalışması Energy Conversion and Management’de görünüyor ([DOI 10.1016/j.enconman.2026.122078](https://doi.org/10.1016/j.enconman.2026.122078)). Computers makalesinin yazarı Husein Mauladdawilah olarak listelenmiş ([DOI 10.3390/computers15080474](https://doi.org/10.3390/computers15080474)); BibTeX’te “Mauladdawilah, Husein” yazımı doğru.

## 3. Eksikler

**E1 — İstek kapsamındaki güncel dosyalarla yanıt 34’ün tüm düzeltmelerini bağımsız biçimde doğruladığımı söyleyemem.** Bazı iddialar metin ve kayıtlardan teyit edildi; ancak “şekiller derlendi” ve “makale/ek materyal hatasız derlendi” gibi derleme iddialarını bu salt-okunur incelemede yeniden üretmedim. Kaynak denetimindeki SCImago bağlantılarını da ayrıca tek tek açıp doğrulamadım.

## 4. Somut öneriler

**Ö1 — Ek materyal atıfları sıralı ve tutarlı görünüyor.** Ana metindeki S1–S8 tabloları, ek materyaldeki sekiz `generated/tab_*` girdisinin sırasıyla eşleşiyor. Fig. S1 TRG-Net şeması, Fig. S2 fark grafiği, Fig. S3 ölçüt duyarlılığı grafiği olarak sıralanmış; atıflar bu sırayla uyumlu.

**Ö2 — K1’deki altı transfer vakasını yeniden saydım.** T4’te persistence hariç DKASC-eğitimli modeller içinde en yüksek hata: SG1–1s xLSTM 27,16; SG1–4s xLSTM 26,88; SG2–1s xLSTM 16,95; SG2–4s xLSTM 25,96; SG6–1s xLSTM 13,54; SG6–4s Mamba 20,87. Dolayısıyla “beşinde xLSTM” doğru.

**Ö3 — Kayıtlar doğru commit’i ve temiz çalışma ağacını gösteriyor.** `results/paper/figures/` altındaki şekil meta kayıtlarında `git_head` d269f23 ve `worktree: clean`; `results/tests/linux-cpu.xml.meta.json` da aynı commit’i, temiz çalışma ağacını ve 161 testi kaydediyor.

**Ö4 — Sunuş değişikliği genel olarak uygulanmış.** Özet, giriş katkıları ve sonuçlar karşılaştırmalı çerçevede; TRG-Net “Combinations of the experts” altında bir paragraf. README’de model karşılaştırmasıyla açılıyor ve TRG-Net’in planlı testi açıkça işaretleniyor. Kalan sunuş sorunu, ön yazıdaki uygulayıcı önerisi ve Şekil 1 zamanlama açıklaması.

**Ö5 — Bulguların sunuluşundaki önemli dürüstlük ayrımı korunmuş.** Protokol; ölçüt ve planlı testin önceden sabitlendiğini, karşılaştırma havuzunun doğrulama skorları görüldükten sonra kurulduğunu ve diğer analizlerin keşifsel olduğunu açıkça ayırıyor. Planlı testin olumsuz sonucu sayılarla ana metinde yer alıyor; ayrıntı tabloları ve şekli ek materyalde. Bu açıklamalar gereksiz tekrardan çok, farklı bölümlerde yöntem ve sonuç bağlamını sağlıyor.

ONAY: hayır