## Kritik hatalar

Yok. İncelediğim sonuç dosyalarında veya metinde, belirtilen protokol kurallarını ihlal eden bir durum bulmadım.

## Yanlış veya doğrulanamayan iddialar

Yok. Özellikle:

- `exploratory_lambda.json` içindeki Holm ailesi, iki ufuk × λ=0,3 ve 1,0 olarak dört karşılaştırmadan oluşuyor. İki ölçütlü anlamlılık kuralı—üst sınırın 0’dan küçük olması ve Holm düzeltilmiş p-değerinin 0,05’in altında kalması—tabloda tutarlı uygulanmış; sonuç 0/4.
- “Every difference was positive” ifadesi bu dört karşılaştırmanın hepsi için doğru.
- Genişletilmiş doğrulama ızgarasında λ=1 en iyi değeri alıyor; T9’a göre testte λ=0,001 ve λ=0 kontrolü, λ=0,3 ve 1’den daha düşük hata veriyor. 6.5’teki iddialar T9 ve `exploratory_lambda.json` ile uyumlu.
- 7.1’deki “1-h comparator’ın gerisinde” ve “4-h comparator’ına yaklaşık denk” ifadeleri doğrulama değerleriyle uyumlu. Testte TRG-Net’in her iki karşılaştırmada da daha yüksek hata verdiği de tablolarla tutarlı.
- Parmak izi düzeltmesi, aynı pencere nesnesinin indeks birimini ns/us olarak değiştirerek iki parmak izini hesaplıyor. İlk çalıştırma doğrulamada durmuş ve test tahminlerini okumamış; bu nedenle düzeltme testin bir kez açılması kuralını çiğnemiyor. Keşifsel analiz, planlı test puanlandıktan sonra ayrı olarak yürütülmüş.

## Eksikler

- T1, T4, F1 ve F3’ün tamamının görsel içeriğini bağımsız olarak yeniden incelemedim; ancak dosya kayıtları bunların 28 Kasım’da sonuç dosyalarından yeniden üretildiğini gösteriyor. Tablolardaki değerler T2/T5 ile tutarlı.
- Metin ve README’de, tablo tahminleri için eski tohum-ortalamalı tanımın kaldığı bir ifade bulmadım. Tohum ortalaması ifadesi doğrulama seçimi ve istatistiksel protokol bağlamlarında geçiyor; tablo tanımıyla karışmıyor.

## Somut öneriler

- Gönderim öncesi son paket arşivinde T1, T4, F1 ve F3’ün bu incelemede görülen sürümlerinin yer aldığını koruyun. `pilot_timing.csv` için bilinen `--strict` FAIL’i bu paketle ilgili bulgulara dahil edilmedi; sonuç tablolarına girmediği belirtilmiş.

ONAY: evet