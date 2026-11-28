## 1. Kritik hatalar

- **K1 — Test betiği yeni eğitim kayıtlarının tamamlığını doğrulamıyor.** `lambda_extension.py`, `score_test_split.py` içindeki `test_forecasts_of()` yolunu kullanıyor. Bu yol seçim kapısını ve veri parmak izini kontrol ediyor; fakat `run_status()` ile her koşunun provenance kaydını ve tahmin dosyası SHA-256 özetini doğrulamıyor. Böylece eksik veya sonradan değişmiş bir yeni tahmin dosyası, test karşılaştırmasına girebilir. Testi çalıştırmadan önce her yeni koşu için `run_status()` kontrolü eklenmeli ya da çalıştırma öncesi altı koşunun tamamı ayrıca doğrulanıp bu doğrulama kayda alınmalı.

## 2. Yanlış veya doğrulanamayan iddialar

- **Y1 — “GPU farkı tohumlar arası farkla aynı türden bir oynama.”** Karar 12’de bu ifade savunulamayacak kadar kesin. Farklı GPU, işletim sistemi ve PyTorch sürümünün yarattığı sayısal farkın büyüklüğünün tohum etkisiyle aynı olduğu gösterilmemiş. Bunu “donanım/yazılım ortamı farklıdır; sonuçlarda sayısal fark yaratabilir” diye yazın ve RTX 4050/Windows/torch 2.11 ayrıntılarını raporlayın.

## 3. Eksikler

- **E1 — Önceden belirlenmiş analiz değil.** Karar 12, test bölümleri açıldıktan sonra yazıldığını açıkça söylüyor; makalede bu analiz keşifsel ve test sonrası olarak etiketlenmeli. Metin bunu şimdiden yeterince açık kılıyor.
- **E2 — Strict provenance bu commit’te henüz temiz değil.** `python scripts/check_provenance.py --strict` çıktısında beklenen T1–T8 ve `tables.md` için `make_paper_tables.py` kod farkı FAIL’leri var. Ayrıca `results/pilot_timing.csv` için eski kod farklarından ayrı bir FAIL mevcut. Temiz commit’te tabloları yeniden üretmek ilk grubu çözebilir; pilot timing kaydı ise ayrıca ele alınmadan strict kontrol tamamen geçmeyecek.
- **E3 — Çalıştırma öncesi kayıt koşulu belirtilmeli.** Yeni altı eğitimin her birinde `run_status()` geçmeli ve seçilen modelin test tahminleri test kapısından açılmalı. Bu koşul sağlanmadan sonuç makale tablosuna taşınmamalı.

## 4. Somut öneriler

- **Ö1 — Geçici değiştirme tasarımı kabul edilebilir.** `train_trgnet_extra.py` yalnızca karar 12 adlarını kabul ediyor; eğitimi taze süreçte `run_trg_extra` üzerinden gönderiyor. `run_trg_extra`, yeni süreç içinde `planned_name` doğrulamasını genişletip asıl `run_trg` fonksiyonunu çağırıyor. Bu, eski eğitim kodunu ve eski kayıtların hash’lerini değiştirmeden yeni λ’ları çalıştırıyor. Duman testi de yeni kod dosyalarının kayda girdiğini gösteriyor. Daha temiz ve kayıtları koruyan seçenek, aynı türde yeni bir sarmalayıcı/özel betik yaklaşımıdır; eski `trg_rules.py` doğrulamasını değiştirmek kayıtları geçersiz kılardı.
- **Ö2 — Holm ailesi doğru tanımlanmış.** İki yeni λ × iki ufuk = dört karşılaştırma; yalnızca bu dört karşılaştırma Holm ailesine alınıyor. Üstünlük üst sınırı ile Holm düzeltilmiş p-değerinin birlikte aranması karar 11’in raporlama kuralıyla uyumlu.
- **Ö3 — Ana seçim/test korunuyor.** Kod `lambda.json` ve `rival.json` üzerinden mevcut seçimi okuyor; 0,3 ve 1,0 sonuçları `exploratory_lambda.json` içinde ayrı raporlanıyor. 1 saat için `xlstm+mamba`, 4 saat için `xlstm` karşılaştırıcıları kayıtlı seçimlerle eşleşiyor. Ana λ = 0,1 değişmiyor.
- **Ö4 — Tahmin kurulum yolu eşleşiyor.** Betik `score_test_split.py` fonksiyonlarını ve aynı ortak test satırlarını kullanıyor; tohum tahminlerini eşleştirerek `compare()` çağırıyor. Kurulu karşılaştırıcılar `rival.json`’daki her iki karşılaştırıcıyı da kapsıyor. Test açılmadan önce düzeltilmesi gereken somut yeni sorun K1’deki kayıt bütünlüğü kontrolü.
- **Ö5 — Strict kontrolün sonraki adımı.** Tabloları temiz commit’te yeniden üretip strict kontrolü tekrarlayın; `pilot_timing.csv` FAIL’ini bu tablolardan bağımsız olarak çözün veya kâğıt için kullanılmayan bir kayıt olduğunu açıkça sınırlayın.

ONAY: hayır