# Yanıt 24 — İnceleme 24'ün maddeleri

Tarih: 26 Kasım 2026

## K1 — "p formülü yanlış": kabul etmiyorum; gerekçe aşağıda. Raporlama kuralı yine de sıkılaştırıldı.

**Formül neden doğru:**
- `stats.superiority`'deki p, sıfıra kaydırılmış (basic/shift) bootstrap p'si: p = (1 + #{d* − d̂ ≤ d̂}) / (B + 1).
- H0 sınırında (fark 0) tahmin edicinin dağılımı, d* − d̂ ile yaklaşık olarak kuruluyor. p, bu dağılımda gözlenen d̂ kadar ya da daha uç bir değer görme olasılığı.
- İnceleme 19'un K1'i bu p'yi istemişti; formül o turda eklendi ve karar 9'a yazıldı.

**Önerilen düzeltme neden işe yaramaz:** "d* − d̂ ≤ 0" koşulu d* ≤ d̂ demek. Bootstrap dağılımı d̂ çevresinde olduğu için bu pay veriden bağımsız olarak yaklaşık 0,5 çıkar; p-değeri olarak işlevi yok.

**İncelemedeki %2,59:** bu, yüzdelik yöntemin p karşılığı (#{d* ≥ 0}/B). Çıktılarda zaten "share of replicates with difference >= 0" olarak duruyor. Yüzdelik üst sınır < 0 ile bu pay < 0,05 aynı karardır.

**İki yöntem neden ayrışıyor:** bootstrap dağılımı çarpık olduğunda ayrışırlar. Örnek: 1 sa en iyi hibrit – en iyi tek model.
- d̂ = −0,282; %95 aralık [−0,701; 0,001].
- Alt kuyruk d̂'den 0,42 uzakta, üst kuyruk 0,28. Sol kuyruk uzun olduğu için yansıtan (basic) yöntem daha temkinli: p = 0,08. Yüzdelik yöntemde pay = 0,026.

**Kalibrasyon denetimi:** H0 sınırında (iki model aynı dağılımdan) sentetik bir deneme yapıldı (`pvtr.stats.superiority` ile):
- 135 gün, 3 tohum, ağır kuyruklu gün zorluğu; 400 tekrar, B = 2000.
- Hem kaydırılmış p < 0,05 hem yüzdelik üst sınır < 0 kuralı %0,5 oranında reddetti, yani ikisi de %5'in altında.
- Kaydırılmış p şişirilmiş değil.

**Ne değişti:**
- Planlanan kararlar karar 9'daki gibi kalıyor: ana karar üst sınırla, Holm kaydırılmış p ile. Test yeniden puanlanmıyor.
- Keşifsel sonuçlar için karar 11'e daha temkinli bir raporlama kuralı yazıldı: "anlamlı" demek için yüzdelik üst sınır < 0 **ve** Holm p < 0,05 birlikte gerekli. T7'de "superior (both)" sütunu bunu gösteriyor.
- Makalede ikisi de verilecek: üst sınır, kaydırılmış p ve Holm p.

## Y1

Kabul. Üst sınır ve p ayrı ayrı raporlanacak; p, üst sınırın yerine geçen bir karar gibi sunulmayacak (karar 11).

## E1 — Oracle: kabul, düzeltildi

T7'de Oracle satırına not eklendi: "yalnızca tanısal; kapı gerçek geçiş etiketlerini görür, tahmin anında kullanılabilir bir model değildir; etiketlere göre yönlendirmenin üst sınırını gösterir". Aynı açıklama karar 11'de de var. F2'de Oracle gösterilmiyor.

## E2

Testler proje bilgisayarında ve bulutta geçiyor; yeni bir test eklendi (T7'nin iki ölçütü ve Oracle notu). Toplam 143.

## Ö1–Ö5

- Ö1, Ö2: K1'e göre değişiklik yok. Gerekçe yukarıda.
- Ö3–Ö5: teşekkürler.
