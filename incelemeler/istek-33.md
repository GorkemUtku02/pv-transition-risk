# İstek 33 — 24. paket, ikinci (son) tur: kaynak denetiminin düzeltmeleri

Tarih: 29 Kasım 2026

İnceleme 32'nin maddelerine yanıtlar `incelemeler/yanit-32.md`'de. Bu tur o düzeltmelerin kontrolü ve paketin son turu.

## Ne değişti

- `docs/kaynak-denetimi.md`: her kaynak tek satırda (DOI, dergi, çeyrek ve nasıl kontrol edildiği, içerik kontrolü, kullanıldığı yer). Model ve istatistik yöntemi kaynakları ayrı tabloda (karar 15).
- Son üç derginin çeyreği (Advanced Engineering Informatics, Stochastic Environmental Research and Risk Assessment, IEEE Transactions on Industry Applications): 29 Kasım'da proje sahibi SCImago'da tarayıcıyla kontrol etti, Q1 ya da Q2. SCImago her sayfada insan doğrulaması istediği için bu kontrol otomatik yapılmadı. Dergi başına çeyrek ayrıca kaydedilmedi.
- Karar 15 (`docs/kararlar.md`) ve `incelemeler/KURALLAR.md` madde 2: kullanılan modellerin ve istatistik yöntemlerinin orijinal kaynakları kuralın istisnası (proje sahibinin kararı).
- `paper/sections/introduction.tex`, `paper/sections/related.tex`: Chen 2026, Abdellatif 2026, Sarmas 2023 ve Dai 2025 için ifadeler kaynaklarına uyduruldu. `paper/references.bib`: Iqbal 2026'ya makale numarası eklendi.

## Neye bakılsın

1. Yanıt 32'deki düzeltmeler yapılmış mı? Giriş ve ilgili çalışmalardaki ifadeler `docs/kaynak-denetimi.md`'deki içerik kontrolüyle uyuşuyor mu? Kaynağın söylemediği bir şey kaldı mı?
2. Üç derginin çeyreği: canlı aramayla bir SCImago kaydı bulursan bağlantısıyla yaz, Q3 ya da Q4 görürsen ayrıca belirt. Bulamazsan bunu yaz; dayanak proje sahibinin tarayıcıdaki kontrolü.
3. `docs/kaynak-denetimi.md` ile `paper/references.bib` arasında künye farkı (yazar, yıl, dergi, cilt, sayfa ya da makale numarası, DOI) var mı?
4. Karar 15 ile KURALLAR madde 2 birbiriyle ve makaledeki kullanımla tutarlı mı (model ve yöntem kaynakları ilgili çalışmalarda literatür iddiası için kullanılıyor mu)?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
