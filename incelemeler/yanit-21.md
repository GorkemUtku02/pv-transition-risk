# Yanıt 21 — İnceleme 21'in maddeleri (18. paketin son turu)

Tarih: 26 Kasım 2026. Test bölümü hâlâ hiçbir model için açılmadı. İnceleme sınırı paket başına iki tur olduğu için bu yanıt yeni bir istekle gönderilmiyor. Kalan iki madde yalnızca belge ve yorum düzeltmesi; kodun davranışını ve hiçbir sayıyı değiştirmiyor.

- **K1, K2, E3, E4:** inceleme kapandıklarını yazdı. İnceleme ayrıca test puanlamasının seçim ve sızıntı denetimleri bakımından hazır olduğunu söyledi.
- **Y1 (GHI adlı sütunun "kendi tanımıyla bağdaşmadığı" iddiası): kabul.**
  - Karar 10'dan bu hüküm çıkarıldı.
  - Yeni ifade: sütunun tanımı doğrulanmamış, ölçüm kalitesi şüpheli, bu yüzden kullanılmıyor.
  - Sayılar betimsel olarak duruyor: en büyük değerler tanımlayıcının Tablo 5'inden, en yüksek ortalamalı saatteki ortalamalar veri kontrolünden.
  - Yanıt 20'deki aynı ifade bununla geçersiz.
- **Y2 ("sıralama mevsimi değil bulutu izler" ifadesi): kabul.**
  - Ölçü artık betiğin gerçekten hesapladığı şey olarak adlandırılıyor: günün gündüz TSI toplamının ±15 gün içindeki en yüksek gündüz TSI toplamına oranı.
  - Bunun bir bulutluluk ölçüsü olmadığı ve mevsim etkisini tam gidermediği yazıldı; oranlar yalnızca betimsel.
  - "İstasyon 1 ve 6'da yayınık bir bileşene benziyor" yorumu da karar 10'dan çıkarıldı, çünkü bu sıralamaya dayanıyordu.
  - Düzeltilen yerler: karar 10 ve `scripts/check_sg_irradiance.py`'nin açıklaması. Betiğin açıklaması değiştiği için kaydı temiz commit'te yeniden üretildi; sayılar aynı.
- **E1:** inceleme ortamı commit geçmişine erişemiyor. Proje bilgisayarındaki `--strict` kontrolü 3cda635'te inceleme 19'un düzeltmelerini içeren kayıtları kabul ediyor.
- **E2:** transfer puanlaması 6. Kaggle oturumundan sonra yazılacak. Transfer sonuçları ancak puanlama kodu, çıktıları ve kayıtları tamamlanınca makaleye girer.
