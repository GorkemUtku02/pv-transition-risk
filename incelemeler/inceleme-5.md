## 1. Kritik hatalar

- **K1 — State Grid’de yeniden eğitim “yalnızca doğrulama” kuralını aşıyor.** Protokol, modellerin her State Grid istasyonunun eğitim bölümünde yeniden eğitileceğini söylüyor. Proje kuralı State Grid’i yalnızca doğrulama için ayırıyor; bu eğitim, ayarlar kilitli olsa bile kuralı ihlal ediyor. State Grid’e ait sonuçları bağımsız doğrulama olarak sunabilmek için orada eğitim ve seçim yapmayın; **DKASC’ta eğitilip kilitlenen modelleri** State Grid’de değerlendirin.

- **K2 — State Grid yüzdelik eşiklerinin nasıl hesaplandığı sızıntı riski bırakıyor.** Mutlak eşiklerin State Grid’e bakıldıktan sonra belirlendiği ve yüzdelik protokolün ana sonuç olduğu yazılmış; ancak yüzdeliklerin hangi bölmeden hesaplandığı belirtilmemiş. Test dönemi verisinden hesaplanırsa eşik tahmin anından sonraki bilgiyi kullanır. Eşiği yalnızca eğitim bölümünden hesaplayıp bu sınırı açıkça yazın.

- **K3 — Protokolde çözülmemiş yer tutucu ve hesap planında uyumsuzluk var.** “model, hiperparametre, ? ve gate tasarımı” ifadesindeki `?` kaldırılmalı. Ayrıca toplam 36 koşunun “4 veri kümesi” üzerinden sayıldığı belirtiliyor; aynı paragraf State Grid istasyonlarından söz ediyor. Veri kümesi/istasyon sayısını ve koşu hesabını netleştirin.

## 2. Yanlış veya doğrulanamayan iddialar

- **Y1 — Guarino gerekçesi kısmen doğru, fakat tarih meselesi çözülmemiş.** Yayıncı özeti gerçekten “kovaryatlarla tüm modeller R² > 0,97” diyor; dolayısıyla karar metnindeki özet aktarımı kaynakla tutarlı. Ancak yayıncı kaydı makaleyi **1 Aralık 2026** tarihli gösteriyor; dokümanın ve incelemenin tarihi **21 Kasım 2026**. Bu tarih itibarıyla kaynağın erişilebilir olduğu gösterilmedikçe, o günün literatür taramasında kullanılması doğrulanamıyor. Ayrıca Y1’deki ilk bulgu olan Chronos-2 için kovaryatsız R² = 0,957, yayıncı kaydındaki özet vurgularıyla uyumlu. [Yayıncı kaydı ve özet](https://www.sciencedirect.com/science/article/pii/S0196890426010472)

- **Y2 — Husein alt maddesi: kapsam düzeltmesi tutarlı.** Makale özeti 14 tahminciyi kontrollü biçimde karşılaştırdığını ve en yakın tahmin adımlarında CT-PatchTST/S-Mamba’nın, uzak ufukta ise TCN-LSTM’nin öne çıktığını bildiriyor. Dokümandaki “14 tahmincili, saatlik, 24 saat ileri, Edinburgh, hava girdili” kapsam açıklaması makalenin tanımladığı kıyasla uyumlu; bunu genel bir liderlik iddiası gibi genişletmemiş. Dergi *Computers*, SCImago 2025’te Computer Networks and Communications kategorisinde Q1; tabloda belirtilen kategori/çeyrek yanlış değil. [Makale özeti](https://www.mdpi.com/2079-431X/15/8/474), [SCImago dergi kaydı](https://www.scimagojr.com/journalsearch.php?q=21100886391&tip=sid)

## 3. Eksikler

- **E1 — Kaynak tablosu bütün kayıtlar için tam doğrulama sağlamıyor.** Dört kaydın yalnızca başlığı okunduğu açıkça belirtilmiş; bu şeffaflık iyi, fakat bu kayıtların makale kaynakçasına alınmadan önce özet/yayın bilgisi ve DOI’si doğrulanmalı. Özellikle yalnızca başlığa dayanarak sonuç veya yöntem iddiası kurulmasın.

## 4. Somut öneriler

- **Ö1 — State Grid’i dış doğrulamada gerçekten kilitli tutun:** eğitim, eşik/ölçek hesaplama, model seçimi ve ayar işlemlerini yalnızca DKASC eğitim/validasyon bölümlerinde yapın; State Grid’de yalnızca değerlendirme yapın.
- **Ö2 — Yüzdelik eşiklerin eğitim verisinden hesaplandığını ve test verisinin hiçbir karar ya da dönüşümde kullanılmadığını protokole ekleyin.**
- **Ö3 — Guarino kaydını 21 Kasım 2026 itibarıyla gerçekten erişilebilir değilse o tarihli taramadan çıkarın veya sonradan eklenen kaynak olarak tarihini açıkça belirtin.**

ONAY: hayır