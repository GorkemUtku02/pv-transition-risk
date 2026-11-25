## 1. Kritik hatalar

**K1 — Karar 4’ün yeni ana iddiası doğrulama sonuçları görüldükten sonra seçilmiş.** Karar bunu saklamıyor: tekil uzmanların doğrulama skorları ve sohbet içinde hesaplanan “her satırda en iyi uzman” skoru görülmüş; yeni bileşen havuzu ve ana iddia bundan sonra belirlenmiş. Test skorlarının açılmamış olması test sızıntısını önlüyor, ancak yeni iddiayı önceden belirlenmiş doğrulayıcı hipotez yapmıyor. Makalede bunu açıkça **sonuçlar görüldükten sonra yeniden tanımlanmış, keşifsel ana analiz** olarak sunun; “önceden belirlenmiş” veya bağımsız doğrulayıcı kanıt gibi göstermeyin. Eski iddiayı da planlandığı gibi sonuç ne olursa olsun raporlayın.

Bu nedenle paket, eğitimin teknik hazırlığı açısından **onaylanabilir**, fakat Karar 4’e dayanarak makalede doğrulayıcı ana iddia kurulması açısından **onaylanamaz**.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — İnceleme 15’in düzeltmeleri: mevcut dosya kanıtlarıyla büyük ölçüde tutarlı.** `validation_scores.csv.meta.json`, `425bbf2` ve `worktree: clean` kaydını taşıyor; `select_rival` tam hassasiyetli `nRMSE %` değerleri üzerinden sıralıyor ve eksik havuzda hata veriyor. `window_observed` da `np.isfinite` kullanıyor. İnceleme 15 yanıtındaki ilgili açıklama ve `score_validation.py` docstring’i mevcut görünüyor. Bunlar K1, Y2, Y3, E2 ve E3’ü kapatıyor. Faz 1 kayıtlarının istenen commit’te temiz olduğunu metadata dosyalarında gördüm. **Bulut test raporunun da 425bbf2’de yeniden üretildiği** iddiasını bu çalışma ağacındaki metadata ile kesin olarak doğrulayamadım; mevcut `linux-cuda.xml` kaydı farklı commit gösteriyor. Kayıtların a856034’te depoya girdiği bilgisi Git geçmişiyle uyumlu; fakat bu tek başına raporun istenen commit’te üretildiğini kanıtlamıyor. Önem: test raporunun hangi kodu kapsadığı. Düzeltme: 425bbf2 raporunun arşivlenmiş kaydını veya paket kaydını makale kanıt zincirinde saklayın.

**Y2 — TRG-Net’in test tahmin dosyalarında doğrudan etiket alanı yok.** `run_trg`, test NPZ’sine hedef veya rejim etiketi yazmıyor. Tahmin sırasında Oracle `y_risk` değerini kapıya alıyor; bu nedenle Oracle test tahminleri gerçek test etiketine bağlıdır. Karar ve teklif bunu dağıtılabilir olmayan bir üst sınır olarak tanımlıyor. Makalede Oracle’ı kullanılabilir model veya etiketsiz test tahmini gibi sunmayın. Kaynak: `pvtr/deep/trgnet.py` ve `docs/kararlar.md` Karar 5.

**Y3 — Ortak kodlayıcının ayrı GRU olması kodla ve kararla tutarlı.** Dal uzmanları `e` durumunu kullanmıyor; risk başlığı ve kapı kullanıyor. Bu, tek başına bir kod çelişkisi değil. Bununla birlikte TRG-Net’e ek kapasite getiriyor. Karşılaştırma “uzmanları basitçe birleştirmenin” etkisini tek başına izole etmiyor; sonuçları kapasite ve mimari farklarıyla birlikte yorumlamak gerekir.

**Y4 — λ seçimi doğrulama verisini birden çok seçimde kullanıyor.** `select_lambda.py`, DKASC doğrulamasında 1 saat ve 4 saat geçiş nRMSE ortalamasını kullanıyor; ana karşılaştırma modeli de aynı doğrulama bölümünden seçilecek. Test açılmadığı için bu doğrudan test sızıntısı değildir ve karar 5’le uyumludur. Ancak doğrulama skorları seçim amacıyla kullanıldığından makalede bunları bağımsız performans kanıtı gibi yorumlamayın; test çıkarımı asıl değerlendirme olmalı.

## 3. Eksikler

**E1 — Kodun istenen 106 testle geçtiğini bu incelemede doğrulamadım.** Testleri çalıştırmadım; ayrıca mevcut çalışma ağacında yeni TRG-Net dosyaları ve karar belgeleri değiştirilmiş/eklenmemiş durumda. İstek 16’nın eğitim öncesi paketi olduğu için bulut oturumunda paket kontrolü ve test raporunun bu kod sürümünü kapsaması gerekli.

**E2 — Bileşen karşılaştırması parametre eşitlenmiş değil.** TRG-Net yaklaşık üç uzman dalı ve ek GRU/risk/kapı bileşenleri içerirken ikili ortalamalar iki uzman modeli kullanıyor. Bu, ana havuz karşılaştırmasını geçersiz kılmaz; fakat üstünlük görülürse bunu yalnızca risk kapısının katkısı olarak atfetmek savunulamaz. Parametre sayısı, eğitim maliyeti ve kapasite farkını raporlayın; sınırlılığı açıkça yazın.

**E3 — λ adları ve eğitim CLI’si karar 5’teki adaylarla sınırlanmıyor.** `parse_name` sıfırdan büyük herhangi bir λ’yı kabul ediyor; `train_trgnet.py` de bunu çalıştırabilir. Planlanan Kaggle oturumu yalnızca belirtilen değerleri kullanıyor; yine de gelecekte yanlışlıkla yeni değer eğitilmesini önlemek için ızgara ve kontrol değerlerini açıkça doğrulamak faydalı olur.

## 4. Somut öneriler

**Ö1 — Karar 4’ün makaledeki statüsünü doğru adlandırın.** Değişikliğin 25 Kasım’da, doğrulama sonuçları görüldükten ve test açılmadan yapıldığını yöntem bölümünde açıklayın. Yeni analiz için “keşifsel” ifadesini kullanın; eski ana iddianın sonucunu da ikincil/betimsel sonuç olarak raporlayın.

**Ö2 — TRG-Net’in iddiasını dar tutun.** BCE, dal uzmanlarına değil ortak risk başlığına ve kapıya gradyan sağlıyor; dallar tahmin kaybıyla öğreniyor. No-BCE kontrolü bu tasarımla tutarlı ve etiket denetiminin ek katkısını sınar. Sonucu “gelecek etiket denetimi risk kapısına yardımcı oldu” çerçevesinde yorumlayın; tüm model bileşenlerinin BCE ile eğitildiğini söylemeyin.

**Ö3 — Oracle’ı ayrı ve açık etiketleyin.** Gerçekleşmiş test etiketiyle kapılandırılmış Oracle tahminlerini yalnızca erişilemez üst sınır/diagnostik olarak verin; ana model puanlamasına veya dağıtım iddiasına katmayın.

**Ö4 — Eğitim öncesi kayıtları tamamlayın.** Kaggle paketi bu çalışma ağacındaki son kodu içermeli; paket kontrolü ve GPU test raporu aynı paket sürümünü kapsamalı. λ seçim dosyası ve rakip seçimi test tahminleri açılmadan, provenance kayıtlarıyla üretilmeli.

**Ö5 — Kod-belge uyumu genel olarak iyi.** README, teklif, paper-trace, Karar 5 ve TRG-Net uygulaması ana mimari, λ kuralı, erken durma ve etiket kullanımı konusunda uyumlu. Oturum kaydındaki kod değişikliği için “not” yaklaşımı makul: oturum kaydı tek başına sonuç kanıtı değil; üretilen her koşunun kendi provenance denetimi sürüyor.

ONAY: hayır