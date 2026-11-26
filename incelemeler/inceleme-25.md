## 1. Kritik hatalar

**K1 — Oracle için “üst sınır” ifadesi matematiksel olarak desteklenmiyor.** Karar 11’deki not Oracle’ın gerçek geçiş etiketlerini gördüğünü ve tahmin anında kullanılamayacağını doğru açıklıyor. Ancak “etiketlere göre yönlendirmenin en çok ne kazandırabileceğini gösterir” ifadesi, ölçülen Oracle sonucunun mümkün olan en iyi yönlendirmenin üst sınırı olduğunu iddia ediyor. Oracle, etiketleri kullanan belirli bir kapı düzenidir; bunun tüm olası yönlendirmeler arasında en iyi sonucu verdiği gösterilmemiş. **Düzeltme:** “etiket bilgisinden yararlanan tanısal, geriye dönük bir karşılaştırma” deyin; “üst sınır” ve “en çok” ifadelerini ancak optimallik kanıtlanırsa kullanın.

## 2. Yanlış veya doğrulanamayan iddialar

**Y1 — İnceleme 24’teki p-formülü itirazı yerinde değil; formül, belirtilen tek yönlü basic bootstrap testi için tutarlı.** İstatistik \(d=A-B\) ve küçük değerler A lehine olsun. Bootstrap tekrarları \(d^*\), gözlenen \(\hat d\) etrafındadır. Sıfır hipotezi sınırına kaydırılan tekrarlar \(d^*-\hat d\); gözlenen istatistikle karşılaştırınca kuyruk olayı

\[
d^*-\hat d\le \hat d
\quad\Longleftrightarrow\quad
d^*\le 2\hat d
\]

olur. Dolayısıyla kullanılan \(p=(1+\#\{d^*-\hat d\le\hat d\})/(B+1)\), bu tanımla uygundur. \(d^*-\hat d\le0\) koşulu ise merkezlenmiş bootstrap hatasının sıfırın solunda kalma oranını verir; tek başına gözlenen \(\hat d\)’nin ne kadar uç olduğunu ölçmez ve yaklaşık 0,5 çıkabilir. Bu gerekçeyle önceki formül değişikliği önerilmemeli. Fakat “basic bootstrap p-değeri” diye adlandırılması ve tanımın açıkça verilmesi gerekir; farklı bootstrap p-değeri tanımlarıyla karıştırılmamalıdır.

**Y2 — “Yüzdelik üst sınır ile sıfırın üzerindeki tekrar payı aynı karardır” genellemesi yalnızca aynı bootstrap örneklemi ve aynı kuyruk düzeyi altında yaklaşık/uygun kuantil tanımı için geçerlidir.** Eşitlikte ve sonlu tekrar sayısında kuantil interpolasyonu nedeniyle sınırda farklılaşabilir. Metin bunu kesin eşitlik gibi kurmamalı. Üstelik karar 11’de ikisi de birlikte isteniyor; dolayısıyla bu eşdeğerlik iddiasına gerek yok. **Düzeltme:** Bu cümleyi kaldırın veya “yaklaşık aynı yönde kanıt verir; sonlu örneklemde birebir aynı değildir” diye daraltın.

## 3. Eksikler

**E1 — Keşifsel anlamlılık kuralı kabul edilebilir, ancak sunumda iki ölçütün rolü açık olmalı.** Yüzdelik üst sınırın sıfırın altında olması ve Holm düzeltilmiş p’nin 0,05’in altında olması, keşifsel sonuçlarda “anlamlı” demek için makul ve ihtiyatlı bir raporlama kuralıdır. Holm p-değerleri ilgili sekiz karşılaştırma ailesinde çoklu test düzeltmesini sağlıyor; üst sınır koşulu ek bir filtre. Tabloda “superior (both)” denmesi bu nedenle uygun. Makalede bunun **sonuçlar görüldükten sonra belirlenen keşifsel raporlama kuralı** olduğu belirtilmeli; “önceden belirlenmiş doğrulayıcı test” gibi sunulmamalı.

**E2 — Oracle notu tanısal niteliği ve gelecek etiketi kullanımını yeterince açıklıyor; “üst sınır” iması ise notta da kaldırılmalı.** “Etiketlere göre yönlendirmenin üst sınırını gösterir” ifadesi, matematiksel bir üst sınır ispatlanmış izlenimi veriyor. Oracle’ı gerçek etiket kullanan, uygulanabilir olmayan tanısal karşılaştırma olarak tanımlamak yeterli.

## 4. Somut öneriler

**Ö1.** p-formülünü koruyun. Açıklamayı şu şekilde netleştirin: “\(d=A-B\) için \(d^*\) bootstrap tekrarlarıdır. Sıfır sınırına kaydırılan tekrarlar \(d^*-\hat d\) üzerinden tek yönlü p-değeri \(p=(1+\#\{d^*-\hat d\le\hat d\})/(B+1)\) olarak hesaplanır.” Kod ve karar kaydındaki tanım aynı kalmalı.

**Ö2.** “Yüzdelik üst sınır < 0 ile tekrar payı < 0,05 aynı karardır” cümlesini kaldırın ya da sonlu tekrar ve kuantil hesaplama ayrıntılarını dikkate alarak yumuşatın.

**Ö3.** T7’de ve karar 11’de Oracle notunu “gerçek geçiş etiketlerini kullanan, tahmin anında uygulanamaz tanısal karşılaştırma” olarak bırakın; “üst sınır” ve “en çok kazanç” ifadelerini çıkarın.

**Ö4.** Makale taslağına geçmeden önce bu metin düzeltmelerini yapın. Bu incelemede başka bir protokol sızıntısı ya da raporlama kuralı ihlali saptamadım. Dosya değişiklikleri ve testlerin bu temiz kopyada yeniden üretildiği ise incelenen materyalden doğrulanamıyor.

ONAY: hayır