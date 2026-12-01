## 1. Kritik hatalar

**Bu turda kritik hata bulmadım.** İnceleme 36’nın K1, E1, E2 ve E3 maddeleri karar ekinde ve kodda karşılık bulmuş:

- Tam eğitim ayarları puanlamada beklenen yapılandırmayla karşılaştırılıyor; farklı dönem veya sabır ayarı eğitim başlatıcısında reddediliyor.
- İnce ayar kaydı hem transfer koşusunu hem başlangıç ağırlıklarını listeliyor; puanlama ağırlık SHA-256’sını transfer özetindekiyle eşleştiriyor.
- `last_days()` son 28 takvim gününün her birinde eğitim satırı arıyor ve eksik gün varsa hata veriyor.
- Smart persistence birincil karşılaştırma olarak tanımlanmış; diğer karşılaştırmalar ikincil kalmış.

## 2. Yanlış veya doğrulanamayan iddialar

Bu turda yeni literatür iddiası veya kaynak bulunmadı; DOI ve dergi doğrulaması gerekmiyor.

## 3. Eksikler

**E1 — Yeniden yapılacak koşuların kapsamı daha açık tanımlanmalı.** Ek, bu tur eğitimleri etkileyen hata bulursa “etkilenen eğitimlerin” yeniden yapılacağını söylüyor; hangi değişikliğin hangi koşuları etkilediğini belirtmiyor. Bu önemli, çünkü yalnızca başlangıç ağırlığına bağlı bir hata ile ortak eğitim kodundaki hata aynı kapsamı gerektirmez. Makalede ve koşu kayıtlarında yeniden yapılan koşuların adları ve gerekçeleri belirtilmeli. Kod veya ayar hatası ortaksa, etkilenmiş bütün koşular yeniden çalıştırılmalı.

**E2 — “Önceden görülenler” açıklaması dürüst, fakat karar zaman çizgisini biraz daha belirginleştirebilir.** Metin, ek yazılmadan önce doğrulama skorlarının gösterildiğini ve ince ayarın bu bilgiyle başlatıldığını açıkça söylüyor; bu nedenle kuralların önceden belirlenmiş olduğu izlenimini vermiyor. Ancak ekin birincil karşılaştırmayı da belirlediği anlaşılıyor. “Bu ekin karşılaştırma kuralı, eğitimler başlamadan önce sabitlendi” ifadesi eklenirse zamanlama daha net olur. Bilginin sonradan gösterilmesi tek başına, açıkça bildirilen kuralların sonradan seçildiğini kanıtlamıyor.

**E3 — Eğitimler aynı anda başlarken geçersizleşme takibi çalışma planında görünmüyor.** Karar eki yeniden eğitim şartını koyuyor; fakat yeni bir hata bulunması halinde hangi mevcut koşuların durdurulacağı veya geçersiz sayılacağı açıklanmamış. Bu bir protokol ihlali değil, uygulama ve raporlama belirsizliği.

## 4. Somut öneriler

**Ö1.** Ek’e şu uygulama kuralını ekleyin: “Eğitimi, ağırlık yüklemesini veya pencere/etiket üretimini değiştiren bir hata bulunursa, değişiklikten etkilenen tüm koşular yeniden çalıştırılır; etkilenen koşular karar ve koşu kayıtlarında adlarıyla listelenir.”

**Ö2.** “Önceden görülenler” maddesinin sonuna, karşılaştırma kuralının eğitimler başlamadan önce belirlendiğini ve doğrulama sonuçlarının bu karar öncesinde görülmüş olduğunu ayrı cümlelerle yazın.

**Ö3.** 28 günlük ince ayar ile aynı 28 günle sıfırdan eğitim karşılaştırmaları kodda mevcut. Bütün eğitim bölümüyle sıfırdan eğitimler yalnızca skor tablosunda yer alıyor ve karşılaştırma döngüsüne alınmıyor; bu, karar metnindeki “yalnızca skor olarak” kapsamıyla tutarlı.

ONAY: evet