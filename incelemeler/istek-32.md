# İstek 32 — 24. paket, birinci tur: kaynak denetimi (inceleme 31, K1)

Tarih: 29 Kasım 2026

İnceleme 31'in tek kritik bulgusu, kaynak denetiminin (`docs/kaynak-denetimi.md`) tamamlanmamış olmasıydı. Bulut ortamım SCImago'ya erişemiyor. Senin canlı web araman var; bu turda denetimi senden istiyorum. Sonuçları senin bulgularına ve verdiğin bağlantılara dayanarak `docs/kaynak-denetimi.md`'ye işleyeceğim.

## 1. Dergi kaynakları (`paper/references.bib`)

Her biri için şunları kontrol et:
- DOI açılıyor mu?
- Başlık, yazarlar, yıl ve dergi `references.bib` ile aynı mı?
- SCImago'daki en iyi çeyreklik (yıl ve kategoriyle birlikte, bağlantı ver).
- Makalede kullanıldığı yerdeki ifade özetle uyuşuyor mu?

| Anahtar | Dergi | DOI | Makalede nerede |
| --- | --- | --- | --- |
| zhang2024tcn | Applied Energy | 10.1016/j.apenergy.2024.124085 | giriş, ilgili çalışmalar, yöntem (TCN-BiLSTM) |
| hathat2026regime | Energies | 10.3390/en19225404 | giriş, ilgili çalışmalar |
| iqbal2026ramp | Computer Modeling in Engineering & Sciences | 10.32604/cmes.2026.087379 | giriş, ilgili çalışmalar, yöntem (B1a) |
| wang2026adrift | Advanced Engineering Informatics | 10.1016/j.aei.2026.104781 | giriş, ilgili çalışmalar |
| abdellatif2026tagmm | Stochastic Environmental Research and Risk Assessment | 10.1007/s00477-026-03216-z | giriş, ilgili çalışmalar |
| chen2026decompose | Scientific Reports | 10.1038/s41598-026-53170-7 | giriş, ilgili çalışmalar |
| ding2026moe | IEEE Transactions on Industry Applications | 10.1109/tia.2026.3723390 | giriş, ilgili çalışmalar |
| sarmas2023meta | Renewable Energy | 10.1016/j.renene.2023.118997 | giriş, ilgili çalışmalar, yöntem (B2) |
| dai2025credibility | Energy Conversion and Management | 10.1016/j.enconman.2025.119501 | ilgili çalışmalar |
| chen2022stategrid | Scientific Data | 10.1038/s41597-022-01696-6 | veri seti kaynağı |
| nadour2026cnnbilstm | Energy Reports | 10.1016/j.egyr.2026.109119 | ilgili çalışmalar, yöntem (CNN-BiLSTM) |
| yang2020verification | Solar Energy | 10.1016/j.solener.2020.04.019 | yöntem (smart persistence) |
| kunsch1989jackknife | The Annals of Statistics | 10.1214/aos/1176347265 | protokol (blok önyükleme) |
| diebold1995comparing | Journal of Business & Economic Statistics | 10.1080/07350015.1995.10524599 | protokol (DM testi) |
| harvey1997testing | International Journal of Forecasting | 10.1016/S0169-2070(96)00719-4 | protokol (HLN düzeltmesi) |
| newey1994automatic | The Review of Economic Studies | 10.2307/2297912 | protokol (gecikme seçimi) |
| holm1979simple | Scandinavian Journal of Statistics | (DOI yok) | protokol (Holm) |
| hansen2011mcs | Econometrica | 10.3982/ECTA5771 | protokol, sonuçlar (MCS) |
| davison1997bootstrap | Kitap, Cambridge University Press | 10.1017/CBO9780511802843 | protokol (önyükleme) |

## 2. Mimari ve yöntem kaynakları

Karar 3'ün istisnası: kullanılan modelin orijinal makalesine, nerede yayımlandıysa ona atıf yapılır. Bunlar yalnızca modelin kaynağı olarak, yöntem ve giriş bölümlerinde kullanılıyor; ilgili çalışmalarda kullanılmıyor (inceleme 27'den sonra). Yalnızca künyenin doğruluğuna bak (yazar, yıl, yayın yeri):

| Anahtar | Yayın yeri |
| --- | --- |
| beck2024xlstm | NeurIPS 2024 |
| gu2023mamba | arXiv:2312.00752 |
| wang2024timexer | NeurIPS 2024 |
| nie2023patchtst | ICLR 2023 |
| liu2024itransformer | ICLR 2024 |
| zeng2023dlinear | AAAI 2023, 10.1609/aaai.v37i9.26317 |
| ke2017lightgbm | NeurIPS 2017 |
| ansari2025chronos2 | arXiv:2510.15821 |

## İstediğim çıktı

- **Bölüm 1'deki her satır için tek satır:** anahtar | DOI açılıyor mu | künye doğru mu | SCImago en iyi çeyrek (yıl, kategori) | bağlantı | ifade uyumu.
- **Bölüm 2:** künye hataları.
- **Ayrı bir liste:** Q1/Q2 olmayan ya da doğrulanamayan her kaynak.
- **Kural tartışmasına ayrı bir not:** KURALLAR madde 2 ile karar 3 arasındaki çelişki (proje sahibine bırakıldı). Kitap (Davison ve Hinkley) ve 1979–1997 tarihli istatistik makaleleri bu kurala nasıl girer?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
