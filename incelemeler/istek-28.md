# İstek 28 — 22. paket, birinci tur: λ ızgarasının keşifsel genişletilmesi (karar 12)

Tarih: 28 Kasım 2026

## Ne var

- **Karar:** `docs/kararlar.md`, karar 12. Yeni eğitimden önce yazıldı.
- **Eğitim, yalnızca yeni dosyalarla:** `pvtr/deep/trg_extra.py` ve `scripts/train_trgnet_extra.py`.
  - Eski dosyalar (`trg_rules.py`, `trgnet.py`, `train_trgnet.py`, `kaggle_session.py`) bilerek değiştirilmedi. `trg_rules.py`'ye `EXTRA_LAMBDAS` eklemek, önceki ~120 kaydın hepsini `--strict`'te "code differs" yaptı; denendi ve geri alındı.
  - Yeni betik, `train_trgnet.main`'i olduğu gibi çağırıyor. İki şeyi değiştiriyor: komut satırında yalnızca karar 12'nin adlarını kabul ediyor; her eğitimin yeni sürecinde `run_trg_extra` üzerinden `planned_name`'i genişletiyor.
  - Bulutta duman testiyle denendi: CPU'da 1 dönem, 2 batch. Kayıt `trg_extra.py` ve `train_trgnet_extra.py`'yi kod dosyaları arasında listeliyor; `summary.json` λ = 0,3 diyor.
- **Nerede:** 6 eğitim (λ 0,3 ve 1,0 × tohum 0–2) proje bilgisayarında (RTX 4050), çünkü Kaggle oturum betiği değiştirilemiyor. Donanım farkı karar 12'de not edildi.
- **Analiz:** `scripts/lambda_extension.py`.
  - Doğrulamada: karar 5'in kuralı genişletilmiş ızgarada, yalnızca rapor için.
  - Testte: λ 0,3 ve 1,0'ın ana karşılaştırmanın karşılaştırılan modeline karşı karşılaştırması, 1 sa ve 4 sa. Holm 4 üzerinde. Diğer λ değerleri betimsel.
  - Doğrulama bölümünde, mevcut λ'lar yer tutucu yapılarak prova edildi; test dosyası açılmadı.
- **Tablolar:** T9 (`make_paper_tables.py`), `tab_lambda` ve `LamN`/`LamSig`/`LamValBest` makroları (`make_latex.py`).
- **Testler:** `tests/test_lambda_extension.py`, 4 yeni test (toplam 150).

## Kontrol etmeni istediklerim

1. **`run_trg_extra` ile yapılan geçici değiştirme güvenli mi?**
   - `trgnet.run_trg` ve `trgnet.planned_name` yalnızca yeni betiğin sürecinde ve her eğitimin kendi yeni sürecinde değiştiriliyor.
   - Eğitim ayarları, dosyalar ve kayıt, diğer TRG-Net eğitimleriyle birebir aynı mı?
   - Eski kayıtları bozmadan daha temiz bir yol var mı?
2. **Karar 12'nin tasarımı:**
   - Aile ve Holm kapsamı doğru mu?
   - Ana seçimin (λ = 0,1) ve ana testin değişmediği açık mı?
   - Testten sonra yapıldığı ve donanım farkı yeterince açık yazılmış mı?
3. **`lambda_extension.py`:** tahminler `score_test_split.py` ile aynı yoldan mı kuruluyor (karşılaştırılan model `rival.json`'dan, aynı satırlar, tohum eşleşmesi)? Test bölümünde bir kez çalıştırılmadan önce düzeltilmesi gereken bir hata var mı?
4. **`check_provenance --strict`:** bu commit'te T1–T8'in kayıtları "code differs: make_paper_tables.py" diyor. Tablolar, λ sonuçlarından sonra temiz commit'te yeniden üretilecek. Başka bir FAIL bekleniyor mu?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
