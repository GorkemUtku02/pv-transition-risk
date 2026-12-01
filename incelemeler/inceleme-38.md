## 1. Kritik hatalar

**K1 — Karar 20’in zaman çizelgesi istekle çelişiyor.** İstek, bu turun düzeltmeleri commit’lendikten sonra eğitimlerin başlayacağını söylüyor. Karar 20 ise test sonuçlarının tamamının görüldüğünü ve analizin “test bölümleri açıldıktan sonra” eklendiğini kayda geçiriyor. Bu bir yazım ayrıntısı değil: analizin ne zaman tasarlandığı ve hangi sonuçlar bilinirken başlatıldığı makaledeki şeffaflık açıklamasını etkiler. Eğitimden önce doğru zaman çizelgesiyle düzeltilmeli; test sonuçları gerçekten daha önce görüldüyse bu gerçek korunup kararın “eğitimden önce” olduğu izlenimi verilmemeli.

## 2. Yanlış veya doğrulanamayan iddialar

Bu turdaki kapsam, literatür iddiaları veya kaynakça denetimi içermiyor.

## 3. Eksikler

**E1 — Donanım eşitliği kod tarafından garanti edilmiyor.** Karar 20, yeni eğitimlerin ana eğitimlerle aynı Kaggle T4 donanımında yapılacağını söylüyor; çalıştırıcı ise mevcut CUDA aygıtlarını seçiyor, CUDA yoksa CPU’da da çalışabiliyor. Bu esneklik duman denemesi için makul, ancak gerçek eğitimlerin aynı donanımda yapıldığının kanıtı, eğitim kayıtları gelmeden doğrulanamıyor. Kaggle kayıtlarında cihaz bilgisinin ana eğitimlerle karşılaştırılması rapora eklenmeli.

**E2 — “Test tahminlerine hiç dokunulmadığı” ifadesi teknik olarak fazla geniş.** Puanlama betiği yalnızca `val_predictions.npz` açıyor ve test tahminlerini puanlamıyor; ancak eğitim çalıştırıcısı genel işleyişi gereği etiketsiz test tahminleri de üretiyor ve yazıyor. Kural, bu tahminlerin **okunmadığını ve puanlanmadığını** söylüyor; “hiç dokunulmadı” denirse kodla çelişir.

**E3 — Mevsim farkı sınırlılığı doğru, ama sonuçların kapsamı daha açık çizilebilir.** Doğrulama ve testin farklı mevsimlere denk gelmesi ile erken durdurmanın doğrulamayı kullanması, bu analizin test dönemindeki dayanıklılığı ölçmediği ve doğrulama skorlarının iyimser olabileceği anlamına geliyor. Mevcut sınırlılık bu riskleri anıyor; makalede ayrıca bulguların DKASC doğrulama dönemiyle sınırlı olduğu açıkça söylenmeli.

## 4. Somut öneriler

**Ö1 —** Karar 20’nin girişini, deney kurallarının ne zaman belirlendiğini ve o sırada hangi sonuçların bilindiğini doğru yansıtacak şekilde düzeltin. Bunu eğitimler başlamadan önce yapın; ardından metin ile Kaggle kayıtları birbiriyle tutarlı olsun.

**Ö2 —** Karar 20 ve rapor metninde “test tahminleri puanlamaya veya analize alınmayacak; puanlama betiği yalnızca doğrulama tahminlerini okur” ifadesini kullanın. Test tahminlerinin eğitim sürecinde etiketsiz dosya olarak üretildiği gerçeğini saklamayın.

**Ö3 —** Gerçek eğitim kayıtlarında her model, hız ve tohum için cihazı ve `train config` değerlerini saklayın; puanlamadan önce bunların ana eğitimlerle eşleştiğini doğrulayın. Mevcut puanlama kodu hız, tohum, pencere parmak izi ve eğitim ayarlarını denetliyor; farklı ayarlı eğitimleri reddetmesi yerinde.

Kodun görünen akışında eğitim görevleri üç tohumla iki yeni hızda sekiz modeli planlıyor; karşılaştırma için 10⁻³’teki ana eğitimleri yeniden kullanıyor. Puanlama yalnız doğrulama tahminlerini yüklüyor, iki ufku da sabit biçimde raporluyor ve sonuçtan başarı eşiği çıkarmıyor. Ana eğitim kayıtlarına bağlı ortak dosyaların değişmediği beyanı bu incelemede bağımsız olarak doğrulanmadı. Eğitim ve puanlama çalıştırılmadı.

ONAY: hayır