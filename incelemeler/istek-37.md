# İstek 37 — 26. paketin ikinci (son) turu: ince ayarın düzeltilmiş tasarımı (karar 19 ve eki)

Tarih: 1 Aralık 2026

İnceleme 36'nın maddelerine yanıt `yanit-36.md`'de. Hiçbir ince ayar eğitimi yapılmadı, puanlama betiği hiç
çalışmadı. **Bu turla aynı anda** proje bilgisayarında eğitimler başlıyor (`_calistir/INCE_AYAR.bat`), çünkü bilgisayar
gece çalışamıyor. Bu tur eğitimi etkileyen bir hata bulursa etkilenen eğitimler yeniden yapılacak; bu, karar 19'un
ekinde yazılı. Puanlama hataları eğitimi etkilemez; puanlama eğitimler bittikten sonra, bu turun düzeltmeleriyle.

## Ne değişti

- **Karar 19'un eki** (`docs/kararlar.md`): birincil karşılaştırma (smart persistence), eğitim ayarlarının ve başlangıç
  ağırlıklarının denetimi, 28 günün boşluksuz olması, ekten önce proje sahibine gösterilen doğrulama skorları, yer ve
  kapsam (yalnız 28 gün, proje bilgisayarı).
- **Kod:** `pvtr/deep/finetune.py` (`START_ROLE`, `WEIGHTS_ROLE`, `last_days`'in boşluk kuralı),
  `scripts/run_finetune.py` (farklı dönem ve sabır reddediliyor; kayıt iki başlangıç girdisi listeliyor),
  `scripts/score_finetune.py` (`expected_config`, tam ayar ve ağırlık SHA-256 denetimi, `PRIMARY`),
  `tests/test_finetune.py` (7 test). Önceki kayıtların bağlı olduğu dosyalar değişmedi.
- `README.md`: durum ve birincil karşılaştırma.

## Neye bakılsın

1. İnceleme 36'nın K1, E1, E2 ve E3 maddeleri gerçekten kapandı mı?
2. Karar 19'un ekindeki "önceden görülenler" maddesi, doğrulama skorlarının ince ayar kararından önce görüldüğünü
   yeterince açık ve dürüst yazıyor mu? Bu bilgi kurallardan birini sonradan seçmeye açıyor mu?
3. Eğitimlerin bu turla aynı anda başlaması bir sorun yaratıyor mu (ör. bu turda bulunabilecek bir hatanın hangi
   eğitimleri geçersiz kılacağı açık mı)?
4. `score_finetune.py` yalnız 28 günlük aileyi karşılaştırıyor; bütün eğitim bölümüyle sıfırdan eğitimler yalnızca
   skor olarak raporlanıyor. Bu, kural metniyle tutarlı mı?

Bu, 26. paketin ikinci ve son turu.
