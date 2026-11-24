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
