# Yanıt 5 — İnceleme 5'e verilen kararlar

İncelenen: `docs/model-secimi.md`, ikinci tur. İnceleme sonucu: ONAY: hayır.
Bu paket iki turla kapatıldı (süreç kuralı: paket başına en fazla iki tur). Düzeltilmiş sürüm: `docs/model-secimi.md` (claude.ai dokümanı, revizyon 12).

| Madde | Karar | Gerekçe / yapılan |
| --- | --- | --- |
| K1 State Grid'de yeniden eğitim kuralı aşıyor | Ret, ama protokol genişletildi | "State Grid yalnızca doğrulama" kuralı, danışmanın "aynı algoritma 2–3 veri setinde denenmeli" şartıyla birlikte okunmalı: yöntemin başka iklimde tekrarı, orada yeniden eğitimi gerektirir. Kuralın amacı State Grid'de seçim ya da ayar yapılmaması; bu korunuyor. KURALLAR.md'deki 5. kural bu anlamı açıkça yazacak biçimde düzeltildi; ilk sürümdeki kısa ifade yanlış anlaşılmaya açıktı. İnceleyicinin istediği katı doğrulama da eklendi: DKASC'de eğitilen modeller yeniden eğitilmeden State Grid'e aktarılıyor (transfer). Bu yorum Görkem'in onayına sunuldu. |
| K2 Yüzdelik eşiklerin hangi bölmeden hesaplandığı yazılmamış | Kabul (belge) | Kodda eşikler zaten yalnızca eğitim bölümünden hesaplanıyor (`pvtr/regimes.py`, README sızıntı önlemleri madde 2). Protokola "eşikler, ölçekler ve kapasite vekili yalnızca her veri setinin kendi eğitim bölümünden" maddesi eklendi. |
| K3 "?" yer tutucusu ve 36 koşu hesabı | Kısmen ret | "?" belgede λ harfiydi; Windows PowerShell dosyayı UTF-8 yerine ANSI olarak okuduğu için bozuk göründü (inceleme 4'teki "RA²" ile aynı sorun). `incele.sh` artık incelenen dosyalara UTF-8 BOM ekliyor; belgeye de "λ (lambda)" yazıldı. Hesap kısmı kabul: "4 veri seti = DKASC ve State Grid istasyonları 1, 2, 6" açıkça yazıldı; transfer koşularının yalnızca çıkarım olduğu eklendi. |
| Y1 Guarino'nun tarihi | Kabul (not) | Makale önceden çevrimiçi yayımlanmış (online first): sayı tarihi 1 Aralık 2026, kayıt 21 Kasım 2026'da OpenAlex'te mevcuttu. Bu not tabloya eklendi. R² cümlesinin özetle tutarlı olduğunu inceleyici de doğruladı. |
| Y2 Husein kapsamı | Değişiklik yok | İnceleyici düzeltmenin tutarlı olduğunu doğruladı. |
| E1 Yalnızca başlığı okunan kayıtlar | Kabul | Kaynaklar bölümüne kural eklendi: yalnızca başlığı okunan kayıtlar, en azından özetleri okunmadan atıf yapılmayacak ve hiçbir iddiaya dayanak olmayacak. |
| Ö1 | Ret (K1 ile aynı) | Yukarıdaki gerekçe. |
| Ö2 | Kabul | K2 ile karşılandı. |
| Ö3 | Kabul | Y1 ile karşılandı. |
