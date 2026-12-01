# Karar kaydı

Makalenin sonucunu etkileyen kararlar, sonuçlar görülmeden önce buraya tarihiyle yazılır. Sonradan değişen bir karar silinmez; altına yeni tarihli satır eklenir.

## 1. State Grid'in kullanımı — 21 Kasım 2026

- Rejim eşikleri DKASC eğitim bölümünün 50. ve 75. yüzdelikleri (0,014 / 0,073); her veri setine değiştirilmeden uygulanır.
- State Grid iki biçimde raporlanır: (a) tekrar: yöntem, DKASC'de kilitlenen ayar ve eşiklerle her istasyonun kendi eğitim bölümünde yeniden eğitilir; (b) transfer: DKASC'de eğitilen modeller yeniden eğitilmeden uygulanır.
- İstasyonun kendi yüzdelikleri ve mutlak 0,05 / 0,10 eşikleri yalnızca duyarlılık analizidir.

## 2. Birincil ölçüt ve ana iddia — 21 Kasım 2026

Bu karar, hiçbir derin modelin, TRG-Net'in ya da rakip birleştirme yöntemlerinin sonucu görülmeden verildi. O ana kadar yalnızca persistence, smart persistence ve LightGBM sonuçları vardı. İlk sürüm GPT incelemeleri 8 ve 9'dan sonra aynı gün netleştirildi (`incelemeler/yanit-8.md`, `incelemeler/yanit-9.md`); bu netleştirmeler de sonuç görülmeden yapıldı.

### 2.1 Ölçüt

- **Birincil ölçüt:** geçiş pencerelerinde nRMSE, 1 saat (h = 4 adım) ve 4 saat (h = 16 adım) ufkunda, DKASC test bölümünde.
- **nRMSE:** kapasiteye bölünmüş güçte RMSE × 100, yani kapasitenin yüzdesi. DKASC kapasitesi, eğitim bölümündeki gücün 99,9. yüzdeliği.
- **Geçiş penceresi satırları:** test bölümündeki tahmin anları t için (1) t ve t + h gündüz, (2) t ve t + h aynı bölümde, (3) t ve t + h anlarında rejim tanımlı, (4) rejim(t + h) ≠ rejim(t). Rejimler karar 1'deki DKASC eşikleriyle.
- **Ortak satır kümesi:** test skorlarından bağımsız olarak, yalnızca veriye göre tanımlanır: yukarıdaki dört koşulu sağlayan ve hedef ile ortak giriş penceresinin (uzunluğu, eğitimden önce notebook ayarında sabitlenir) bütün girdileri sonlu olan satırlar. Her model bu satırların hepsine tahmin üretmek zorundadır; bir modelin bu satırlarda tahmin üretememesi düzeltilecek bir hatadır, satır atılmaz. Persistence ve smart persistence de aynı satırlarda puanlanır. *Açıklama (24 Kasım 2026, satırlar ilk kez puanlanmadan önce):* "Girdiler sonlu", ölçülen serilerin (güç, GHI, DHI, sıcaklık, nem) 24 saatlik pencerede baştan sona sonlu (NaN ya da ±sonsuz olmayan) olması demektir. Açık gök indeksi k bu listede değildir: gece tanımsızdır ve gündüz GHI ölçülmüşse hep tanımlıdır. Böylece doğrulama bölümünde geçiş satırlarının DKASC'de yaklaşık %1'i, State Grid 6'da %10'u dışarıda kalır (`pvtr/scoring.py`). Bu açıklama yazılmadan önce eğitim özetlerindeki doğrulama skorları (bütün satırlarda) görülmüştü; ortak satırlarda puanlama bundan sonra yapıldı; rakip seçimi, havuzun tamamı puanlanınca yapılacak. Test bölümü aynı satır kuralıyla, değiştirilmeden puanlanır; makale bu açıklamanın ne zaman yazıldığını belirtir (inceleme 15).

### 2.2 Rakip ve ana iddia

- **Rakip havuzu:** B1a, B1b, B2, statik topluluk ve tek başına çalıştırılan her model (xLSTM, Mamba, TimeXer, PatchTST, iTransformer, CNN-BiLSTM-Attention, TCN-BiLSTM, LightGBM, DLinear, Chronos-2, smart persistence). PatchTST ve iTransformer 22 Kasım 2026'da, hiçbir derin model sonucu görülmeden eklendi; havuzu yalnızca genişletir, testi zorlaştırır.
- **En güçlü rakip:** her ufuk için ayrı seçilir: DKASC doğrulama bölümünde, üç tohumun ortalama tahmininden hesaplanan geçiş penceresi nRMSE'si en düşük olan. Tolerans yoktur; yalnızca değerler birebir eşitse doğrulama tüm gündüz nRMSE'si düşük olan, o da eşitse yukarıdaki listede önce gelen seçilir. Seçim, test sonucu hesaplanmadan bir dosyaya yazılır (`results/selection/rival.json`, kanıt kaydıyla). Derin modellerin test tahminleri etiketsiz saklanır (`test_forecasts.npz`: yalnızca tahmin, satır ve zaman); etiketler puanlama adımında ham veriden yeniden üretilir. `load_test_forecasts()` test tahminlerini, seçim dosyası doğrulamada seçildiğini söyleyip her ufuk için rakibi adlandırmadıkça ve kanıt kaydı katı kontrolden geçmedikçe açmaz (22 Kasım 2026, incelemeler 13 ve 14). Bu, yanlışlıkla erken açmaya karşı prosedürel bir korumadır, erişim denetimi değildir: dosya doğrudan okunabilir. Kuralın kendisi bu belgedir.
- **Ana iddia (bileşik)** *(25 Kasım 2026: ana iddia karar 4'e taşındı; bu iddia ikincil ve betimsel olarak raporlanır)*: "DKASC testinde, her iki ufukta da TRG-Net'in geçiş penceresi nRMSE'si en güçlü rakipten düşüktür." Her ufukta tek yönlü test yapılır (H0: TRG-Net nRMSE ≥ rakip nRMSE), α = 0,05. İddia yalnızca iki ufkun ikisinde de H0 reddedilirse desteklenir (kesişim-birleşim testi). Bu nedenle bu bileşik iddia için çoklu karşılaştırma düzeltmesi gerekmez; ufuk başına ya da başka alt kümeler için ayrı bir üstünlük iddiası kurulmaz, onlar yalnızca betimsel raporlanır.
- **Etki büyüklüğü:** göreli azalma % = 100 × (1 − nRMSE_TRG / nRMSE_rakip), %95 güven aralığıyla.

### 2.3 Koruma şartı (genel performans kötüleşmemeli)

- Tüm gündüz nRMSE'sinde TRG-Net / rakip oranının %95 tek yönlü bootstrap üst sınırı **1,02'nin altında** olmalı (en fazla %2 kötüleşme, non-inferiority), her iki ufukta da.
- Marj bir yargıdır, bağımsız bir ölçüte dayanmaz. Gerekçesi: geçiş pencereleri DKASC test satırlarının yaklaşık %26 (1 saat) ve %37'si (4 saat; LightGBM baseline'ının ortak satır kümesinde); geçişlerde anlamlı bir kazanç, genelde %2'den büyük bir kayıpla ödeniyorsa yöntem pratikte işe yaramaz. Proje sahibi %2'yi üst sınır olarak onayladı (21 Kasım 2026). Güven aralığı her durumda raporlanır; duyarlılık için %1 ve %3 marjlarındaki sonuç da verilir, ama karar %2'ye göre verilir ve sonuç görüldükten sonra değiştirilmez.
- Ana iddia sağlanır ama koruma şartı sağlanmazsa sonuç "geçişlerde kazanç, genelde kayıp" olarak raporlanır; ana iddia desteklenmiş sayılmaz.

### 2.4 Çıkarım

- **Ana yöntem: iki aşamalı blok bootstrap.** Blok, test bölümünün bir takvim günüdür ve o günün bütün satırlarını birlikte taşır. Her tekrarda test günü sayısı kadar gün yerine koyarak çekilir. Tohumlar eşleştirilir: her tekrarda üç tohum indeksinden biri çekilir ve bütün modellere aynı indeks uygulanır (her model 0, 1, 2 indeksli tohumlarla eğitilir). 10 000 tekrar; yüzdelik güven aralığı. İstatistik: nRMSE farkı (geçiş pencerelerinde) ve nRMSE oranı (tüm gündüzde).
- **Sınırlar:** Güven aralıkları gözlenen üç tohuma ve test günlerine koşulludur; üç tohum, tohum dağılımını güvenilir biçimde tahmin etmeye yetmez ve tekrar sayısını artırmak bunu düzeltmez. Günlerin bağımsız çekilmesi ardışık günler arasındaki bağımlılığı korumaz.
- **Duyarlılık:** (1) ardışık 3 günlük hareketli bloklarla aynı bootstrap; (2) GPU süresi yeterse TRG-Net ve seçilen rakip için 5 tohum (22 Kasım: uzun eğitimler Kaggle'ın ücretsiz GPU'larında, kısa işler dizüstünde; kararın içeriği değişmedi); (3) tohum başına farklar ayrı ayrı.
- **İkincil: Diebold–Mariano.** Kayıp farkı dₜ = (e²_TRG − e²_rakip) × 1[geçiş] tüm test serisi üzerinde, zaman sırası korunarak hesaplanır; HLN düzeltmesi ve HAC varyansı kullanılır. h − 1 gecikmesinin yeterli olduğu gösterilmediği için sonuç h − 1, 2h ve Newey–West otomatik bant genişliğiyle verilir. Tohum ortalaması tahminlere uygulanır; ana çıkarım değildir.

### 2.5 State Grid ve yorum sınırları

- State Grid'de aynı ölçütler hesaplanır ve her istasyon ve ufuk için olduğu gibi raporlanır; State Grid bir başarı şartı değildir.
- Baseline sonuçları (LightGBM) geçişlerin DKASC'de yaklaşık %22 daha zor, State Grid'de ise belirgin biçimde zor olmadığını gösteriyor. Bu yalnızca LightGBM için geçerli bir betimlemedir; ana iddianın gerekçesi ya da beklenen kazancın kanıtı olarak sunulmaz.

## 3. Kaynak kuralı ve mimari makaleleri — 21 Kasım 2026

- "Bütün kaynaklar Q1–Q2 dergi olmalı; derleme ve arXiv yok" kuralı, ilgili çalışmalar bölümüne ve literatüre dayanan iddialara uygulanır.
- İstisna (proje sahibinin kararı): kullanılan bir modelin orijinal makalesi, nerede yayımlandıysa ona atıf yapılır. Bu, xLSTM (NeurIPS 2024), TimeXer (NeurIPS 2024) ve Mamba (arXiv 2023; hakemli yayın yeri doğrulanamadı) için geçerlidir; ileride kullanılan başka bir mimari için de aynı kural uygulanır.
- Her mimarinin yanına, mümkünse onu PV tahmininde kullanan bir Q1–Q2 dergi makalesi de eklenir.
- Çeyrek, SCImago 2025'te derginin en iyi kategorisine göre değerlendirilir; makaledeki kaynak denetim tablosunda yıl, kategori ve çeyrek yazılır.
- Veri kaynakları (örneğin DKASC web portalı) kaynakçada değil, veri erişim notunda verilir.

## 4. Ana iddianın yeniden tanımlanması — 25 Kasım 2026

**Karar (proje sahibi):** makalenin ana iddiası, önerilen birleşimin (TRG-Net) birleştirdiği modellerin hatasını anlamlı ölçüde düşürüp düşürmediğidir. Başka modelleri geçmek bir başarı şartı değildir. Bu, proje sahibinin Ekim'de belirttiği amaçla uyumludur ("rakiplerle yarışmak değil, literatürdeki bir boşluğa yeni bir mimariyle cevap vermek") ve bir arkadaşının önerisiyle netleşti. 2.2'deki ana iddia ikincil ve betimsel bir analize dönüşür; 2.1, 2.3, 2.4 ve 2.5 karşılaştırılan model değişerek aynen geçerlidir.

**Ne zaman, neyi görmüşken:** 25 Kasım 2026'da. Görülmüş olanlar: 96 tek başına eğitimin doğrulama skorları (`results/validation_scores.csv`) ve DKASC ile State Grid 1'de üç uzmanın basit ortalamasıyla her satırda en iyi uzmanın doğrulama skorları (sohbette hesaplandı, dosyaya yazılmadı). Hiçbir modelin test bölümü açılmadı; TRG-Net, B1a, B1b, B2 ve statik topluluk henüz eğitilmedi. Bu yüzden yeni ana iddia "önceden belirlenmiş" sayılmaz; makale bunu açıkça yazar ve eski ana iddianın sonucunu da raporlar.

- **Bileşen havuzu** (bu sırayla; sıra yalnızca birebir eşitlikte kullanılır): xLSTM, Mamba, TimeXer (her biri tek başına); xLSTM+Mamba, xLSTM+TimeXer, Mamba+TimeXer (her ikilinin tohum ortalaması tahminlerinin eşit ağırlıklı ortalaması; 25 Kasım'da eklendi); statik topluluk (A: üç uzmanın doğrulama ağırlıklı ortalaması); B1a; B1b; B2. C, C-ramp, no-BCE kontrolü ve Oracle havuzda değildir; ablasyon olarak raporlanır.
- **Karşılaştırılan model:** her ufuk için bileşen havuzunun en güçlüsü, 2.2'deki seçim kuralıyla seçilir: DKASC doğrulama bölümü, tohum ortalaması tahmini, geçiş penceresi nRMSE'si, tolerans yok; birebir eşitlikte tüm gündüz nRMSE'si, sonra havuz sırası. Seçim, test açılmadan, 2.2'deki en güçlü rakiple birlikte aynı dosyaya yazılır (`results/selection/rival.json`).
- **Ana iddia (bileşik):** "DKASC testinde, her iki ufukta da TRG-Net'in geçiş penceresi nRMSE'si bileşen havuzunun en güçlüsünden düşüktür." Her ufukta tek yönlü test, α = 0,05, kesişim-birleşim; etki büyüklüğü 2.2'deki gibi. 2.3'teki koruma şartı (tüm gündüzde en fazla %2 kötüleşme) bu karşılaştırılan modele göre uygulanır. Çıkarım 2.4'teki gibi.
- **İkincil, betimsel (başarı iddiası kurulmaz):** (a) TRG-Net'in bileşen havuzundaki her üyeyle ayrı ayrı karşılaştırılması: göreli azalma, %95 güven aralığı ve Holm düzeltmeli p değerleri. (b) 2.2'deki eski ana iddia: TRG-Net'e karşı bütün modellerin havuzundaki en güçlü rakip; aynı yöntemle hesaplanır ve sonucu ne olursa olsun raporlanır.
- **State Grid:** aynı ölçütler, 2.5'teki gibi betimsel.
- **Makalede sunuluşu** (inceleme 16, K1): bu ana analiz, doğrulama sonuçları görüldükten sonra ve test açılmadan yeniden tanımlanmış bir analiz olarak sunulur; "önceden belirlenmiş" ya da doğrulayıcı (confirmatory) bir hipotez testi gibi gösterilmez. Yöntem bölümü değişikliğin tarihini ve o sırada neyin görüldüğünü yazar. 21 Kasım'daki eski ana iddianın (2.2) sonucu, ne çıkarsa çıksın, aynı yöntemle raporlanır.

## 5. TRG-Net'in ayrıntıları ve λ seçimi — 25 Kasım 2026

**Ne zaman, neyi görmüşken:** 25 Kasım 2026'da. Henüz TRG-Net, no-BCE kontrolü, Oracle, statik topluluk, B1a, B1b, B2, C ve C-ramp'in hiçbir sonucu yok. Görülmüş olanlar karar 4'tekiler: tek başına modellerin doğrulama skorları, uzman hatalarının korelasyonu (0,87–0,98) ve her satırda en iyi uzmanı seçmenin doğrulama skoru (DKASC 1 saat geçiş nRMSE'si 5,27, en iyi tek uzman 6,28). Teklifte (21–22 Kasım) sabitlenenler değişmedi: 96 adımlık pencere, üç dal, risk başlığının 1 saat ve 4 saat çıktıları, 15 dakikada kapının yalnızca kodlayıcı durumunu görmesi, kayıp = üç ufkun eşit ağırlıklı MSE ortalaması + λ × iki risk çıktısının BCE ortalaması, hiçbir gradyanın durdurulmaması. Bu karar teklifte açık kalanları sabitler (`pvtr/deep/trgnet.py`, `pvtr/deep/trg_rules.py`).

- **Dallar:** `pvtr/deep/experts.py`'deki xLSTM, Mamba ve TimeXer, tek başına eğitimlerdeki boyutlarıyla; her birinin ortak biçimde kendi çıkış katmanı var. Rastgele başlangıç ağırlıklarından, birlikte eğitilirler; tek başına eğitimlerin ağırlıkları kullanılmaz.
- **Ortak kodlayıcı:** aynı 96 adımlık pencere üzerinde tek katmanlı, 64 birimlik bir GRU. Son durumu bilinen gelecek vektörüyle birleşir; bu, kodlayıcı durumu e'dir. Risk başlığı ve kapı e'yi paylaşır, dallar kullanmaz. Bu yüzden BCE'nin gradyanı dallara ulaşmaz; tahmin kaybının gradyanı ise kapı üzerinden risk başlığına ulaşır.
- **Risk başlığı:** e → 64 birim (GELU) → 2 logit; p̂ = sigmoid.
- **Kapı:** her ufuk için ayrı bir ağ: 15 dakikada [e], 1 saat ve 4 saatte [e, p̂(t, h)] → 32 birim (GELU) → 3, softmax. Tahmin, dal tahminlerinin bu ağırlıklarla toplamı.
- **Eğitim:** uzmanlarla aynı: AdamW, öğrenme hızı 10⁻³, ağırlık azaltma 10⁻⁴, yığın 128, gradyan kırpma 1, en çok 60 dönem, sabır 8, tohumlar 0, 1, 2. Erken durma yalnızca doğrulama tahmin kaybına (üç ufkun MSE ortalaması) göre; BCE bu ölçüte girmez, böylece farklı λ'lı eğitimler aynı ölçütle durur.
- **λ:** adaylar 0,001, 0,01 ve 0,1. Gerekçe: güç MSE'si (kapasiteye bölünmüş gücün karesi) yaklaşık 0,002–0,006, hiçbir şey bilmeyen bir sınıflandırıcının BCE'si yaklaşık 0,6. λ = 0,01'de iki terim aynı büyüklükte; diğer iki aday bir kat altında ve üstünde. Seçim DKASC doğrulamasında yapılır: üç tohumun ortalama tahmininin ortak satırlardaki (2.1) 1 saat ve 4 saat geçiş penceresi nRMSE'lerinin ortalaması en düşük olan aday seçilir. Tolerans yoktur; birebir eşitlikte küçük λ seçilir. Seçim, State Grid'deki TRG-Net eğitimlerinden ve karşılaştırılan modelin seçiminden önce, kanıt kaydıyla dosyaya yazılır (`scripts/select_lambda.py` → `results/selection/lambda.json`). State Grid'de ve Oracle'da bu λ kullanılır. Seçilmeyen adayların eğitimleri silinmez; duyarlılık olarak raporlanır.
- **No-BCE kontrolü:** λ = 0; geri kalan her şey aynı. Dört veri setinde, üç tohumla.
- **Oracle:** kapı 1 saat ve 4 saatte p̂ yerine gerçekleşen etiketi y(t, h) alır; etiketin tanımsız olduğu satırlarda p̂'yi. Seçilen λ ile, DKASC'de üç tohumla; State Grid'de zaman kalırsa. Kullanılabilir bir model değildir, bir üst sınırdır: test tahminleri test etiketleriyle üretilir, bu yüzden makalede yalnızca üst sınır olarak geçer.
- **Kapı tanıları:** doğrulama ve test için her örnekte p̂, kapı ağırlıkları ve dal tahminleri saklanır. Çökme tanımı: bir dal, örneklerin yarısından fazlasında ağırlığın 0,9'undan fazlasını alıyorsa. Kapı çökerse ana iddia yine bu tanımdaki TRG-Net ile test edilir. Yük dengeleme terimi ancak ayrı bir ablasyon olarak denenebilir ve ayrı raporlanır. Teklifteki "gerekirse yük dengeleme" ifadesi bununla daraltıldı.
- **Kaggle oturumları:** 3. oturum: DKASC'de üç λ adayı ve no-BCE kontrolü (4 × 3 = 12 eğitim). λ seçimi proje bilgisayarında, içe almadan sonra yapılır. 4. oturum: seçilen λ ile State Grid 1, 2 ve 6'da TRG-Net ve no-BCE kontrolü, DKASC'de Oracle. Yalnızca bu plandaki adlar eğitilebilir: λ ızgaradan ya da 0 (`planned_name`; inceleme 16, E3).
- **İki dallı sürüm** (proje sahibinin isteği, 25 Kasım 2026, inceleme 16'dan sonra): üç dallı eğitimler DKASC doğrulamasında puanlandıktan sonra, bir uzman çifti üzerinde iki dallı bir TRG-Net denenebilir (`trgnet-<a>+<b>-l<λ>`; yapı aynı, yalnızca dal sayısı farklı). Denenip denenmeyeceği, hangi çiftle ve hangi sürümün TRG-Net sayılacağı test açılmadan, yalnızca DKASC doğrulamasına bakılarak kararlaştırılır ve o sırada neyin görüldüğüyle birlikte buraya yazılır. Denenen her sürüm raporlanır. Karşılaştırılan modelin havuzu karar 4'teki gibi kalır (üç uzman, üç ikili ortalama, statik topluluk, B1a, B1b, B2); iki sürümün bütün bileşenlerini içerdiği için sürüm seçimi testi kolaylaştıramaz.
- **Yorum sınırları** (inceleme 16, Y2–Y4, E2): TRG-Net yaklaşık 394 bin parametre taşır (tek bir uzman 109–132 bin, ikili bir ortalama iki uzman kadar). Parametre sayıları ve eğitim süreleri her sürüm için raporlanır. Bileşen havuzuna karşı bir kazanç yalnızca risk kapısına atfedilmez, çünkü mimari ve kapasite de farklıdır. Kapasitesi aynı olan karşılaştırma TRG-Net / no-BCE kontrolüdür ve yalnızca etiket gözetiminin katkısını sınar. BCE dallara değil, ortak kodlayıcıya, risk başlığına ve kapıya ulaşır; makale "geleceğin etiketiyle gözetim kapıya yardım etti" çerçevesinde yorum yapar. Doğrulama bölümü erken durma, λ, sürüm ve karşılaştırılan modelin seçiminde kullanıldığı için doğrulama skorları bağımsız başarı kanıtı sayılmaz; çıkarım test bölümünden yapılır. Oracle'ın test tahminleri test etiketleriyle üretilir; yalnızca ulaşılamaz bir üst sınır olarak, ana puanlamadan ayrı verilir.

## 6. TRG-Net'in sürümünün seçimi ve kapsam — 25 Kasım 2026, 18:10 (inceleme 17'den sonra son hali)

**Ne zaman, neyi görmüşken:** 3. Kaggle oturumundan ve λ seçiminden sonra (λ = 0,1, `results/selection/lambda.json`; adaylar 0,001, 0,01 ve 0,1 arasında en iyisi, ızgaranın kenarında). İki dallı sürümlerin hiçbir sonucu yokken. Görülenler, DKASC doğrulamasında üç tohumun ortalaması, ortak satırlar, geçiş penceresi nRMSE'si:
- Üç dallı TRG-Net (λ = 0,1): 1 saatte 6,37, 4 saatte 7,54.
- No-BCE kontrolü: 6,50 ve 7,73.
- En iyi bileşenler: 1 saatte xLSTM+Mamba ortalaması 6,27; 4 saatte xLSTM 7,55.
- 4 saatte kapı ağırlığının çoğu Mamba ve xLSTM'de; TimeXer'in ortalama ağırlığı 12 eğitimde %3–22.

Proje sahibinin kararı: iki dallı ve üç dallı sürümlerin hepsi eğitilip doğrulamada karşılaştırılacak, iyi olan seçilecek. Bu seçim, sonuçlar görüldükten sonra plana eklendi; makalede böyle yazılır. GPT danışması (inceleme 17) yaklaşımı savunulabilir buldu ve aşağıdaki netleştirmeleri istedi.

- **Sürümler (seçim havuzu):** yalnızca BCE'li sürümler. Üç dallı TRG-Net (`trgnet-l0.1`) ve üç iki dallı sürüm (`trgnet-xlstm+mamba-l0.1`, `trgnet-xlstm+timexer-l0.1`, `trgnet-mamba+timexer-l0.1`), hepsi λ = 0,1 ile. İki dallılar için λ yeniden aranmaz: bu, ortak bir λ ile mimarileri karşılaştıran sınırlı bir deneydir, her sürüm için en iyi ayar sayılmaz. No-BCE kontrolleri seçim havuzunda değildir; her sürüm için etiket gözetiminin katkısını ölçmek üzere eğitilir.
- **Yeni eğitimler:** üç iki dallı sürüm × (λ = 0,1 ve no-BCE) × üç tohum = 18 eğitim, DKASC'de (4. Kaggle oturumu). Üç dallı sürümün altı eğitimi 3. oturumda yapıldı.
- **Seçim kuralı:** ölçüt λ'nınkiyle aynı: DKASC doğrulamasında, üç tohumun ortalama tahmininin ortak satırlardaki (2.1) 1 saat ve 4 saat geçiş penceresi nRMSE'lerinin ortalaması. En düşük olan sürüm TRG-Net olur. Tolerans yoktur. Eşitlik kuralı λ'nınkinden farklıdır: birebir eşitlikte üç dallı sürüm seçilir. Seçim, State Grid eğitimlerinden, karşılaştırılan modelin seçiminden ve testin açılmasından önce kanıt kaydıyla dosyaya yazılır (`results/selection/version.json`) ve sonra değiştirilmez.
- **Sonrası:** State Grid'de (TRG-Net ve no-BCE) ve Oracle'da yalnızca seçilen sürüm eğitilir. Karşılaştırılan modelin havuzu karar 4'teki gibi kalır.
- **Testte raporlama** (inceleme 17, K2, E2): ana iddia yalnızca seçilen sürümle, karar 4'teki tek ana karşılaştırmayla test edilir; bunun için sürüm sayısına göre ek düzeltme gerekmez. Seçilmeyen sürümlerin test sonuçları betimsel ve keşifsel olarak verilir; onlardan yeni bir "en iyi sürüm" iddiası çıkarılmaz, sürümler arasında ayrı üstünlük iddiası kurulmaz (kurulursa çoklu karşılaştırma düzeltmesi gerekir).
- **Çerçeve** (inceleme 17, Y2, Ö3): makalenin iki sorusu: etiket gözetimli risk başlığının katkısı (TRG-Net / no-BCE, aynı kapasite) ve seçilen TRG-Net'in bileşen havuzuna karşı test performansı. Bileşen havuzuna karşı sonuç ne çıkarsa raporlanır; desteklenmezse desteklenmediği açıkça yazılır. Doğrulamadaki farklar kanıt gibi sunulmaz.
- **λ ızgarası:** genişletilmiyor. 0,1'in yalnızca üç aday arasında en iyisi olduğu ve daha büyük değerlerin denenmediği sınırlılık olarak yazılır. Genişletme ileride gündeme gelirse, test açılmadan, tarihli yeni bir kararla ve dört sürüme birden uygulanarak yapılır (inceleme 17, E4, Ö4).
- **Sınırlılık** (inceleme 17, E3): seçimler üç tohumun ortalamasıyla yapılıyor; testteki belirsizlik de bu üç tohum ve test günleri koşuluyla veriliyor. Üç tohum, model değişkenliğinin tamamını temsil etmez.
- **Kapsam:** hiçbir şey ertelenmiyor. C ve C-ramp ablasyonları, Chronos-2 ve transfer (deney 2) yapılacak. Bu yüzden ilk taslak için hedeflenen 1 Aralık yerine gerçekçi tarih 2–3 Aralık.

## 7. Donmuş uzmanlarla birleştirmelerin ayrıntıları (A, B1a, B1b, B2, C, C-ramp) — 25 Kasım 2026, 18:50

**Ne zaman, neyi görmüşken:** karar 6'dan sonra. Henüz bu birleştirmelerin hiçbir sonucu yok, iki dallı TRG-Net'lerin de. Görülenler karar 6'dakiler. Teklifteki tanımlar (ablasyon tablosu) değişmedi. Bu karar, teklifin açık bıraktığı uygulama ayrıntılarını sabitler (`pvtr/combiners.py`, `scripts/score_combiners.py`).

- **Uzmanlar:** xLSTM, Mamba ve TimeXer'in tek başına eğitimleri, donmuş. Her birleştirme tohum başına kurulur: k. tohumun birleştirmesi uzmanların k. tohum tahminlerini kullanır (testteki eşleştirilmiş tohum bootstrap'ı için). Tohum ortalaması, üç birleştirmenin ortalamasıdır.
- **Nerede öğrenilir:** uzman tahminleri yalnızca doğrulama ve test için var. Uzmanların eğitim bölümündeki tahminleri örneklem içi olacağı için kullanılmaz. Bu yüzden uzman tahmini kullanan her şey doğrulama bölümünde öğrenilir: statik ağırlıklar, B1a ve B1b'nin uzman seçimi ve B1b'nin eşiği, B2, C ve C-ramp'in regresyonu. Uzman tahmini kullanmayanlar eğitim bölümünde öğrenilir: B1a'nın eşiği, B1b'nin lojistik kapısı, C ve C-ramp'in sınıflandırıcıları.
- **Doğrulama tahminleri katlar dışından:** doğrulama günleri sırayla 5 eşit bloğa bölünür. Her bloğun tahmini, diğer 4 blokta öğrenilmiş birleştirmeden gelir. Böylece doğrulamada öğrenilen birleştirmeler, karşılaştırılan modelin seçiminde örneklem içi skorla öne geçmez. Test tahminleri bütün doğrulama bölümünde öğrenilmiş birleştirmeden gelir ve ancak `results/selection/rival.json` yazıldıktan sonra üretilir.
- **Satırlar:** her ufuk ayrı. Öğrenme ve puanlama, 2.1'in ortak satırlarında (tüm gündüz alt kümesi) yapılır.
- **A, statik topluluk:** üç uzmanın ağırlıklı ortalaması; ağırlıklar uzmanların öğrenme satırlarındaki MSE'sinin tersiyle orantılı.
- **B1a:** r(t) = |P(t) − P(t−3)|, yani başlangıçta biten 3 adımlık, 45 dakikalık rampa. Iqbal ve ark. 5 dakikalık örneklemede 3 adımlık (15 dakikalık) rampa kullanıyor; burada adım sayısı korunuyor, süre değil (teklif). Makalede "Iqbal'in 15 dakikalık rampası" diye değil, "üç adımlık (45 dakikalık) rampa" diye anlatılır (inceleme 18, Y1). Eşik: max(eğitim bölümündeki gündüz başlangıçlarının r dağılımının 80. yüzdeliği, kapasitenin 0,02'si). Kapı kapalıyken smart persistence kullanılır. Kapı açıkken, kapının açık olduğu öğrenme satırlarında MSE'si en düşük uzman kullanılır; o satırlarda smart persistence'tan iyi değilse yine smart persistence.
- **C-ramp etiketi (B1b ve C-ramp için):** y = 1, eğer |P(t+h) − P(t)| ≥ max(eğitimdeki gündüz ufuk rampalarının 90. yüzdeliği, 0,05); yalnızca hedef gündüzse ve P(t+h) > 0,02 ise tanımlı. Ufuk başına ayrı.
- **B1b:** lojistik regresyon (standartlaştırılmış girdiler, scikit-learn varsayılanları). Eğitim bölümünde, C-ramp etiketine öğrenilir. Girdiler başlangıç anında:
  - 1 ve 3 adımlık güç değişimi;
  - açık gök indeksi k;
  - difüz oranı (DHI / GHI, GHI > 10 W/m² iken; yalnızca DKASC'de, State Grid'de DHI ölçülmüyor);
  - gücün ve GHI'nin 6 adımlık hareketli standart sapması;
  - hedef anın açık gök zarfı (Pcs(t+h) / kapasite) ve günün saati (sin, cos).

  Son madde Iqbal'in hedef anındaki güneş yüksekliği ve açık gök ışınımının yerine geçiyor: verimizde güneş geometrisi modeli yok, bu çalışmanın açık gök tanımı zarf.

  Eşik, öğrenme satırlarında F1'i en büyük yapan değer. Kapı açıkken B1a'nın uzman kuralı uygulanır, B1b'nin kendi kapı-açık satırlarında. Girdisi eksik bir satırda kapı kapalı sayılır.
- **B2 (Sarmas tarzı istifleme):** LightGBM regresyonu, ufuk ve tohum başına. Girdiler:
  - üç uzmanın tahmini;
  - 1. fazdaki LightGBM'in girdileri (`features.forecast_features`: geçmiş güç ve ışınım, sıcaklık, nem, hedef saat, hedef anın açık gök zarfı);
  - o anki rejim.

  Ayarlar sabit, erken durma yok: 300 ağaç, öğrenme hızı 0,03, 15 yaprak, yaprakta en az 50 örnek, satır ve sütun örneklemesi 0,8, `random_state` = tohum. Tahmin 0'ın altına inmez.
- **C:** B2 + 1. fazın LightGBM geçiş sınıflandırıcısının olasılığı p̂(t, h). Sınıflandırıcı `features.risk_features` ile yalnızca eğitim bölümünde öğrenilir: ağaçlar eğitim günlerinin ilk %90'ında, erken durma son %10'unda. Hiçbir doğrulama etiketi kullanılmaz; böylece doğrulamadaki katlar dışı skorlar gerçekten katlar dışıdır (inceleme 18, K1; ilk sürümde erken durma doğrulamadaydı). Yalnızca 1 saat ve 4 saatte; 15 dakikada C = B2 (TRG-Net'teki gibi).
- **C-ramp:** B2 + aynı türde, aynı şekilde öğrenilen bir LightGBM sınıflandırıcısının C-ramp etiketi için olasılığı. 1 saat ve 4 saatte; 15 dakikada C-ramp = B2.
- **Zamanlama:** bu karar `scripts/score_combiners.py` ilk kez çalıştırılmadan önce yazıldı; sonuçlarla aynı commit'e giriyor. İlk çalıştırmadan sonra iki şey değişti: (1) State Grid'de DHI olmadığı için B1b'nin difüz oranı girdisi yalnızca DKASC'de kullanılıyor (DKASC sonuçları bundan etkilenmiyor); (2) inceleme 18'in K1 bulgusuyla C ve C-ramp'in sınıflandırıcıları erken durmayı doğrulama yerine eğitim bölümünün son %10'unda yapıyor. İkincisi bir sızıntı düzeltmesi, ayar değil. Başka hiçbir ayar ön sonuçlar görüldükten sonra değiştirilmedi. Uyarlamalar (adım sayısı, açık gök zarfı, difüz oranı) makalede "aynen uygulandı" diye değil, "veri çözünürlüğüne ve mevcut ölçümlere göre uyarlandı" diye anlatılır; B1b ve C, Iqbal'in yönteminin aynısı değil, fikrinin uyarlamasıdır (inceleme 18, Y2, Y4).
- **Kayıt:** doğrulama tahminleri, öğrenilen ağırlıklar, eşikler ve uzman seçimleri dosyaya yazılır. Skorlar `results/validation_scores_combiners.csv`'ye, `results/validation_scores.csv` ile aynı sütunlarla yazılır.
- **Karşılaştırılan model** (karar 4): bileşen havuzu bu skorlar ve `validation_scores.csv` birlikte okunarak 2.2'nin kuralıyla seçilir ve `results/selection/rival.json`'a yazılır. İkincil "en güçlü rakip" (bütün modeller, Chronos-2 dahil) da aynı dosyaya yazılır. Test bundan sonra açılır.

## 8. Chronos-2'nin ayrıntıları — 25 Kasım 2026, 19:35

**Ne zaman, neyi görmüşken:** Chronos-2'nin hiçbir sonucu yokken. Teklifte "Chronos-2 zero-shot" diye geçiyor; model seçimi belgesinde chronos-forecasting 2.3.2. Bu karar ayrıntıları sabitler (`scripts/run_chronos.py`, `scripts/score_chronos.py`).

- **Model:** `amazon/chronos-2`, chronos-forecasting 2.3.2. Hugging Face'ten gerçekten indirilen sürümün (snapshot) adı özetle birlikte yazılır. Eğitim ve ince ayar yok.
- **Girdiler:** diğer modellerle aynı 96 adımlık pencere.
  - Hedef: P_pu.
  - Geçmiş eş değişkenler: penceredeki ölçülen seriler (GHI, sıcaklık, nem; DKASC'de DHI de) ve açık gök zarfı (Pcs / kapasite).
  - Gelecek eş değişken: t+1 … t+16'daki açık gök zarfı. Bu, t anında bilinir ve derin modellerin "bilinen gelecek" girdisine karşılık gelir.
  - Zaman özniteliği verilmez; Chronos-2'nin kendi zaman kodlaması var.
  - Bilgi farkı (inceleme 19, Y2): derin modellerin girdilerinde ayrıca k, gündüz bayrağı, takvim kodlamaları ve eksik güç bayrağı var. Chronos-2 makalede "ortak pencere ve ölçümler üzerinde, kendine özgü girdi gösterimiyle zero-shot kıyas" olarak tanımlanır; bu fark gizlenmez.
- **Tahmin:** 16 adımlık tahmin yapılır, bunun 1., 4. ve 16. adımları kullanılır. Nokta tahmini 0,5 kantildir ve 0'ın altına inmez.
- **Başlangıçlar:** derin modellerle aynı başlangıçlar, doğrulama ve test için. Dosyalar bir eğitimin dosyalarıyla aynı biçimde (`results/deep/<veri seti>/chronos2/seed0/`); test dosyasında etiket yok.
- **Tek tahmin:** tohum yok. Skor dosyasında "single" olarak geçer; rakip seçiminde bu tahminle yarışır (smart persistence gibi).
- **Nerede:** Kaggle'da (GPU ve internet), oturumun ayrı bir adımı olarak. Bulut ortamımız Hugging Face'e erişemediği için kod küçük, rastgele ağırlıklı bir Chronos-2 ağıyla test edildi; gerçek ağırlıklarla ilk çalıştırma Kaggle'da olacak.

## 9. Test puanlamasının ayrıntıları — 25 Kasım 2026, 20:00

**Ne zaman, neyi görmüşken:** test bölümü hiçbir model için açılmadan. Karşılaştırılan model, en güçlü rakip ve TRG-Net'in sürümü henüz dosyaya yazılmadı. Bu karar 2.2–2.4'ün uygulamasını sabitler (`pvtr/stats.py`, test puanlama betiği).

- **Satırlar:** 2.1'in kuralı, değiştirilmeden test bölümünde: tüm gündüz ve geçiş penceresi alt kümeleri, ufuk başına.
- **Modeller:**
  - TRG-Net: `results/selection/version.json`'daki sürüm.
  - Karşılaştırılan model ve en güçlü rakip: `results/selection/rival.json`'dan.
  - Puanlama betiği bu seçimleri skor dosyalarından kuralla yeniden hesaplar; dosyadakiyle aynı değilse durur (inceleme 18, K2 ve E3).
  - Tohumsuz modeller (smart persistence, Chronos-2) her tohum indeksi için aynı tahmini kullanır.
- **Nokta tahmini:** tohum başına test nRMSE'si ve onların üç tohum üzerinden ortalaması. Bootstrap da bu dünyada çalışır. Tablolardaki betimsel skorlar, doğrulamadaki gibi tohum ortalaması tahminden.
- **Ana test (2.2, karar 4):** geçiş penceresinde nRMSE farkı TRG-Net − karşılaştırılan model.
  - İki aşamalı bootstrap: test günleri yerine koyarak çekilir, tohum indeksi eşleştirilir.
  - 10 000 tekrar, rastgele sayı tohumu 20261121.
  - H0, farkın tek yönlü %95 yüzdelik üst sınırı 0'ın altındaysa reddedilir (2.4'teki yüzdelik aralık). Ana karar bu kurala göredir.
  - p değeri (inceleme 19, K1, test açılmadan): sıfıra kaydırılmış bootstrap, p = (1 + #{d* − d̂ ≤ d̂}) / (B + 1); burada d̂ farkın nokta tahmini, d* bootstrap tekrarları. Holm adımı bu p'yi kullanır. Farkın 0 ya da büyük olduğu tekrarların oranı da verilir, ama yalnızca betimseldir, p değeri değildir.
  - Göreli azalmanın %95 aralığı da verilir.
  - Gün, başlangıç anının takvim günüdür.
- **Koruma şartı (2.3):** tüm gündüzde nRMSE oranının tek yönlü %95 üst sınırı 1,02'nin altında olmalı. %1 ve %3 sonuçları da verilir.
- **Karar:** ana iddia, 1 saat ve 4 saatin ikisinde de H0 reddedilir ve ikisinde de koruma şartı sağlanırsa desteklenir (kesişim-birleşim).
- **Duyarlılık:** 3 günlük hareketli bloklarla aynı bootstrap (başlangıç günü düzgün dağılımlı, son blok kesilir); tohum başına sonuçlar ayrı ayrı.
- **İkincil:**
  - **Diebold–Mariano:** dₜ = (e²_TRG − e²_karşılaştırılan) × 1[geçiş], tüm gündüz ortak satırlarında zaman sırasıyla. Tohum ortalaması tahminlerle. HAC varyansı (Bartlett) h − 1, 2h ve Newey–West kuralı ⌊4(n/100)^(2/9)⌋ gecikmeyle; HLN düzeltmesi. Tek yönlü p.
  - **Bileşenlere karşı:** TRG-Net'e karşı her bileşen (havuzun her üyesi) aynı üstünlük testiyle. Sıfıra kaydırılmış p'ler ufuk başına Holm ile düzeltilir; betimsel.
  - **Etiket gözetimi:** TRG-Net'e karşı no-BCE kontrolü (aynı sürümün), aynı test ve koruma şartıyla, iki ufukta. Karar 6'daki ikinci soru bu.
  - **Eski ana iddia:** TRG-Net'e karşı en güçlü rakip, aynı test ve koruma şartıyla.
  - **Oracle ve seçilmeyen sürümler:** yalnızca betimsel.
  - **Etiket gözetiminin sürümler arasında tutarlılığı** (inceleme 19, Y3, Ö2): doğrulamada iki dallı sürümlerde no-BCE kontrolü BCE'li sürümden her zaman kötü değildi. Makalede dört sürüm × iki ufuk, BCE'li ve BCE'siz sonuçların hepsi bir tabloda, keşifsel olarak verilir. "BCE yalnızca üç dallı sürümde yararlı" gibi genelleyici bir iddia kurulmaz. Testte etiket gözetimine dair çıkarım yalnızca seçilen sürümle onun no-BCE kontrolünün karşılaştırmasından yapılır ve diğer mimarilere genellenmez.
- **State Grid:** aynı istatistikler istasyon ve ufuk başına, betimsel (2.5). Karşılaştırılan model ve rakip DKASC'de seçilenlerdir.
- **Uygulama notu (26 Kasım 2026, 13:30):**
  - `scripts/score_test_split.py`'nin ilk resmi çalışması (temiz commit 31e540a) bir programlama hatasıyla durdu: ikili ortalamalar `scoring.pair_average`'a yanlış biçimde veriliyordu.
  - Durduğu yer test tahminlerinin okunmasından sonra, ama hiçbir skor hesaplanmadan ve hiçbir sonuç yazılmadan önce. Hiçbir test sayısı görülmedi.
  - Düzeltme: ikili ortalamalar `scripts/score_validation.py`'deki biçimle kuruluyor (etiket etiket, tohum ortalaması dahil). Yöntemde değişiklik yok.
  - Başka bir programlama hatası kalmadığını görmek için betik doğrulama bölümünde baştan sona prova edildi (`scripts/rehearse_score_test_split.py`): testi okuyan her yer doğrulama karşılığıyla değiştirildi, hiçbir test dosyası açılmadı, prova bitti (çıkış 0). Provanın sayıları doğrulama sayılarıdır, kullanılmaz.
  - Resmi çalışma düzeltmenin commit'inde (4c09de7), bir kez yapıldı; sonuç `results/test_scores.csv` ve `results/test_inference.json`. Ana iddia desteklenmedi.
  - Sonradan fark edilen bir belge hatası: betiğin açıklaması test tahminlerinin `run_status`'tan geçtiğini söylüyor, ama `load_test_forecasts` yalnızca `check_selection`'ı denetliyor. Sonuç dosyası değişmesin diye betik değiştirilmedi; kontrol sonradan yapıldı: kullanılan 52 eğitimin hepsi `run_status`'tan geçiyor ve kayıttaki test dosyası özetleri eğitimlerin kendi özetleriyle aynı. `scripts/score_transfer.py` bu kontrolü açıkça yapar. Kontrolün makinece okunur kaydı (inceleme 22 ve 23, E2): `scripts/check_score_inputs.py results/test_inference.json` → `results/data_checks/inputs_of_test_inference.json.json` (adı: `inputs_of_` + sonuç dosyasının tam adı + `.json`). Kayıttaki test tahmini girdilerinin kümesi, seçim dosyalarından ve model listesinden yeniden kurulan beklenen kümeye birebir eşit olmalı (52 eğitim). Sonuç dosyası kaydıyla tutmalı, kayıt `--strict`'ten geçmeli.

## 10. State Grid yalnızca test verisi; transfer modelleri DHI'sız — 25 Kasım 2026, 23:00

**Ne zaman, neyi görmüşken:** test bölümü hiçbir model için açılmadan. State Grid'de eğitilmiş hiçbir modelin sonucu bir seçimde kullanılmadı; bütün seçimler (λ, sürüm, birleştirmeler, karşılaştırılan model) DKASC doğrulamasında. Proje sahibinin çalışmanın amacını netleştirmesiyle (25 Kasım akşamı): bütün eğitim ve bütün kararlar DKASC'de; başka veri setleri yalnızca DKASC'de eğitilmiş modellerin test edildiği yerler. Test veri setinin State Grid olması şart değil; yeter ki eğitimde kullanılan sütunlar onda da bulunsun.

- **Deney 1 (State Grid'de ayrıca eğitim, tekrar) makaleden çıkarıldı.** Uzmanların State Grid'deki 72 eğitimi depoda kalır, ama hiçbir sonuçta kullanılmaz ve makalede raporlanmaz. TRG-Net State Grid'de eğitilmez. Teklifteki deney 1 ve karar 2.5'in State Grid maddesi bununla değişti.
- **Deney 2 (transfer) tek State Grid deneyi.** DKASC'de eğitilmiş modeller State Grid'in test bölümünde, yeniden eğitilmeden ve hiçbir ayarı değiştirilmeden çalıştırılır.
- **DHI'sız transfer modelleri:** DHI'nın araştırma sorusu için gerekli olmadığı görüldü. Rejim ve geçiş etiketleri gücün açık gök indeksinden (k = P / zarf) gelir, LightGBM DHI kullanmaz. Derin modeller DHI'yı yalnızca DKASC'de bulunduğu için alıyordu ve faydası test edilmemişti. State Grid'de DHI yok. Bu yüzden transfer için şu modeller DKASC'de bir kez DHI'sız eğitilir: seçilen TRG-Net (üç dallı, λ = 0,1), onun no-BCE kontrolü, xLSTM, Mamba ve TimeXer. Hepsi aynı ayarlarla, üç tohumla. Girdiler: güç, GHI, sıcaklık, nem ve bunlardan türetilenler (k, açık gök zarfı, gündüz bayrağı, takvim kodlamaları, eksik güç bayrağı).
- **DKASC'deki ana sonuçlar değişmez.** Ana iddia, kilitli seçimlerle (karar 4–9) mevcut DHI'lı modellerle test edilir; seçimler yeniden yapılmaz. DHI'sız modeller DKASC testinde de puanlanır. DHI'lı ve DHI'sız modellerin farkı, DHI'nın katkısı olarak betimsel raporlanır, sonuç ne çıkarsa çıksın.
- **Transferde karşılaştırma:** ana iddiadaki sorular DHI'sız modellerle tekrarlanır: TRG-Net ile karşılaştırılan model, TRG-Net ile no-BCE. Karşılaştırılan model, DKASC'de seçilmiş olanın (`rival.json`) DHI'sız karşılığıdır; ikili ortalamaysa onun DHI'sız bileşenlerinden kurulur. Önce DKASC testinde, sonra her State Grid istasyonunda puanlanır. Chronos-2 zero-shot da aynı satırlarda puanlanır. Bütün istatistikler karar 9'daki gibidir; State Grid sonuçları betimsel, bir başarı şartı değil.
- **Işınım girdisi (26 Kasım sabahı düzeltildi, aynı gün inceleme 20 ve 21'e göre yeniden yazıldı; hiçbir transfer sonucu yokken):**
  - **Geçmiş:** bu maddenin ilk hali, yalnızca sütun adına bakarak State Grid'de "Global horizontal irradiance" sütununun kullanılacağını söylüyordu. Veri kontrolünden sonra bu değiştirildi.
  - **Tanımlar:** veri tanımlayıcısı (Chen & Xu 2022, Scientific Data 9:577, Tablo 2) "Total solar irradiance"ı (TSI) metrekare başına bütün dalga boylarındaki güneş gücü diye tanımlıyor. Ölçüm düzlemini (yatay mı, panel düzlemi mi) belirtmiyor. "Global horizontal irradiance"ı yatay yüzeye gelen kısa dalga ışınım diye tanımlıyor. Elimizdeki dosyalar tanımlayıcının Tablo 5'indeki ortalama ve en büyük değerleri aynen veriyor; yani belgelenen dosyalar bunlar.
  - **Veri kontrolü** (`scripts/check_sg_irradiance.py` → `results/data_checks/sg_irradiance.json`; güç değeri okunmaz). En yüksek ortalamalı saatteki ortalamalar (W/m², istasyon 1 / 2 / 6):
    - TSI: 906 / 575 / 838. DKASC'nin GHI'sı 940 (eğitim bölümü).
    - GHI adlı sütun: 216 / 264 / 136. Tanımlayıcının Tablo 5'ine göre en büyük değerleri 989 / 562 / 296 (TSI'nınki 1359 / 1042 / 1365).
    - Bu sütunun TSI'ya oranının gündüz satırlarındaki medyanı, en parlak ve en sönük çeyrek günde: istasyon 1: 0,13 / 0,58; istasyon 2: 0,58 / 0,54; istasyon 6: 0,13 / 0,79. Karşılaştırma için DKASC'de DHI/GHI: 0,11 / 0,46. Günlerin parlaklığı, günün gündüz TSI toplamının ±15 gün içindeki en yüksek gündüz TSI toplamına oranıdır. Bu bir bulutluluk ölçüsü değildir; mevsim etkisini tam gidermez. Oranlar yalnızca betimsel.
  - **Karar:** transferde ışınım girdisi olarak TSI kullanılır, DKASC'nin GHI'sının yerine. Bu bir **varsayımdır**: TSI'nın büyüklüğü ve gün içi seyri bir küresel ışınıma uyuyor ve tanımlayıcı, güçle en yüksek korelasyonu TSI için bildiriyor. Ama ölçüm düzlemi belgelenmemiş; TSI'nın yatay küresel ışınım olduğu iddia edilmez.
  - **GHI adlı sütun kullanılmaz.** Bu bir veri kalitesi kararıdır: sütunun tanımı doğrulanmamıştır ve ölçüm kalitesi şüphelidir (değerleri TSI'nın çok altında ve istasyonlar arasında çok farklı). Ne ölçtüğü bu veriden belirlenemez; ona DHI denmez, modeller DHI'sızdır.
  - **Kodda güvence:** `pvtr.transfer.irradiance_source` her hedefte çerçevenin TSI'sının orijinal dosyanın hangi sütunuyla birebir aynı olduğunu kontrol eder. Yalnızca "Total solar irradiance" sütunu eşleşmeli, yoksa uygulama durur. Sütun adı her transfer eğitiminin özetine ve kaydına yazılır.
  - **Makalede:** veri bölümünde ve sınırlılıklarda yukarıdaki biçimde anlatılır. Transfer sonucu bu girdi farkını da içerir.
- **Puanlama:** `scripts/score_transfer.py`, 6. oturum içe alındıktan sonra bir kez; önce doğrulama bölümlerinde prova (`--rehearse`). Seçimler dosyadakiler (önce yeniden kontrol edilir). DKASC'de ana testin ortak satırları kullanılır. Karşılaştırılan model DHI'sız üyelerinden kurulur; bir birleştirme olsaydı betik dururdu, karar 10 bunu kapsamıyor. Her uygulama, kaynak DHI'sız DKASC eğitimini ve "Total solar irradiance" sütununu adlandırmalı. Ağırlıklar depoda olmadığı için bağ ayrıca denetlenir (inceleme 22, K1): `scripts/check_transfer_weights.py` → `results/data_checks/transfer_weights.json`. Ağırlık dosyasının SHA-256'sı uygulamalarınkiyle aynı olmalı; ağırlıklar, CPU'da yüklenince kaynak eğitimin ve her uygulamanın doğrulama tahminlerini 10⁻⁴ içinde yeniden üretmeli. Puanlama bu kaydı ister.
  - **Tolerans gerekçesi** (inceleme 23, E1): 10⁻⁴, per-unit güçte kapasitenin %0,01'i. GPU ile CPU'nun float32 hesapları son hanelerde ayrılıyor; geliştirme denemesinde 10⁻⁶–10⁻⁵ görüldü. Her noktada en çok 10⁻⁴ farklı bir tahmin, nRMSE'yi en çok 0,01 yüzde puanı değiştirir; bu, makalede tartışılan en küçük model farkının onda biri. Farklı ağırlıklar 10⁻² ve üstü fark verir. Çıktılar `results/transfer_scores.csv` ve `results/transfer_inference.json`. State Grid sonuçları betimsel.
- **Uygulama:** `pvtr/transfer.py`, `scripts/run_transfer.py` (Kaggle planında `transfer`). DKASC çerçevesinden DHI sütunu, pencereler kurulmadan önce çıkarılır; geri kalan her şey ana DKASC eğitimleriyle aynıdır (aynı betikler, ayarlar, tohumlar). DHI'sız DKASC eğitimleri `results/deep/dkasc-nodhi/`'a, State Grid uygulamaları `results/deep/<istasyon>-transfer/`'a yazılır. Uygulamada hiçbir şey hedefte öğrenilmez. Pencere sütunları kaynakla aynı değilse uygulama reddedilir. Chronos-2 hedeflerde zero-shot çalışır.
- **Takvim:** gerçekçi ilk taslak tarihi 2–3 Aralık.

## 11. Keşifsel analizler, tablolar ve şekiller (26 Kasım 2026, test bölümleri açıldıktan sonra)

- **Durum:** DKASC testi (karar 9) ve transfer (karar 10) birer kez puanlandı. Bu karardaki her şey sonuçlar görüldükten sonra yazıldı. Planlanan sonuçların hiçbirini değiştirmez.
- **Keşifsel karşılaştırmalar** (`scripts/exploratory_comparisons.py` → `results/exploratory_test.json`):
  - Soru: hibrit modeller tek modelleri ve güçlü basit yöntemleri geçiyor mu, yönlendirme ne kadar pay bırakıyor?
  - "En iyi hibrit" ve "en iyi tek model" test bölümünde değil, **doğrulama bölümünde** kural 2.2 ile seçilir; havuzlar sabittir. Hibritler: üç eşit ağırlıklı ikili ve karar 7'nin altı birleştirmesi. Tek modeller: kayıttaki sekiz derin model ve LightGBM. TRG-Net dosyadaki sürümdür.
  - Karşılaştırmalar (ufuk başına): en iyi hibrit, en iyi tek modele, smart persistence'a ve Chronos-2'ye karşı; TRG-Net, en iyi tek modele, smart persistence'a, Chronos-2'ye ve LightGBM'e karşı; Oracle, TRG-Net'e karşı.
  - Karar 9'un istatistikleri kullanılır. Holm, bir ufkun sekiz karşılaştırması içinde uygulanır.
  - Makalede hepsi "keşifsel, test açıldıktan sonra" diye işaretlenir ve ana iddia olarak sunulmaz.
  - **Raporlama kuralı** (inceleme 24'ten sonra; sonuçlar görüldükten sonra belirlendi, önceden belirlenmiş bir doğrulayıcı test değildir):
    - Keşifsel bir karşılaştırmaya "anlamlı" denmesi için iki ölçüt birlikte sağlanmalı: yüzdelik üst sınır < 0 **ve** Holm düzeltmeli p < 0,05 (`superior (both)`, T7).
    - İki ölçüt bootstrap dağılımı çarpıksa ayrışabilir. Üst sınır yüzdelik yöntemdir. p, basic bootstrap p-değeridir: d = A − B, d* bootstrap tekrarları; sıfır sınırına kaydırılan tekrarlar d* − d̂ üzerinden tek yönlü p = (1 + #{d* − d̂ ≤ d̂}) / (B + 1) (yani d* ≤ 2d̂). Kod ve karar 9 bu tanımı kullanır; inceleme 25 formülün doğru olduğunu kabul etti. Örnek: 1 sa en iyi hibrit – en iyi tek model için d̂ = −0,28; %95 aralık [−0,70; 0,00], yani sol kuyruk uzun; üst sınır −0,03, p = 0,08.
    - Makalede ikisi de verilir. Planlanan ana kararlar karar 9'daki gibi kalır.
  - **Oracle karşılaştırması:** gerçek geçiş etiketlerini kullanan, geriye dönük, tanısal bir karşılaştırmadır; tahmin anında uygulanamaz. Bu belirli kapı düzeninin etiketlerle ne yaptığını gösterir. Olası bütün yönlendirmelerin üst sınırı değildir; böyle sunulmaz (inceleme 25; T7'de not sütunu).
- **Tablolar ve şekiller:** `scripts/make_paper_tables.py` (`results/paper/tables/`, `results/paper/tables.md`) ve `scripts/make_paper_figures.py` (`results/paper/figures/`). Bunlar yalnızca sonuç dosyalarını okur; hiçbir şeyi yeniden hesaplamaz ve hiçbir seçim yapmaz. Elle düzeltilmez.
- **Ek (27 Kasım 2026): ikili hibritler kendi bileşenlerine karşı** (`scripts/pairwise_hybrids.py` → `results/exploratory_pairwise.json`):
  - **Soru:** iki modeli birleştirmek, birleştirilen modellerin her birinin hatasını düşürüyor mu? Soruyu proje sahibinin danıştığı bir arkadaş önerdi.
  - **Aile, hiçbir sonuç hesaplanmadan bu satırda sabitlendi:** üç eşit ağırlıklı ikili ortalama (xLSTM+Mamba, xLSTM+TimeXer, Mamba+TimeXer) ve dosyadaki λ ile üç iki dallı TRG-Net. Her biri, iki bileşeninin (tek başına uzmanlar) her birine karşı, 1 sa ve 4 sa: 6 × 2 × 2 = 24 karşılaştırma.
  - **İstatistik:** karar 9'unkiler; ana testin ortak satırları. Holm 24 karşılaştırmanın hepsi üzerinde. "Anlamlı" için iki ölçüt birlikte gerekir (yukarıdaki raporlama kuralı).
  - **Bilinenler ve seçim yasağı:** tohum ortalamalı tahminlerin nokta değerleri (T1) zaten görülmüştü; anlamlılık hesaplanmamıştı. Testte iyi çıkan bir hibrit "bizim modelimiz" diye seçilmez; ailenin tamamı raporlanır.
  - **Prova:** betik önce doğrulama bölümünde prova edilir, sonra test bölümünde temiz commit'te bir kez çalıştırılır.
  - **Çalıştırma (27 Kasım 2026):** doğrulamada prova edildi; inceleme 26 betikte hata bulmadı. Test bölümünde 9af695d'nin temiz kopyasında bir kez çalıştırıldı. Sonuç: 24 karşılaştırmanın 1'i iki ölçütü sağladı (1 sa, Mamba+TimeXer ortalaması TimeXer'e karşı). Hiçbir hibrit iki bileşenini birden anlamlı biçimde geçmedi.

## 12. λ ızgarasının keşifsel genişletilmesi (28 Kasım 2026, test bölümleri açıldıktan sonra; hiçbir yeni eğitim yapılmadan yazıldı)

- **Neden:** karar 5'in ızgarasında (0,001; 0,01; 0,1) seçilen λ = 0,1 ızgaranın ucunda. Doğrulama ölçütü 0,001 → 0,01 → 0,1 boyunca düzenli azalıyordu: 1 sa 6,43 → 6,40 → 6,37; 4 sa 7,75 → 7,64 → 7,54 (`results/selection/lambda.json`). Daha büyük bir λ'nın denenmemiş olması, test açıldıktan sonra fark edilen bir açık.
- **Eğitim:**
  - İki yeni değer: λ = 0,3 ve λ = 1,0.
  - Yalnızca üç dallı TRG-Net, DKASC, tohum 0, 1, 2. İki dallı sürüm, Oracle ve transfer yok.
  - Karar 5'in eğitim ayarları, hiçbir değişiklik olmadan.
  - **Yalnızca yeni dosyalarla:** `pvtr/deep/trg_extra.py` (`EXTRA_LAMBDAS`, `planned_extra`, `run_trg_extra`) ve `scripts/train_trgnet_extra.py`.
    - `trg_rules.py`, `trgnet.py`, `train_trgnet.py` ve `kaggle_session.py` değişmez. Daha önceki her eğitimin kaydı bu dosyaların özetlerini içeriyor; bunlardan biri değişirse o kayıtların hepsi `--strict` kontrolünden kalır (28 Kasım'da denendi, geri alındı).
    - `run_trg_extra`, her eğitimin kendi yeni sürecinde `planned_name`'i genişletip `run_trg`'yi olduğu gibi çağırır.
  - **Nerede:** Kaggle oturum betiği değiştirilemediği için 6 eğitim proje bilgisayarında (RTX 4050 Laptop GPU, Windows, torch 2.11) yapılır, tek tek.
    - Diğer TRG-Net eğitimleri Kaggle'da (2× T4, Linux) yapıldı. Aynı tohum aynı başlangıç ağırlıklarını verir, ama donanım ve yazılım ortamı farklı. Bu fark sonuçlarda sayısal fark yaratabilir; büyüklüğü ölçülmedi. Her eğitimin kaydında donanım, işletim sistemi, Python ve torch sürümleri yazılı. (İnceleme 28, Y1)
  - **Yapıldı (28 Kasım 2026):**
    - 6 eğitimin 6'sı bitti, 15:37–18:19, 2,70 saat. 60d6dbd'de, worktree clean.
    - Proje bilgisayarında `check_provenance --strict` altısını da kabul etti.
  - **Veri parmak izi (28 Kasım, 18:40):** `lambda_extension.py`'nin ilk çalıştırması (61e187a), doğrulama adımında, hiçbir test dosyası okunmadan durdu. Yeni eğitimlerin parmak izi farklıydı (e21c416… ≠ 319ee47…).
    - Neden: proje bilgisayarındaki pandas 3.1.1 zaman dizinini mikrosaniye biriminde tutuyor; Kaggle'daki eğitimler nanosaniye birimindeydi.
    - Kanıt: aynı pencere nesnesinden yalnızca dizin birimi değiştirilerek iki parmak izi de elde edildi (us → e21c416…, ns → 319ee47…). Diziler ve zaman damgaları aynı; yalnızca birim farklı.
    - Düzeltme: betik her eğitimi kendi ortamının parmak iziyle karşılaştırıyor (karar 12'nin eğitimleri us, diğerleri ns); iki parmak izi de çıktıya yazılıyor. Gerçek eğitimlerle doğrulama bölümünde prova edildi.
- **Doğrulama:** karar 5'in kuralı (1 sa ve 4 sa geçiş penceresi nRMSE'sinin ortalaması, tohum ortalamalı tahmin, eşitlikte küçük λ) genişletilmiş ızgaraya (0,001 – 1,0) uygulanır ve sonucu raporlanır.
  - **Ana seçim ve ana test değişmez:** `lambda.json` (λ = 0,1), `version.json`, `rival.json` ve `results/test_inference.json` olduğu gibi kalır.
- **Test (keşifsel):**
  - λ = 0,3 ve λ = 1,0'ın her biri, ana karşılaştırmanın karşılaştırılan modeline karşı test edilir: `rival.json`'dan 1 sa'te xLSTM+Mamba ortalaması, 4 sa'te xLSTM.
  - Karar 9'un istatistikleri, ana testin ortak satırları: 2 λ × 2 ufuk = 4 karşılaştırma. Holm 4'ün hepsi üzerinde; karar 11'in iki ölçütlü kuralı.
  - Diğer λ değerlerinin (0,001; 0,01; 0,1 ve no-BCE kontrolü λ = 0) test puanları yalnızca betimsel olarak verilir.
  - Hangi λ iyi çıkarsa çıksın hepsi raporlanır; testte iyi çıkan λ "bizim modelimiz" diye seçilmez.
  - Betik: `scripts/lambda_extension.py` → `results/exploratory_lambda.json`; tablo T9 ve `tab_lambda`.
  - Betik, test tahminlerini okumadan önce kullandığı her eğitimi `run_status` ile doğrular (inceleme 28, K1). Önce doğrulama bölümünde prova edilir, sonra temiz commit'te test bölümünde bir kez çalıştırılır.
- **Önceden yazılan beklenti (Claude, 28 Kasım):** ana sonuç değişmez. Gerekçeler:
  - Doğrulamada λ'nın her on katı yalnızca 0,03–0,1 puan kazandırdı. TRG-Net testte 1 sa'te 0,38 puan geride.
  - Geleceğin gerçek etiketini gören Oracle bile iyileşme getirmedi.
  - Testte λ = 0 kontrolü λ = 0,1'den daha iyiydi.
- **Kapsam dışı:** tam hiperparametre araması (uzmanlar ve TRG-Net, eşit bütçe). Bu ancak hiç görülmemiş yeni bir test dönemiyle anlamlıdır; şimdi yapılmıyor.

## 13. Tablolarda tek tanım: tohum başına değerlerin ortalaması (28 Kasım 2026)

- **Önceki durum:**
  - Betimsel tablolar (T1 DKASC test, T4 transfer) ve şekiller (F1, F3) her modelin tohum ortalamalı tahmininin, yani üç tohumun birleşiminin nRMSE'sini veriyordu.
  - Test tabloları (T2, T3, T5, T7–T9) karar 9 gereği tohum başına nRMSE'lerin ortalamasını veriyordu.
  - Aynı model iki tabloda iki farklı değerle görünüyordu (örnek: TRG-Net 1 sa'te 11,34 ve 11,66). Bu, tanımları başlıklarda yazılı olsa bile hata gibi okunuyordu (dış değerlendirme, 28 Kasım).
- **Karar:** bütün tablo ve şekillerde tohum başına değerlerin ortalaması; tohumu olmayan modellerde (persistence, smart persistence, Chronos-2) tek tahmin.
  - Tohum ortalamalı tahmin yalnızca doğrulamadaki seçim kurallarında kalır (karar 5'in λ'sı, kural 2.2'nin karşılaştırılan modeli). Metinde öyle adlandırılır.
  - Hiçbir sonuç ve test değişmez; yalnızca sunuş. Kodda: `scripts/make_paper_tables.py`, `per_seed_mean`; F1 ve F3 aynı işlevi kullanır.

## 14. Makalenin ve README'nin tüm modellerin karşılaştırmasıyla çerçevelenmesi; model güven kümesi (28 Kasım 2026, test bölümleri açıldıktan sonra; güven kümesi hesaplanmadan yazıldı)

- **Çerçeve (proje sahibinin kararı, 28 Kasım):** makale ve README, TRG-Net yerine test edilen bütün modellerin karşılaştırmasıyla açılır.
  - Soru: değişken havada hangi modeller doğru kalıyor, ve başka bir sahada da doğru kalıyorlar mı? Bu, 18 Kasım'da seçilen araştırma boşluğunun ilk hâli.
  - Başlık, özet, giriş ve sonuçların sırası buna göre değişir.
  - TRG-Net'in planlanan testi (karar 4 ve 9) olduğu gibi kalır ve eksiksiz raporlanır; olumsuz sonucu silinmez. Metin, çerçevenin sonuçlar görüldükten sonra değiştirildiğini açıkça söyler.
  - Hiçbir analiz, seçim ya da sonuç değişmez; yalnızca sunuş.
- **Model güven kümesi (MCS; Hansen, Lunde ve Nason, 2011), keşifsel:**
  - Soru: DKASC test bölümünde, geçiş pencerelerinde, hangi modeller en iyiden istatistiksel olarak ayırt edilemiyor?
  - **Modeller:** T1'deki bütün tahmin ediciler (29), Oracle hariç. Oracle geleceğin etiketini gördüğü için bir tahmin edici değil. Karar 12'nin eğitimleri (λ 0,3 ve 1,0) T1'de olmadığı için dahil değil.
  - **Ufuklar:** 1 sa ve 4 sa, ayrı ayrı. Satırlar ana testin ortak satırları.
  - **Ölçüt:** her modelin tohum başına nRMSE'lerinin ortalaması (tablolardaki değer). Tohumu olmayan modellerde tek tahmin.
  - **Önyükleme:** karar 9'unki. Günler yerine koymalı çekilir (ana), duyarlılık için 3 günlük bloklar. Her kopyada bütün modeller için aynı günler ve aynı tohum sırası kullanılır. B = 10 000, RNG 20261121.
  - **İstatistik:** T_max. Kümede kalan her modelin, kümenin ortalamasından farkı, önyüklemeyle bulunan standart sapmasına bölünür. En büyük değer, merkezlenmiş önyükleme dağılımıyla karşılaştırılır. p < α ise en kötü model çıkarılır ve işlem tekrarlanır. MCS p-değeri, bir modelin çıkarıldığı ana kadarki p-değerlerinin en büyüğü.
    - Bu, Hansen ve diğerlerinin T_max eleme yapısının bu nRMSE ve bu önyüklemeyle uyarlanmış hâli. Onların kurulumu zaman serisinin ortalama kaybı üzerine; makalede "uyarlama" diye yazılır (inceleme 30, E1/E3).
  - **α = 0,10:** bu keşifsel analiz için bu çalışmanın tercihi. Bir yazar önerisi olarak sunulmaz (inceleme 30, Y2). Her modelin MCS p-değeri raporlanır.
  - **Duyarlılık (inceleme 30, E2; test açılmadan eklendi):** günler, ama her model için tohum sırası ayrı ayrı çekilir. Tohumları eşleştirmenin sonucu değiştirip değiştirmediğini gösterir.
  - **Kontroller (inceleme 30, K1/K2):** betik, kuracağı modellerin kümesinin `results/test_scores.csv`'deki tahmin ediciler eksi Oracle ile birebir aynı olduğunu hiçbir test tahminini okumadan önce doğrular. Kurduktan sonra bir kez daha doğrular. Her modelin nokta değeri de oradaki değerle aynı olmalı. Bu son kontrol yalnızca testte çalışabilir; provada test değerleri olmadığı için atlandı. Başarısız olursa betik, güven kümesini hesaplamadan durur.
  - **Kod:** `pvtr/mcs.py` (yeni dosya; `pvtr/stats.py` değişmez, çünkü eski kayıtlar onu içeriyor) ve `scripts/model_confidence_set.py` → `results/exploratory_mcs.json`.
  - **Sıra:** önce doğrulama bölümünde prova, sonra temiz commit'te test bölümünde bir kez. Sonuç ne çıkarsa çıksın raporlanır; kümeye giren bir model "en iyi" diye ayrıca seçilmez.

## 15. Kaynak kuralının kapsamı (29 Kasım 2026, proje sahibinin kararı)

- **Çelişki:** `incelemeler/KURALLAR.md` madde 2 atıf yapılan bütün kaynakların Q1/Q2 dergi olmasını istiyordu; karar 3 ise kullanılan modellerin orijinal makalelerine, nerede yayımlandılarsa, izin veriyordu. Bu çelişki inceleme 27, 31 ve 32'de işaretlendi.
- **Karar (Görkem, 29 Kasım):** Q1/Q2 dergi şartı ilgili çalışmalar bölümü ve literatüre dayanan iddialar için geçerlidir. Çalışmada kullanılan **modellerin** ve **istatistik yöntemlerinin** orijinal kaynaklarına, nerede yayımlandılarsa (konferans, arXiv, kitap, eski dergi makalesi) atıf yapılır.
  - Modeller: xLSTM, Mamba, TimeXer, PatchTST, iTransformer, DLinear, LightGBM, Chronos-2.
  - Yöntemler: blok önyükleme, Diebold–Mariano ve HLN, Newey–West gecikmesi, Holm, model güven kümesi.
  - Bu kaynaklar yalnızca o model ya da yöntemin kaynağı olarak kullanılır; ilgili çalışmalar bölümünde yer almaz.
- **Kayıt:** KURALLAR madde 2'ye aynı gün, proje sahibinin açık kararıyla işlendi.
- **Kalan iş:** ilgili çalışmalar ve giriş bölümündeki dergi kaynaklarının SCImago çeyrekleri `docs/kaynak-denetimi.md`'de, yılı ve bağlantısıyla, tek tek doğrulanır. Doğrulanamayan ya da Q1/Q2 olmayan bir kaynak çıkarılır.

## 16. Gönderim öncesi ek keşifsel analizler ve şekiller (29 Kasım 2026, test bölümleri açıldıktan sonra)

**Ne zaman, neyi görmüşken:** betikler bu karar yazılmadan önce yazıldı ve geliştirme kopyasında (commit'lenmemiş kodla) bir kez çalıştırıldı; sonuçları görüldü. Tanımları sonuçlar görüldükten sonra değiştirilmedi; yalnızca şekillerin yerleşimi düzeltildi. Kayıtlı sonuçlar temiz commit'ten yeniden üretilir. Bunlardan önce de bütün test ve transfer sonuçları ve karar 11–14'ün keşifsel analizleri görülmüş. Ayrıca sohbette `results/test_scores.csv`'den nMAE sıralamasına bir kez bakıldı: 1 saatte geçiş pencerelerinde smart persistence nMAE'de birinci, iki sıralamanın sıra korelasyonu yaklaşık 0,30 (4 saatte 0,68). Hedef dergi Solar Energy (proje sahibinin kararı). Bu karardaki hiçbir şey ana ölçütü (karar 2), planlı testi (karar 9) ya da karar 11–14'ün sonuçlarını değiştirmez.

- **(a) Ölçüt duyarlılığı** (`scripts/metric_robustness.py` → `results/exploratory_metric.json`). Yalnızca `results/test_scores.csv` okunur; hiçbir tahmin yeniden açılmaz. Modeller: model güven kümesinin 29 modeli (Tablo T1, Oracle hariç). DKASC testi, 1 saat ve 4 saat, geçiş pencereleri ve tüm gündüz. Her model için tohum başına nRMSE, nMAE ve nMBE'nin ortalaması, nRMSE'ye ve nMAE'ye göre sıra ve iki sıralamanın Spearman sıra korelasyonu. Betimseldir; anlamlılık testi yapılmaz. Ana ölçüt nRMSE kalır.
- **(b) Uzmanların hata benzerliği** (`scripts/expert_diversity.py` → `results/exploratory_diversity.json`). xLSTM, Mamba ve TimeXer'in tek başına eğitimleri; ortak satırların geçiş pencereleri; doğrulama ve test bölümü; 1 saat ve 4 saat; tohum indeksi tohum indeksi (her uzmanın k. tohumu birlikte). Her tohum için: her uzman çiftinin hata korelasyonu (Pearson), üç hatanın aynı işaretli olduğu satırların payı, her uzmanın nRMSE'si ve her satırda sonradan bakınca gerçeğe en yakın uzmanı alan seçicinin nRMSE'si. Bu seçici gerçekleşen değeri kullanır; bir tahminci değil, her satırda tek uzman seçen her kural için bir üst sınırdır. Raporlanan, tohumların ortalaması (ve tohum başına değerler). Test tahminleri `scripts/score_test_split.py`'nin işlevleriyle ve seçim kapısından geçerek okunur. Betimseldir.
- **(c) Şekiller.** Makalenin şekilleri dergi ölçülerinde (90 / 190 mm), Arial benzeri yazı tipiyle ve şekil içinde başlık olmadan yeniden çizilir; içerikleri değişmez. Model aileleri her şekilde aynı renkle gösterilir. Yeni şekiller:
  - Veri ve rejim örneği (`scripts/make_data_figure.py`): yalnızca DKASC eğitim bölümünden. Günler kuralla seçilir: eğitim bölümünde, 1 saatlik geçiş etiketi 1 olan gündüz başlangıçlarının en çok olduğu ardışık 3 gün (eşitlikte en erkeni).
  - Ölçüt duyarlılığının saçılım grafiği (ek materyal; `scripts/make_paper_figures.py`, S1).
  - Çalışma akışı ve TRG-Net mimarisi: LaTeX/TikZ ile çizilir, veri kullanmaz.
- **Makalede:** (a) ve (b) "keşifsel, test açıldıktan sonra" diye geçer. (b) tartışmadaki "uzmanlar aynı yönde yanılıyor" açıklamasının sayısal dayanağıdır, bir nedensellik kanıtı olarak sunulmaz.

## 17. Sunuş: TRG-Net karşılaştırılan modellerden biri (29 Kasım 2026, bütün sonuçlar görüldükten sonra; proje sahibinin kararı)

**Ne zaman, neyi görmüşken:** bütün test, transfer ve keşifsel sonuçlar (karar 9–16) görülmüş. Proje sahibi, çalışmanın başlangıç sorusunun (18 Kasım'da seçilen boşluk) modellerin karşılaştırılması olduğunu ve TRG-Net'in makalede, README'de ve raporlarda ana odak olarak değil, diğer modellerle yan yana bir aday olarak sunulmasını istediğini belirtti.

- **Makalede:** TRG-Net, uzmanları birleştirmenin yollarından biri olarak "Combinations of the experts" altında anlatılır; mimari şeması ve TRG-Net'e özgü fark şekli ile planlı test tablosu ek materyale taşınır.
- **Değişmeyenler:** hiçbir analiz, seçim ya da sonuç değişmez. Planlı test (karar 4 ve 9) eksiksiz raporlanmaya devam eder: ana metinde, test bölümü açılmadan kuralları sabitlenmiş tek test olduğu ve karşılaştırılan modelin havuzunun tek başına modellerin doğrulama sonuçları görüldükten sonra belirlendiği yazılır; sayılar ana metinde, tablo ve şekil ek materyalde. Bütün modellerin karşılaştırması ve diğer analizler keşifsel olarak etiketli kalır.
- **Kod ve kayıtlar:** betik ve modül adları (`train_trgnet.py`, `pvtr/deep/trgnet.py` vb.), geçmiş kararlar ve incelemeler değiştirilmez; kanıt kayıtları bunlara dosya yoluyla bağlıdır ve kayıtlar tarihlidir. Sunuşu belirleyen belgeler (README, kod haritası) bu karara göre düzenlenir.

## 18. Veri kaynaklarının atfı (29 Kasım 2026; proje sahibinin kararı)

**Ne zaman, neyi görmüşken:** İnceleme 34 (Y2), DKASC veri sayfasının kaynakçada durmasının kaynak kuralına (karar 3 ve 15) uymadığını belirtti: istisna yalnız modellerin ve istatistik yöntemlerinin orijinal kaynaklarını kapsıyordu. DKASC'nin bir dergi makalesi yoktur.

- **Karar:** Kullanılan verilerin kaynakları (DKASC veri sayfası; State Grid veri makalesi) verinin kaynağı olarak atıf alır; çeyreklik kuralı bir veri sayfasına uygulanmaz. Veri kaynağı yalnız "bu veri buradan alındı" için atıf alır, bir literatür iddiasının dayanağı olarak kullanılmaz.
- **Gerekçe:** Veri sağlayıcıya atıf beklenir; Solar Energy'de yayımlanmış DKASC çalışmaları da (ör. Liu ve Wang 2025, kaynak [42]) veriyi web sayfasıyla anar.
- **Değişmeyenler:** Literatür kaynakları için Q1/Q2 kuralı aynen geçerlidir.

## 19. Yeni tesiste ince ayar (1 Aralık 2026; proje sahibinin kararı, hiçbir ince ayar eğitimi yokken)

**Ne zaman, neyi görmüşken:** DKASC'nin bütün test sonuçları ve State Grid'de yeniden eğitimsiz transferin sonuçları (karar 10, `results/transfer_scores.csv`) görülmüş. State Grid istasyonlarında sıfırdan eğitilmiş 72 eğitim (Kaggle 2. oturum, 24 Kasım) depoda; doğrulama skorları 24–25 Kasım'da hesaplandı, test tahminleri hiç puanlanmadı. Bu kararın kuralları, hiçbir ince ayar eğitimi yapılmadan ve puanlama betiği hiç çalışmadan yazıldı.

**Neden:** Dergiye gönderim hazırlığında olası bir hakem itirazı: transferde modeller hedef tesiste hiç uyarlanmadı. Proje sahibi 1 Aralık'ta "yeni tesiste ince ayar"ı seçti; kapsamı, laptopta yaklaşık 3 saat süren az verili durumla sınırladı (bütün eğitim bölümüyle ince ayar 11–14 saat sürecekti). Soru: verisi az olan yeni bir tesiste, DKASC'de eğitilmiş modeller istasyonun 28 günlük verisiyle kısa bir ince ayardan sonra smart persistence'ı, Chronos-2'yi ve aynı 28 günle sıfırdan eğitilmiş aynı modeli geçiyor mu?

- **Modeller:** xLSTM, Mamba, TimeXer ve TRG-Net (üç dallı, λ = 0,1), her biri üç tohumla; başlangıç ağırlıkları karar 10'daki DHI'sız DKASC eğitimlerinin, yani istasyonlara değiştirilmeden uygulanan ağırlıklar (`runs/weights/dkasc-nodhi/`). Her ince ayar eğitiminden önce ağırlık dosyasının SHA-256'sı, istasyonun transfer eğitiminin özetindeki SHA-256 ile aynı olmalı; o özet eğitimin kaydında girdi olarak durur. no-BCE kontrolü ince ayara alınmaz (soru transfer, risk etiketinin katkısı değil).
- **Veri:** her istasyonun eğitim bölümünün son 28 takvim günü (`<istasyon>-ft4w`; `pvtr.deep.finetune.last_days`: daha önceki eğitim satırları 'before' olarak işaretlenir ve hiç başlangıç noktası olmaz; girdiler, hedefler, doğrulama ve test satırları aynen kalır). Girdi penceresi 24 saat geriye uzandığı için istasyonun 29 günlük geçmişi gerekir.
- **Ayarlar:** eğitim döngüsü, kayıp, toplu boyut 128, ağırlık azaltma 10⁻⁴, en çok 60 dönem, sabır 8 ve erken durdurma için istasyonun doğrulama bölümü; hepsi diğer eğitimlerle aynı. Tek fark öğrenme hızı: 10⁻⁴ (eğitimdeki 10⁻³'ün onda biri). Bütün parametreler eğitilir. Hiçbir ayar araması yapılmaz, hiçbir seçim test bölümüne bakarak yapılmaz.
- **Sıfırdan eğitim:** xLSTM, Mamba ve TimeXer aynı 28 günle sıfırdan, olağan ayarlarla (öğrenme hızı 10⁻³) eğitilir (`<istasyon>-4w`). Ayrıca karar 10'da dışarıda bırakılan yerinde eğitimlerden aynı üç modelinkiler (bütün eğitim bölümü; 3 model × 3 tohum × 3 istasyon = 27 eğitim; `results/deep/<istasyon>/`, aynı pencereler) uzun geçmişli bir tesis için yalnızca skor olarak, karşılaştırmasız raporlanır; diğer beş modelinki kullanılmaz.
- **Eğitim sayısı ve yer:** 36 ince ayar + 27 sıfırdan = 63 eğitim, proje bilgisayarında (RTX 4050 Laptop GPU, karar 12'deki gibi): `scripts/run_finetune.py`, `_calistir/INCE_AYAR.bat` ile en çok 4 saatlik oturumlar; yarım kalan oturum kaldığı yerden devam eder. Her oturum önce kısa bir deneme (`--smoke`, `runs/smoke/`) çalıştırır. Tahmini süre yaklaşık 3 saat.
- **Puanlama (bir kez, bütün eğitimler bittikten sonra; önce doğrulama bölümünde prova):** `scripts/score_finetune.py` → `results/finetune_scores.csv`, `results/finetune_inference.json`. Her istasyonun test bölümünde, transfer puanlamasıyla aynı satırlarda: sıfır atış, ince ayar, sıfırdan (28 gün ve bütün eğitim bölümü), Chronos-2, smart persistence ve persistence; ikili ortalamalar her ailenin kendi üyelerinden. Karşılaştırmalar 1 ve 4 saatte, geçiş pencerelerinde, ana testin gün düzeyinde eşli tohum bootstrap'ıyla (tek yönlü, A B'den iyi): her ince ayarlı model ile aynı modelin sıfır atışı, smart persistence, Chronos-2 ve aynı 28 günle sıfırdan eğitilmiş aynı model. Holm düzeltmesi her karşılaştırma ve model için altı istasyon-ufuk durumu üzerinden. B = 10000, RNG 20261121.
- **Yorum sınırı:** State Grid sonuçları karar 2.5 ve 10'daki gibi betimseldir; bir başarı şartı yoktur. Bu deney transfer sonuçları görüldükten sonra tasarlandı; makalede böyle yazılır ("rules fixed before any fine-tuned run, after the zero-shot transfer had been scored"). DKASC'deki sonuçlar ve sıfır atışlı transfer sonuçları değişmez.
- **Sınırlılıklar (makalede):** erken durdurma istasyonun bütün doğrulama bölümünü kullanır (gerçek bir yeni tesiste bu kadar doğrulama verisi olmaz); girdiler, açık gök zarfı dahil, istasyonun bütün kaydından kurulur; donanım diğer eğitimlerden farklı (T4 yerine RTX 4050); bütün eğitim bölümüyle ince ayar denenmedi.
- **Kodda:** yalnızca yeni dosyalar: `pvtr/deep/finetune.py`, `scripts/run_finetune.py`, `scripts/score_finetune.py`, `tests/test_finetune.py`. Önceki eğitimlerin kayıtlarının bağlı olduğu dosyalar değişmez; ince ayar, model fabrikasını yalnızca o eğitimin kendi sürecinde başlangıç ağırlıklarını yükleyen bir fabrikayla değiştirir (karar 12'deki `trg_extra` yöntemi).
- **Karar 10 ile ilişkisi:** "State Grid yalnızca test verisi" ilkesi bu deney için değişir; transfer deneyi ve onun kuralları aynen kalır.

**Ek (1 Aralık 2026, inceleme 36'dan sonra; hiçbir ince ayar eğitimi yokken, puanlama betiği hiç çalışmamışken):**

- **Birincil karşılaştırma:** her ince ayarlı modelin smart persistence ile karşılaştırması. Gerekçesi: transferde 1 saatte hiçbir DKASC modeli smart persistence'ı geçemedi; ince ayarın yanıtlayacağı soru bu. Aynı modelin sıfır atışı, Chronos-2 ve aynı 28 günle sıfırdan eğitilmiş aynı modelle karşılaştırmalar ikincildir. Holm aileleri değişmedi (her karşılaştırma ve model için altı istasyon-ufuk durumu). State Grid sonuçları betimsel kalır; hiçbir karşılaştırma başarı şartı değildir (inceleme 36, E2).
- **Eğitim ayarlarının denetimi:** `run_finetune.py`, en çok dönem ve sabır için `TrainConfig`'tekinden farklı değerleri reddeder. `score_finetune.py` her eğitimin özetindeki bütün eğitim ayarının beklenenle aynı olduğunu denetler: `TrainConfig`, eğitimin kendi tohumu, ince ayarda öğrenme hızı 10⁻⁴; deneme (`--smoke`) ayarı olamaz. Aynı değilse puanlama durur (K1). İnce ayarlı eğitimin kaydı, istasyonun transfer eğitiminin özetini ve ağırlık dosyasını girdi olarak listeler; kayıttaki ağırlık SHA-256'sı transfer özetindekiyle aynı olmalıdır (E1).
- **28 gün boşluksuz:** kullanılan dönem, eğitim bölümünün son tarihinde biten 28 takvim günüdür ve her birinde eğitim satırı olmalıdır. Biri eksikse eğitim başlamaz; daha kısa ya da kaydırılmış bir dönem kullanılmaz (E3).
- **Önceden görülenler:** bu ek yazılmadan önce, 1 Aralık'ta proje sahibine State Grid doğrulama bölümünün geçiş pencerelerinde şunlar gösterildi: yerinde eğitimlerin (bütün eğitim bölümüyle sıfırdan; xLSTM, Mamba, TimeXer), transfer eğitimlerinin, Chronos-2'nin ve smart persistence'ın nRMSE'leri. Proje sahibi ince ayarı bu bilgiyle başlattı. Bu ekin karşılaştırma kuralları (birincil karşılaştırma dahil) eğitimler başlamadan önce yazıldı ve commit'lendi (7a61db5). Hiçbir ince ayar ya da yerinde eğitim tahmini test bölümünde puanlanmadı.
- **Yer ve kapsam:** kural metnindeki gibi; 63 eğitim proje bilgisayarında (`_calistir/INCE_AYAR.bat`). Bütün eğitim bölümüyle ince ayar bu deneyde yoktur. Eğitimler 26. paketin ikinci (son) inceleme turuyla aynı anda başlar, çünkü proje bilgisayarı gece çalışamıyor; o tur eğitimi, ağırlık yüklemesini ya da pencere veya etiket üretimini değiştiren bir hata bulursa o değişiklikten etkilenen bütün eğitimler yeniden yapılır ve adlarıyla bu kayda ve makaleye yazılır. Sonuç (inceleme 37, ONAY: evet): böyle bir hata bulunmadı; hiçbir eğitim yeniden yapılmadı. 63 eğitimin 63'ü 1 Aralık'ta tek oturumda bitti.
- **Puanlamadan önce bulunan bir uyumsuzluk (1 Aralık, test bölümü açılmadan, doğrulama provasında):** `score_finetune.py` proje bilgisayarında yapılan eğitimleri "başka pencerelerle yapılmış" diye reddetti. Sebep: pandas 3 proje bilgisayarında zaman dizinini mikrosaniye (us), Kaggle ise nanosaniye (ns) birimiyle saklıyor; aynı pencerelerin parmak izi bu yüzden farklı. Puanlama artık her eğitimi, puanlama için yeniden kurulan pencerelerin iki birimdeki parmak izinden biriyle eşleşiyorsa kabul ediyor, başka hiçbir şeyle değil; her ailenin hangi birimle eşleştiği `finetune_inference.json`'a yazılıyor. Pencerelerin değerleri ve satırları değişmedi; başka hiçbir kural değişmedi.

## 20. Öğrenme hızı duyarlılığı (1 Aralık 2026; proje sahibinin kararı; test bölümleri açıldıktan sonra, keşifsel, yalnız doğrulama bölümünde)

**Ne zaman, neyi görmüşken:** kurallar 1 Aralık'ta, öğrenme hızı eğitimlerinin hiçbiri yapılmadan ama DKASC'nin ve transferin bütün test sonuçları görüldükten sonra yazıldı; karar 19'un ince ayar eğitimleri o sırada sürüyordu, hiçbiri puanlanmamıştı. Yani bu deney test sonuçları bilinirken tasarlandı; "önceden" yalnız bu eğitimlere göre önce demektir. Bu nedenle analiz keşifseldir ve teste değil, yalnız doğrulama bölümüne dayanır (inceleme 38, K1).

**Neden:** Dergiye gönderim hazırlığında olası bir hakem itirazı: hiperparametre araması yapılmadı. Modellerin sıralaması ya da "birbirinden ayırt edilemiyor" sonucu, ortak ayarların bazı modellere uyup bazılarına uymamasından kaynaklanıyor olabilir. Proje sahibi 1 Aralık'ta öğrenme hızına doğrulama bölümünde bakılmasını seçti; yer Kaggle. Soru: öğrenme hızı yarım onluk aşağı ya da yukarı alınınca sekiz derin modelin DKASC doğrulama bölümündeki geçiş penceresi nRMSE'si ve sıralaması ne kadar değişiyor?

- **Modeller:** sekiz bağımsız derin model (xLSTM, Mamba, TimeXer, PatchTST, iTransformer, DLinear, CNN-BiLSTM-Attention, TCN-BiLSTM), üç tohum. TRG-Net, kombinasyonlar, LightGBM ve Chronos-2 bu deneyde yok (TRG-Net'in eğitimi uzun; kombinasyonlar bu modellerden kurulur; Chronos-2 eğitilmez).
- **Öğrenme hızları:** 3×10⁻⁴ ve 3×10⁻³. Karşılaştırma noktası ana eğitimlerin 10⁻³'ü (`results/deep/dkasc/`); bunlar yeniden eğitilmez. 2 × 8 × 3 = 48 yeni eğitim (`results/deep/dkasc-lr3e-4/`, `dkasc-lr3e-3/`).
- **Diğer her şey ana eğitimlerle aynı:** DKASC, ana protokol ve aynı pencereler, eğitim döngüsü, toplu boyut 128, ağırlık azaltma 10⁻⁴, gradyan kırpma 1, en çok 60 dönem, sabır 8, doğrulama bölümünde erken durdurma. Donanım ana eğitimlerinki gibi Kaggle T4 (7. oturum); puanlama her eğitimin özetindeki GPU türünü ana eğitimlerinkiyle karşılaştırır ve farklıysa durur (inceleme 38, E1). `run_lr_check.py` başka dönem ve sabır değerlerini reddeder.
- **Değerlendirme yalnız doğrulama bölümünde:** `scripts/score_lr_check.py`; `score_validation.py`'nin ortak satırlarında, geçiş pencerelerinde, 1 ve 4 saatte; tohum başına nRMSE'lerin ortalaması (makale tablolarıyla aynı istatistik). Rapor edilenler: her model ve öğrenme hızı için nRMSE; her modelin en düşük nRMSE'yi veren öğrenme hızı ve bunun 10⁻³'e göre farkı (yüzde puan); 10⁻³'teki model sıralaması ile her modelin en iyi hızındaki sıralaması arasındaki Spearman ve Kendall τ-b korelasyonları. Betimseldir: istatistik testi, eşik ya da başarı şartı yok. Puanlama, her eğitimin bütün eğitim ayarının (öğrenme hızı ve tohum dahil) beklenenle aynı olduğunu denetler.
- **Test bölümü:** her eğitim gibi bu eğitimler de etiketsiz test tahminleri yazar; bunlar hiç okunmaz ve puanlanmaz, puanlama betiği yalnız doğrulama tahminlerini okur (inceleme 38, E2). Makaledeki hiçbir model daha iyi öğrenme hızlı sürümüyle değiştirilmez; ana sonuçlar ve önceki keşifsel sonuçlar değişmez.
- **Makalede:** Ek materyalde bir tablo ve sınırlılıklarda kısa bir paragraf; sonuç ne çıkarsa çıksın raporlanır. Analizin test açıldıktan sonra eklendiği ve yalnız doğrulama bölümüne dayandığı yazılır.
- **Sınırlılıklar:** bulgular yalnız DKASC doğrulama dönemi içindir, test dönemindeki dayanıklılığı ölçmez; yalnız öğrenme hızı ve üç değer; doğrulama dönemi test dönemiyle farklı mevsimde; erken durdurma da doğrulama kaybına baktığı için doğrulama skorları biraz iyimser (karar 2.2'deki not).
- **Kodda:** yalnız yeni dosyalar: `pvtr/deep/lr_check.py`, `scripts/run_lr_check.py`, `scripts/kaggle_lr_session.py`, `scripts/score_lr_check.py`, `tests/test_lr_check.py`. `kaggle/launch.py`, plan `MODELS = ["lrcheck"]` olduğunda `scripts/kaggle_session.py` yerine `scripts/kaggle_lr_session.py`'yi başlatır; o da `kaggle_session.py`'yi değiştirmeden iki fonksiyonunu yalnız kendi sürecinde genişletir (karar 12'deki yöntem). `kaggle/pvtr_train.ipynb`'nin plan hücresi 7. oturumun planı. Önceki eğitimlerin kayıtlarının bağlı olduğu dosyalar değişmez.
