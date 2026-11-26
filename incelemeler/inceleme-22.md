## 1. Kritik hatalar

**K1 — Transfer ağırlıklarının kaynağa bağlı olduğu doğrulanamıyor.** `check_applied`, uygulama özetindeki kaynak adını ve kaynak veri parmak izini kontrol ediyor; fakat kullanılan ağırlık dosyasını açıp doğrulamıyor. Özetteki `weights sha256` da burada kaynak eğitim ağırlıklarına karşı yeniden hesaplanıp karşılaştırılmıyor. `run_status`, uygulama çıktılarının ve provenance kaydının tutarlılığını gösterir; uygulamada gerçekten belirtilen DKASC ağırlıklarının kullanıldığını tek başına kanıtlamaz. Bu, State Grid transfer iddiasının temel dayanağını zayıflatır.  
**Düzeltme:** Transfer ağırlıklarını puanlama sırasında erişilebilir kılın ve dosyanın SHA-256’sını uygulama özetindeki değerle doğrulayın. Ağırlıklar erişilebilir olmayacaksa, kaynak bağını bağımsız doğrulanmış gibi sunmayın; sınırı açıkça raporlayın.

## 2. Yanlış veya doğrulanamayan iddialar

Bu puanlama betiğinde kaynak/atıf iddiası görmedim; literatür doğrulaması gerektiren bir iddia tespit etmedim.

## 3. Eksikler

**E1 — Bu incelemede gerçek transfer puanlama çıktısı yok.** Betik akışını ve belirtilen doğrulama provasını inceledim; resmi puanlama henüz yapılmadığı için sonuç tabloları ve çıkarım JSON’u hakkında hüküm veremem.

**E2 — Karar 9 notu dürüst, fakat sonradan yapılan kontrolün kanıtı burada görünmüyor.** Not, `run_status` çağrısının açıklamada yanlışlıkla anıldığını ve sonradan 52 koşunun denetlendiğini açıkça söylüyor. Bu, hata ve puanlamanın sırası hakkında şeffaf bir kayıt. Ancak kontrolün makinece okunabilir çıktısı ya da hangi 52 koşunun denetlendiğini gösteren bir kayıt bu incelemede sunulmadı. Mevcut bilgilerle sonucu geçersiz saymak için neden yok; ama kontrol iddiası bağımsız olarak yeniden doğrulanmış değil.

## 4. Somut öneriler

**Ö1.** Resmi puanlamadan önce K1’deki ağırlık dosyası doğrulamasını ekleyin veya transfer kaydının doğrulama sınırını açıkça belirtin.

**Ö2.** DKASC ortak satırları ana testin DHI’lı çerçevesinden kuruluyor; DHI’sız pencerelerin hedefi, etiketleri ve bölümleri eşitlik kontrolünden geçiyor. Karşılaştırılan modelin DHI’sız üyelerden kurulması, DHI katkısında DHI’lı modelin A tarafına konması ve State Grid’de aynı satırlarda smart persistence referansı kullanılması karar 10 ile uyumlu. Seçimler yeniden kontrol ediliyor; her puanlanan koşuda `run_status` ve pencere parmak izi doğrulanıyor.

**Ö3.** Karar 10’un 25 Kasım tarihli seçimi, test açılmadan önce kayda geçirilmiş. Bu betikte test sonucuna göre değiştirildiği görülen, sonucu etkileyebilecek bir tasarım tercihi bulmadım. Karar 9’daki önceki test puanlaması hatası ise tahminler yüklendikten sonra, skor hesaplanmadan önce durmuş; düzeltilmiş betik doğrulamada prova edilmiş. Bu not, hata ve sonradan yapılan kontrolü yeterince açık anlatıyor; fakat E2’deki gibi, kontrol çıktısı ayrıca gösterilmedi.

ONAY: hayır