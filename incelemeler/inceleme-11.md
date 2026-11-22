## 1. Kritik hatalar

**K1 — Serbest kapı, gelecekteki etiket gözetiminin etkisini tam ayırmıyor.** `λ = 0` iken BCE kaybı kalkıyor; ancak `p̂(t,h)` kapı tarafından kullanıldığı için tahmin kaybından gelen gradyan risk başlığına da ulaşabilir. Bu durumda başlık bütünüyle “gözetimsiz” değildir; kapı için tahmin kaybına göre sinyal öğrenebilir. Bu, “yalnızca gelecek rejim etiketi gözetiminin etkisi” yorumunu zayıflatır. Karşılaştırmada risk başlığına giden kapı gradyanının durdurulup durdurulmadığını tanımlayın; amaç BCE’nin etkisini ölçmekse bunu açıkça **BCE’siz** kontrol diye adlandırın. Amaç etiket gözetimi olmadan kapı yolunu da sınamaksa, `p̂`’nin kapıya nasıl sağlandığını sabitleyin.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — “Aradığımız çalışmalarda yardımcı hedef olarak kullanılmıyor” iddiası ve yakın çalışmaların yöntem açıklamaları hâlâ doğrulanmamış.** Teklif, Iqbal, Ding ve Wang/ADrift için tam metin kapı ayrıntılarının kontrolünü açık iş olarak bırakıyor; buna rağmen ilgili çalışmalar tablosu ve boşluk gerekçesi bu çalışmaların ne yaptığına dair kesin ifadeler içeriyor. Bu ifadeler, belirtilen arama kapsamıyla sınırlı olsa da, yöntemleri doğrulanmadan yeterince desteklenmiyor. [ADrift yayıncı kaydı](https://doi.org/10.1016/j.aei.2026.104781) makalenin varlığını ve künyesini destekler; kapı yöntemine ilişkin tablo iddialarını tek başına doğrulamaz.

**Y4 — Tam metin teyidi eksikliği giderilmemiş.** Yanıt belgesi bu incelemeyi açık iş olarak kaydediyor. Dolayısıyla Y4 karşılanmış değil: Iqbal, Ding ve ADrift için tam metin yöntem kontrolü yapılana kadar kapının girdisi, zamanı ve hedef gözetimi hakkındaki ayrıntıları “doğrulanmadı” diye işaretleyin veya ilgili kesin ifadeleri geçici olarak çıkarın.

## 3. Eksikler

**E1 — Etiketin model akışından ayrılması teklif içinde açıklanmış.** Kapı `p̂(t,h)` alıyor ve gerçek `y(t,h)` yalnızca BCE hedefi. Ancak `y` testte kapı girdisi değil; Oracle açıkça deploy edilemez üst sınır olarak tanımlanmış. Bu maddede kalan bir sızıntı görmüyorum.

**E2–E5 — Önceki eksikler belgelerde karşılanmış görünüyor.** Ablasyon tablosu uzman eğitimini belirtiyor; C-ramp ana tablodan çıkarılmış; TRG-Net’in pencere, ufuk, kayıp ve 15 dakika kapı girdisi sabitlenmiş; teklifin 11 kaynak girdisi için tür ve SCImago kategori/çeyrek tablosu eklenmiş. Karar 3 mimari makaleler için istisnayı açıkça kayda geçiriyor; bu, proje sahibinin belirttiği karar kapsamında kural ihlali değil.

## 4. Somut öneriler

**Ö1.** Serbest kapı için `p̂`’den risk başlığına gradyan akışını açıkça belirtin. `λ=0` kontrolünde bu akış sürüyorsa “gözetimsiz” ifadesini kullanmayın; durduruluyorsa uygulama kuralını yöntem tanımına ekleyin.

**Ö2.** Iqbal, Ding ve ADrift’in tam metin yöntemleri kontrol edilene dek araştırma boşluğunu ve tablodaki yöntem ayrıntılarını doğrulanmış bulgu gibi sunmayın.

Teklif, karar kaydı ve README arasında bu kontrolde saptadığım başka bir çelişki yok. README’nin derin hibritleri henüz içermediğini söylemesi mevcut depo aşamasını tarif ediyor.

ONAY: hayır