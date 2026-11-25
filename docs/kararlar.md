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

## 6. TRG-Net'in sürümünün seçimi ve kapsam — 25 Kasım 2026, 18:10

**Ne zaman, neyi görmüşken:** 3. Kaggle oturumundan ve λ seçiminden sonra (λ = 0,1; `results/selection/lambda.json`). İki dallı sürümlerin hiçbir sonucu yokken. Görülenler, DKASC doğrulamasında üç tohumun ortalaması, ortak satırlar, geçiş penceresi nRMSE'si:
- Üç dallı TRG-Net (λ = 0,1): 1 saatte 6,37, 4 saatte 7,54.
- No-BCE kontrolü: 6,50 ve 7,73.
- En iyi bileşenler: 1 saatte xLSTM+Mamba ortalaması 6,27; 4 saatte xLSTM 7,55.
- 4 saatte kapı ağırlığının çoğu Mamba ve xLSTM'de; TimeXer'in ortalama ağırlığı 12 eğitimde %3–22.

Proje sahibinin kararı: iki dallı ve üç dallı sürümlerin hepsi eğitilip karşılaştırılacak; iyi olan seçilecek.

- **Sürümler:** üç dallı TRG-Net (`trgnet-l0.1`) ve üç iki dallı sürüm (`trgnet-xlstm+mamba-l0.1`, `trgnet-xlstm+timexer-l0.1`, `trgnet-mamba+timexer-l0.1`). Hepsi λ = 0,1 ile. İki dallı sürümler için λ yeniden aranmaz, üç dallı sürümde seçilen değer kullanılır. Her sürümün no-BCE kontrolü de eğitilir. Hepsi DKASC'de, üç tohumla.
- **Seçim kuralı:** λ'nın kuralıyla aynı. DKASC doğrulamasında, üç tohumun ortalama tahmininin ortak satırlardaki (2.1) 1 saat ve 4 saat geçiş penceresi nRMSE'lerinin ortalaması en düşük olan sürüm TRG-Net olur. Tolerans yoktur; birebir eşitlikte üç dallı sürüm seçilir. Seçim, State Grid'deki TRG-Net eğitimlerinden, karşılaştırılan modelin seçiminden ve testin açılmasından önce kanıt kaydıyla dosyaya yazılır. Test sonucuna göre sürüm değiştirilmez.
- **Sonrası:** State Grid'de (TRG-Net ve no-BCE) ve Oracle'da yalnızca seçilen sürüm eğitilir. DKASC testinde bütün sürümler raporlanır; ana iddia seçilen sürümle test edilir. Karşılaştırılan modelin havuzu karar 4'teki gibi kalır.
- **Makalede:** sürümlerin doğrulamada karşılaştırıldığı ve seçimin oradan yapıldığı yazılır. Bu, doğrulama bölümünde yapılan bir seçim daha demektir (karar 5, "Yorum sınırları").
- **Kapsam:** hiçbir şey ertelenmiyor. C ve C-ramp ablasyonları, Chronos-2 ve transfer (deney 2) yapılacak. Bu yüzden ilk taslak için hedeflenen 1 Aralık yerine gerçekçi tarih 2–3 Aralık.
