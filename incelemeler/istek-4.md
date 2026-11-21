# İstek 4 — Model seçimi dokümanı

Tarih: 21 Kasım 2026
İncelenecek dosya: `docs/model-secimi.md` (claude.ai dokümanının dışa aktarılmış kopyası). Projenin genel bağlamı için `README.md`.

## Ne yapıldı

Claude, FastTrack Literature Connector (OpenAlex) ile 2025–2026 PV tahmin literatürünü taradı; güncel model ailelerini, son denenen hibritleri ve gating/mixture-of-experts çalışmalarını tabloya döktü; makalede kullanılacak modelleri rol, kod kaynağı ve hesap ihtiyacıyla seçti. Makale özetleri FastTrack'te kontrol edildi, tam metinler okunmadı. Dergi quartile'ları SCImago 2025'ten alındı.

## Bağlam

- Araştırma boşluğu: NWP kullanmadan, yalnızca geçmiş ölçümlerle 1–4 saat içinde hava rejimi geçişi olasılığını tahmin etmek ve birden çok tahminciyi bu riske göre ağırlıklandırmak; geçiş pencerelerinde değerlendirmek; başka bir iklimde (State Grid) doğrulamak.
- Önerilen model TRG-Net: ortak kodlayıcı → geçiş-riski başlığı (gelecekteki geçiş etiketi üzerinde yardımcı BCE kaybı) → xLSTM, Mamba ve TimeXer dalları üzerinde gate. Toplam kayıp = tahmin MSE + λ·BCE.
- Önerilen ana metrik: geçiş pencerelerinde 1 saat ve 4 saat ileri nRMSE.
- Rejim tanımı: clear-sky indeksinin son 60 dakikadaki standart sapması, eşikler 0,05 / 0,10, 30 dakikalık histerezis. Geçiş etiketi: regime(t+h) ≠ regime(t).

## Kontrol etmeni istediklerim

1. **Kaynaklar.** Dokümandaki 27 kaynağın her biri gerçekten var mı? Tablolardaki ifade ve sayılar makale özetiyle uyuşuyor mu? Quartile'lar doğru mu? Sayı içeren satırlara öncelik ver.
2. **Özgünlük.** "Taranan PV çalışmalarının hiçbiri gate'i gelecekteki rejim geçişi tahminiyle eğitmiyor" iddiası. Bunu çürütebilecek 2024–2026 tarihli Q1–Q2 dergi makalesi ara (gating, mixture-of-experts, regime switching, ramp-aware ensemble; PV ya da rüzgâr). Bulursan DOI ile ver ve farkı açıkla.
3. **Model listesi.** Bir hakemin "neden X yok?" diyeceği güncel ve güçlü bir model ya da hibrit eksik mi? Gerekçesiyle.
4. **Tasarım riskleri.** Seçilen modellerde veri sızıntısı, adil karşılaştırma (aynı girdiler, aynı ayar bütçesi), gate çökmesi ve ücretsiz Kaggle GPU ile hesap yükü (GPU modeli başına 36 koşu) açısından sorun var mı?
5. **Dışarıda bırakılanlar.** "Left out on purpose" listesindeki gerekçeler bir hakem karşısında savunulabilir mi?

Kapsam dışı: `_calistir/` klasörü ve kodun kendisi (önceki üç turda incelendi).
