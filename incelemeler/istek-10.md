# İstek 10 — Güncellenmiş araştırma önerisi

Tarih: 21 Kasım 2026
İncelenecek dosya: `docs/teklif.md` (claude.ai'deki öneri dokümanının dışa aktarılmış kopyası). İlgili kayıtlar: `docs/kararlar.md` (kararlar), `docs/model-secimi.md` (model seçimi), `README.md` (şu ana kadarki sonuçlar).

## Ne yapıldı

Öneri dokümanı 18 Kasım'daki ilk sürümden bu yana alınan kararlara göre güncellendi:

- Önerilen model iki aşamalı meta-learner (C) yerine TRG-Net oldu: ortak kodlayıcı, geçiş-riski başlığı ve xLSTM, Mamba, TimeXer dalları üzerinde kapı, birlikte eğitiliyor. C artık yedek plan.
- Model listesi, rejim eşikleri (DKASC'de kilitli), State Grid'in iki kullanımı, ablasyon tablosu, metrikler, istatistik ve geçme kriteri `docs/kararlar.md` ile uyumlu hale getirildi.
- İki yanlış düzeltildi: clear-sky değerleri pvlib'den değil, geçmiş 30 günden nedensel bir zarftan geliyor; eksik değerler interpole edilmiyor.
- Risk bölümüne bugünkü bulgu eklendi: LightGBM için geçiş pencereleri DKASC'de yaklaşık %22 daha zor, State Grid'de belirgin biçimde değil.

## Kontrol etmeni istediklerim

1. Belge kendi içinde ve `docs/kararlar.md`, `README.md` ile tutarlı mı? Çelişen bir sayı, tanım ya da iddia var mı?
2. Araştırma boşluğu ve katkılar, `docs/model-secimi.md`'deki literatür bulgularına göre abartılı mı? Özellikle "none we found trains the gate with a forecast of future regime change" ve "Our literature searches ... found no such study".
3. TRG-Net'in tanımı uygulanabilir ve sızıntısız mı? Ortak kodlayıcı, risk başlığı ve kapı aynı anda eğitilirken risk başlığının hedefi (gelecekteki geçiş etiketi) bir yoldan girdiye sızabilir mi?
4. Ablasyon tablosu ana iddiayı sınamak için yeterli mi? Eksik ya da gereksiz bir sürüm var mı?
5. Q1–Q2 kuralı: kaynakçada bu kurala uymayan kayıt var mı? xLSTM, Mamba ve TimeXer'in konferans makalelerine nasıl atıf yapılmalı?

Kapsam dışı: zaman çizelgesi grafiği, `_calistir/`.
