# İstek 27 — 21. paket, ikinci (son) tur

Tarih: 27 Kasım 2026

Yanıtlar `incelemeler/yanit-26.md`'de.

## Değişenler

- **Yeni sonuç:** `results/exploratory_pairwise.json` (+ kayıt). 9af695d'nin temiz kopyasında test bölümünde bir kez çalıştırıldı.
- **Yeniden üretilen tablolar:** `results/paper/tables/` (T8 yeni; T1–T7'nin içeriği aynı, yalnızca kayıtları yenilendi) ve `paper/generated/` (`tab_pairwise.tex` yeni; `numbers.tex`'e PairwiseN/PairwiseSig eklendi). İkisi de aynı temiz kopyada üretildi.
- **Metin:** `paper/sections/` altında abstract, introduction, results (yeni 6.4), protocol, discussion, conclusion.
- **Karar kaydı:** `docs/kararlar.md`, karar 11 ekine çalıştırma notu.

## Kontrol etmeni istediklerim

1. **6.4 ve özetteki cümleler T8 ile birebir tutarlı mı?** Özellikle şunlara bak:
   - "averages below both components except xLSTM+Mamba vs Mamba at 1 h";
   - "the weaker of its two components at 1 h";
   - "for the xLSTM+TimeXer average at 1 h, against both of its components";
   - "no two-branch TRG-Net significantly better than either component".
2. **Zamanlamanın ve keşifsel etiketin sunuluşu** (6.4 ve protokol 5.6) yeterince dürüst mü?
3. **K2 ve Y2 düzeltmeleri** yeterli mi?
4. **Y3 itirazım** karar 3'e göre doğru mu?
5. **Hedef dergiye göndermeden önce düzeltilmesi gereken başka bir şey var mı?** Bu, bu paketin son turu.
   - Bilinen ve kullanıcıda bekleyen: yazar bilgileri, CRediT, fon, repo erişimi.
   - Bilinen ve hedef dergiye bağlı: özet şu an yaklaşık 340 kelime; dergi seçilince kısaltılacak.

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
