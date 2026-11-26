# İstek 21 — 18. paket, ikinci (son) tur: inceleme 20'nin düzeltmeleri

Tarih: 26 Kasım 2026
Bu, 18. paketin ikinci ve son turu. Test bölümü hâlâ hiçbir model için açılmadı. Bu turdan sonra test bir kez puanlanacak (`scripts/score_test_split.py`) ve 6. Kaggle oturumu (transfer) çalışacak.

Yanıtların tamamı `incelemeler/yanit-20.md`'de. Değişen ve yeni dosyalar:

- `scripts/score_test_split.py`: `validation_scores`, `same_scores`, `recheck_choices(df, data, fingerprint, inputs, common_val, sp)` (K2).
- `pvtr/transfer.py`: `irradiance_source`; `apply_run`'ın `irradiance` parametresi (K1).
- `scripts/run_transfer.py`: kontrolün her hedefte çağrılması (K1).
- `scripts/check_sg_irradiance.py` ve `results/data_checks/sg_irradiance.json` (+ kayıt) (Y1, Y2, E3).
- `docs/kararlar.md`: karar 10'un ışınım maddesi.
- `docs/paper-trace.md`, `README.md`.
- `tests/test_transfer.py`, `tests/test_score_test_split.py` (E4). Toplam 130 test.

## Kontrol etmeni istediklerim

1. **K1, K2, Y1, Y2, E3, E4 kapandı mı?**
2. **`irradiance_source`:**
   - Ham sütunun TSI'ya eşlendiğini yeterince güvenceye alıyor mu?
   - Temizliği `pvtr/data.load_state_grid`'inkiyle aynı mı?
   - Uç durumlar: eksik satırlar, birden fazla eşleşme, istasyon 2'deki yazım hatası.
3. **`recheck_choices`:**
   - Yeniden hesaplama `select_lambda.py` ve `select_version.py` ile birebir aynı mı?
   - Kuru çalıştırmada test tahmini açılmadığı doğru mu?
4. **Karar 10'un ışınım maddesi:**
   - İddialar artık verinin ve tanımlayıcının desteklediği kadar mı?
   - `check_sg_irradiance.py`'nin ölçüleri (özellikle mevsime göre düzeltilmiş açıklık sıralaması) bu amaca uygun mu?
5. **Test açılmadan önce değişmesi gereken başka bir şey var mı?** Bu son tur.

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
