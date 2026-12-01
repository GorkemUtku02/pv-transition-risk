# İstek 36 — 26. paket, birinci tur: yeni tesiste ince ayarın tasarımı (karar 19), eğitimden önce

Tarih: 1 Aralık 2026

Proje sahibi, dergiye gönderimden önce bir deney daha istedi: State Grid istasyonlarında, DKASC'de eğitilmiş
modellerin istasyonun kendi verisiyle ince ayarı. Kurallar `docs/kararlar.md` karar 19'da; hiçbir ince ayar eğitimi
yapılmadı, puanlama betiği hiç çalışmadı. Bu tur yalnızca tasarımı ve kodu inceliyor; eğitimler bu turun düzeltmeleri
commit'lendikten sonra proje bilgisayarında başlayacak.

## Ne değişti

- **Karar 19** (`docs/kararlar.md`): modeller, veri (her istasyonun eğitim bölümünün son 28 günü; proje sahibi
  kapsamı süre yüzünden buna sınırladı), öğrenme hızı 10⁻⁴, diğer bütün ayarlar sıfırdan eğitimle aynı, aynı 28
  günle sıfırdan eğitim, puanlama ve istatistik, yorum sınırları. 63 eğitim, proje bilgisayarında.
- **Kod** (yalnızca yeni dosyalar; önceki kayıtların bağlı olduğu dosyalar değişmedi):
  - `pvtr/deep/finetune.py`: `last_days`, başlangıç ağırlıklarının SHA-256 kontrolü, eğitimin kendi sürecinde model
    fabrikasının ağırlık yükleyen bir fabrikayla değiştirilmesi (karar 12'deki `trg_extra` yöntemi), sonra
    `run_one` / `run_trg` değişmeden.
  - `scripts/run_finetune.py`: zamanlayıcı (`run_transfer.py`'ninki), ışınım sütunu ve pencere sütunları kontrolü,
    görevler, `--smoke`.
  - `scripts/score_finetune.py`: bir kez puanlama ve `--rehearse`; eğitim türü kontrolü (öğrenme hızı, başlangıç
    girdisi), aileler, karşılaştırmalar, Holm.
  - `tests/test_finetune.py` (6 test; toplam 167, hepsi geçti).
- `README.md`, `KOD_HARITASI.md`: yeni deney ve dosyalar.

## Neye bakılsın

1. **Önceden sabitleme:** Karar 19'daki kurallar, sonucu görmeden belirlenmiş bir deney için yeterince kesin mi?
   Sonradan seçim yapmaya açık bir boşluk (ör. dönem sayısı, hangi karşılaştırmanın ana olduğu, Holm ailesi) var mı?
2. **Adillik:** İnce ayarlı, sıfırdan eğitilmiş ve sıfır atışlı modeller aynı pencerelerde, aynı satırlarda ve aynı
   ayarlarla mı karşılaştırılıyor? Doğrulama bölümünün tamamının erken durdurmada kullanılması gibi sınırlılıklar
   doğru yazılmış mı?
3. **Kod:** `last_days` doğru mu (yalnızca eğitim satırları, tam 28 tarih, girdi ve hedefler değişmeden)? Ağırlık
   yükleme gerçekten eğitimin kendi sürecinde mi oluyor ve önceki eğitimlerin kayıtlarını bozabilecek bir değişiklik
   var mı? `score_finetune.py` yanlış eğitimi (ör. öğrenme hızı ya da başlangıcı farklı) reddediyor mu?
4. **Karar 10 ile ilişki:** daha önce dışarıda bırakılan yerinde eğitimlerin (bütün eğitim bölümüyle sıfırdan)
   yalnızca skor olarak raporlanması açık ve dürüst biçimde yazılmış mı?

Bu, 26. paketin birinci turu.
