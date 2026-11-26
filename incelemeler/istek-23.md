# İstek 23 — 19. paket, ikinci (son) tur: inceleme 22'nin düzeltmeleri

Tarih: 26 Kasım 2026

Bu, 19. paketin ikinci ve son turu. State Grid'in test bölümü henüz açılmadı. Bu turdan sonra sıra şöyle:
1. ağırlık kontrolünün resmi kaydı (temiz commit, bulutta);
2. önceki sonuç girdisi kontrolünün kaydı (proje bilgisayarında);
3. `score_transfer.py --rehearse` (doğrulama bölümleri);
4. tek resmi transfer puanlaması.

Yanıtlar `incelemeler/yanit-22.md`'de. Değişen ve yeni dosyalar:
- `scripts/check_transfer_weights.py` (yeni, K1)
- `scripts/check_score_inputs.py` (yeni, E2)
- `scripts/score_transfer.py`: `weights_check`; `check_applied`'a ağırlık karşılaştırması (K1)
- `tests/test_score_transfer.py` (2 yeni test; toplam 138)
- `docs/kararlar.md` (karar 9 notu ve karar 10'un puanlama maddesi), `docs/paper-trace.md`, `README.md`

## Kontrol etmeni istediklerim

1. K1 ve E2 kapandı mı?
2. Ağırlık kontrolü:
   - Bağı ikna edici biçimde kuruyor mu? (Dosya özeti = uygulama özetleri; ağırlıklar kaynak ve uygulama doğrulama tahminlerini yeniden üretiyor.)
   - 10⁻³ tolerans uygun mu? Gözlenen en büyük fark 4×10⁻⁶.
   - Test dosyası açılmadığı doğru mu?
3. `check_score_inputs.py`, karar 9 notundaki iddiayı makinece doğrulamaya yetiyor mu?
4. Resmi transfer puanlamasından önce değişmesi gereken başka bir şey var mı? Bu son tur.

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
