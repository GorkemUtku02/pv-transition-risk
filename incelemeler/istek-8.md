# İstek 8 — Birincil ölçüt kararı

Tarih: 21 Kasım 2026
İncelenecek dosya: `docs/kararlar.md`, özellikle "2. Birincil ölçüt". Bağlam için `README.md` (sonuçlar bölümü) ve `docs/model-secimi.md` ("Experiment protocol").

## Ne yapıldı

Makalenin ana iddiasını sınayacak birincil ölçüt ve başarı şartı, derin modellerin, TRG-Net'in ve rakip birleştirme yöntemlerinin sonuçları görülmeden önce yazıya geçirildi. O ana kadar yalnızca persistence, smart persistence ve LightGBM sonuçları var. Bu baseline'lara göre geçiş pencereleri DKASC'de yaklaşık %22 daha zor; State Grid'de fark %7 kolay ile %14 zor arasında.

"1. State Grid'in kullanımı" proje sahibinin kararıdır; yeniden tartışma, yalnızca açık ve tutarlı yazılıp yazılmadığına bak.

## Kontrol etmeni istediklerim

1. Birincil ölçüt ve ana iddia şartı, sonuç görüldükten sonra yorumlanacak boşluk bırakmayacak kadar net mi? Örneğin "en güçlü rakip" seçimi, hangi ufuk, hangi veri, hangi bölüm.
2. Koruma şartı (tüm gündüz nRMSE'si anlamlı olarak kötü olmamalı) mantıklı ve yeterli mi?
3. İstatistik planı doğru mu? Üç tohumun ortalaması, Diebold–Mariano + HLN düzeltmesi + h − 1 gecikmeli HAC, ardışık olmayan geçiş pencereleri için gün bloklu bootstrap, iki ufkun birlikte sağlanması nedeniyle çoklu karşılaştırma düzeltmesinin gerekmemesi.
4. Hakemin "ölçütü sonuçlara göre seçtiniz" itirazına karşı bu kayıt yeterli mi? Eksik bir unsur var mı?
5. Baseline sonuçlarına göre geçiş pencerelerinin State Grid'de zor olmaması, bu birincil ölçütü makale için zayıflatıyor mu? Daha uygun ve önceden kaydedilebilir bir alternatif öner (varsa).

Kapsam dışı: `_calistir/`, kod.
