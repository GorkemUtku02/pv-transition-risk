## 1. Kritik hatalar

**K1 — TimeXer lisansı kaynağa göre kanıtlanmamış.** Kod, TimeXer dosyalarını `Time-Series-Library` deposundan aldığını söylüyor; bu depo için MIT lisansı bulunduğu doğrulanıyor. Ancak `SOURCE.md`, atıf yapılan `thuml/TimeXer` deposunun lisans dosyası olmadığını ve dosyanın oradan değil aynı grubun diğer deposundan alındığını belirtiyor. Bu, kopyalanan dosyanın lisansını tek başına kanıtlamaz. Dosyanın gerçekten MIT lisanslı depodaki sürümden geldiğini commit ve dosya düzeyinde doğrulayın; aksi halde hak sahibinden izin alın veya yeniden uygulayın. [Time-Series-Library](https://github.com/thuml/Time-Series-Library), [TimeXer deposu](https://github.com/thuml/TimeXer)

**K2 — “Tüm atıflar Q1/Q2” kuralı mevcut belgelerde ihlal ediliyor.** `README.md` ve `docs/kararlar.md`, Mamba’yı arXiv ön baskısıyla kaynak gösteriyor; karar belgesi ayrıca bu kaynağa açık istisna tanıyor. Bu, kullanıcının proje kuralıyla çelişiyor. İlgili çalışmalarda kullanmayın; kodun mimari atfı için Q1/Q2 dergi kaynağı bulunamıyorsa bunu doğrulanamadı diye belirtin. Karar belgesindeki istisna da proje kuralıyla uyumlu hale getirilmeli. (Bu kod incelemesi, literatür için dergi çeyreği doğrulaması yapmadı.)

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — “Provenance sonucu kanıtlıyor” ifadesi fazla güçlü.** `.meta.json` dosyası içerik özeti ve kod hash’leriyle tutarlılık kontrolü sağlar; fakat kendi başına kaydın güvenilirliğini veya dosyaların o çalıştırmadan geldiğini kanıtlamaz. Ayrıca kod özeti yalnızca `pvtr/` ve `scripts/` altındaki `.py` dosyalarını kapsıyor; lisanslar, kaynak kayıtları, dokümanlar ve bağımlılık kilidi kapsam dışı. `check_provenance.py` kod farklarını ve bulunamayan girdileri yazdırıyor ama bunları hata saymıyor; yalnızca sonuç dosyası değişikliği ve girdi hash’i uyuşmazlığında başarısız oluyor. İfadeyi “kayıt tutarlılığını denetler” olarak daraltın ve kod farkı/girdi eksikliği için hangi durumların yeniden üretimi engellediğini açıkça belirtin.

**Y2 — Girdi hash denetimi dosya adını tekil kimlik gibi kullanıyor.** Kayıtta `inputs[].file` yalnızca basename. Denetleyici aynı ada sahip girdilerden ilk bulduğunu karşılaştırıyor; başka klasördeki asıl girdiyle eşleştiği garanti değil. Girdiler için repo göreli/tam yol ve veri kümesi kaydedilmeli; kontrol aynı yolu kullanmalı ve birden fazla eşleşme varsa belirsizliği hata saymalı.

**Y3 — Kayıtlı commit, kod hash’i ve çalışma ağacı aynı şey değil.** Çalışma ağacının `HEAD` değeri `6126248…`; pilot kaydında `5eb247e…` yazıyor. Çalışma ağacı ayrıca değişiklikler içeriyor. Bu tek başına pilot kaydının yanlış olduğunu göstermez; ancak commit alanı tek başına hangi kodun çalıştığını tanımlamıyor. Çalışma ağacı temiz değilse bunu kayda ekleyin; tam kod hash’inin de kayıtlı olması olumlu, fakat mevcut `check_provenance.py` kod farkını başarısızlık saymıyor.

**Y4 — Üç dönemlik hız ölçümü tam eğitim süresini güçlü biçimde tahmin etmiyor.** CSV’deki 30/60 epoch süreleri aritmetik olarak doğru: saniye/epoch × 12 × epoch sayısı / 3600. Fakat ölçüm yalnızca üç epoch ve tek tur; ısınma, epoch değişkenliği ve erken durdurmanın gerçek toplam süreye etkisi belirsiz. Değerleri “doğrusal üst sınır tahmini” olarak etiketleyin; planlamada birden fazla tekrar ve epoch bazında dağılım kullanın.

## 3. Eksikler

**E1 — Test kapsamı kodda var, fakat sonuç dosyası pakette test çalıştırma kanıtı taşımıyor.** `tests/test_deep.py` pencere hizalaması, gelecekten etkilenmeme, maskeli kayıp, ileri/geri geçiş ve tekrarlanabilir ilk epoch kaybını kapsıyor. Ancak bu incelemede testleri çalıştırmadım. Paylaşılan “61 test” sayısı tek başına bu paketin testlerini geçtiğini kanıtlamaz; test komutu, ortam ve sonuç kaydı ekleyin.

**E2 — Girdi hash doğrulaması tekrarlanabilir değil.** `results/data_checksums.txt` beklenen özetleri içeriyor ve `verify_data.py` bunları karşılaştırıyor; ancak bu incelemede ham veri dosyaları mevcut olmadığından sonuçlar bağımsız doğrulanamadı. `docs/data-sources.md` içindeki kaynak ve hash’leri veri dosyalarıyla yeniden eşleştiren çalıştırma çıktısını saklayın.

**E3 — Derin modeller için henüz sonuç yok.** İstek bunu açıkça belirtiyor; pilot yalnızca süre/bellek ölçümü. Dolayısıyla tahmin başarısı veya model üstünlüğü iddiası bu paketten çıkarılamaz.

## 4. Somut öneriler

**Ö1.** Provenance kontrolünü katılaştırın: girdi yollarını tekil kaydedin; eksik girdiyi ve kod farkını açıkça başarısız durum olarak tanımlayın; `LICENSE`, `SOURCE.md`, `requirements*.txt` ve ilgili yapılandırmaları da kod/env kaydına alın.

**Ö2.** TimeXer dosyalarının kaynağını dosya hash’i veya commit sabitlemesiyle kanıtlayın; MIT lisansının gerçekten kopyalanan dosyayı kapsadığını doğrulayın.

**Ö3.** Hız tablosuna “3 epoch, tek tekrar; doğrusal üst sınır tahmini” notu ekleyin ve daha sonra ısınma sonrası birkaç tekrarın medyanı ile saçılımını raporlayın.

**Ö4.** Aynı giriş penceresi, aynı hedefler ve aynı lineer çıkış biçimi üç modelde de kullanılıyor. TimeXer’in `use_norm=False` ayarı, sabit fiziksel ölçekleme ve ortak eğitim kaybı gerekçesiyle savunulabilir; fakat bu, TimeXer’in özgün tam modelini karşılaştırdığınız anlamına gelmez. Makalede sonucu “TimeXer encoder’ı ortak tahmin başlığıyla” diye tanımlayın. Kodlayıcı temsillerinin farklı boyutlarda olup başlık parametre bütçesini etkileyebileceğini de belirtin.

**Ö5.** Pencere, hedef ve gelecek vektörü uygulaması incelenen protokolle uyumlu görünüyor: hedefler `power_target` ile aynı satırlardan geliyor; split dışına taşan hedefler kullanılamıyor; geçmiş pencerenin önceki split’e uzanması yalnızca geçmiş ölçümleri kullandığı için sızıntı değil. `Pcs` önceki günlerden kurulduğundan, gündüz ve en çok dört saatlik hedefte gelecek zarfı bilinen girdi olarak kullanılabiliyor. Test sınırında bu koşulun ayrıca regresyon testiyle korunması yerinde olur.

ONAY: hayır