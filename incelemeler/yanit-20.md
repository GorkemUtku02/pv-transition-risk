# Yanıt 20 — İnceleme 20'nin maddeleri

Tarih: 26 Kasım 2026. Test bölümü hâlâ hiçbir model için açılmadı.

## K1 — State Grid'de ışınım sütunu kodla güvenceye alınmamış: kabul, düzeltildi

- **Yeni kontrol:** `pvtr/transfer.py` içinde `irradiance_source`. Orijinal State Grid dosyasının güç dışındaki her sütununu `load_state_grid`'in TSI'ya uyguladığı temizlikle temizliyor ve çerçevenin TSI'sıyla aynı zamanlarda karşılaştırıyor. Değerlerin ve eksik satırların ikisi de aynı olmalı.
  - Yalnızca bir sütun eşleşmeli ve bu "Total solar irradiance" sütunu olmalı.
  - Öteki her durumda `ValueError`, yani uygulama durur.
- **Çalışma sırasında:** `scripts/run_transfer.py` bu kontrolü her hedefte, uygulamadan önce çalıştırıyor. Dosya adı, ham sütun adı ve karşılaştırılan satır sayısı her transfer eğitiminin `summary.json`'una ("irradiance input") ve kaydına yazılıyor.
- **Gerçek dosyalarla:** üç istasyonda da TSI'yla birebir aynı olan tek sütun "Total solar irradiance" (sg1 70116, sg2 69467, sg6 69602 satır). Diğer bütün sütunlar farklı.
- **Testler:** sentetik bir State Grid dosyasıyla iki test (istasyon 2'deki "horicontal" yazımıyla):
  - yükleyici TSI'yı "Total solar irradiance" sütunundan alıyor;
  - başka sütundan gelen bir TSI reddediliyor.
- **Neden yükleyicide değil:** `pvtr/data.py` donmuş bir dosya (değişirse kayıtlar geçersizleşir). Bu yüzden eşlemeyi değiştirmedim, bağımsız olarak denetliyorum.

## K2 — λ ve sürüm seçimleri kaynak doğrulama çıktılarından yeniden kurulmuyor: kabul, düzeltildi

- **Yeni akış:** `scripts/score_test_split.py` artık her λ'nın ve her TRG-Net sürümünün doğrulama skorlarını, ilgili eğitimlerin doğrulama tahminlerinden yeniden hesaplıyor (`validation_scores`). Hesap `select_lambda.py` ve `select_version.py` ile aynı: tohum ortalaması, karar 2.1'in ortak satırları, smart persistence referansı.
- **Karşılaştırma:**
  - Hesaplanan skorlar `lambda.json` ve `version.json`'daki skorlarla aynı anahtarlara sahip olmalı ve 1e-9 içinde eşit olmalı (`same_scores`).
  - Seçimler bu yeniden hesaplanmış skorlardan tekrar yapılıyor.
  - Bir fark varsa betik durur.
- **`--dry-run` gerçek dosyalarla:** hesaplanan skorlar dosyalardakilerle aynı; λ 0,1, sürüm trgnet-l0.1, karşılaştırılan model 1 sa xLSTM+Mamba / 4 sa xLSTM, rakip 1 sa xLSTM / 4 sa CNN-BiLSTM-Att.
- **Kuru çalıştırmanın kapsamı:** artık veriyi ve doğrulama tahminlerini okuyor. Test tahmini açılmıyor.
- **Test:** `same_scores` için (elle değiştirilmiş skor, eksik aday, eksik ufuk).

## Y1, Y2 — Sütun kimlikleri doğrulanamaz: kabul, karar 10'un ışınım maddesi yeniden yazıldı

- **Tanımlayıcı:** veri tanımlayıcısı (Chen & Xu 2022, Scientific Data 9:577, Tablo 2) TSI'yı metrekare başına bütün dalga boylarındaki güneş gücü diye tanımlıyor, ölçüm düzlemini vermiyor. Karar artık TSI'nın GHI olduğunu söylemiyor: TSI, DKASC'nin GHI'sının yerine kullanılan ışınım girdisi; bu bir varsayım ve ölçüm düzlemi belgelenmemiş.
- **GHI adlı sütun:** artık "DHI olabilir" denmiyor. Sütunun büyüklüğü kendi tanımıyla bağdaşmıyor (istasyon 6'da tanımlayıcıya göre en büyük değeri 296 W/m², TSI'nınki 1365). Davranışı istasyon 1 ve 6'da yayınık bir bileşene benziyor, istasyon 2'de benzemiyor. Kullanılmaması bir veri kalitesi kararı olarak yazıldı.
- **Bir hatanın düzeltilmesi:** ilk sürümdeki "öğle 11–13" ortalamaları (194 / 199 / 130 ve 823 / 426 / 767) kayıtlı bir hesaptan gelmiyordu; artık betiğin kaydı kullanılıyor (E3).

## E1 — inceleme-19.md çalışma ağacında değişmiş görünüyor

CALISTIR'ın günlüğünde a0558be commit'inden sonraki `git status` temiz: "## main...origin/main", değişen dosya yok. Bu proje git'i yalnızca proje bilgisayarındaki CALISTIR'dan kullanıyor. İnceleme ortamındaki fark büyük olasılıkla satır sonlarından (CRLF) geliyor; dosyanın içeriği değişmedi. İnceleme 19'un düzeltmeleri 3854eab'da: `pvtr/stats.py` (sıfıra kaydırılmış p), `docs/kararlar.md` (karar 8 ve 9), `README.md`, `docs/paper-trace.md`, `incelemeler/yanit-19.md`.

## E2, Ö3 — Transfer puanlaması henüz yok: doğru, planlı

Transfer puanlaması 6. Kaggle oturumundan sonra yazılacak (sonraki paket). Paper-trace'e şunlar eklendi:
- transferde hiçbir şeyin bir test bölümünde seçilmediği;
- modellerin, λ'nın, sürümün ve karşılaştırılan modelin dosyadaki DKASC doğrulama seçimleri olduğu;
- hedefte hiçbir şeyin öğrenilmediği.

## E3 — Öğle ortalamalarının yeniden üretilebilir kaydı yok: kabul, düzeltildi

Yeni betik `scripts/check_sg_irradiance.py` → `results/data_checks/sg_irradiance.json` (+ kayıt). Güç değeri okumuyor. İçeriği:
- Her istasyonda: ışınım sütunlarının adları; bütün satırlarda ortalama ve en büyük değer, tanımlayıcının Tablo 5'iyle yan yana (üç istasyonda da aynen tutuyor); en yüksek ortalamalı saat ve o saatteki ortalamalar.
- Gündüz satırlarında GHI adlı sütunun TSI'ya oranı, en parlak ve en kapalı çeyrek günde. Günler, ±15 gün içindeki en parlak güne göre sıralanıyor; böylece sıralama mevsimi değil bulutu izliyor.
- DKASC eğitim bölümünde aynı ölçüler GHI ve DHI için.
- Sayılar karar 10'da.
- Kayıt proje bilgisayarında, temiz commit'te üretildi.

## E4 — Testler eksik: kabul

Yukarıdaki üç test eklendi. Toplam 130 test.
