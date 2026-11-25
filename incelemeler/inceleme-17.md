## Kritik hatalar

**K1.** Karar 6, “λ’nın kuralıyla aynı” diyor; ancak sürüm seçiminin eşitlik kuralı farklı: λ’da küçük λ, sürümde üç dallı model seçiliyor. Ölçüt aynı, bağlayıcı kural değil. Bu belirsizlik seçimden önce giderilmeli ve seçim kaydına aynen yazılmalı.

**K2.** Ana iddianın hangi eğitim sürümüyle sınanacağı açık; fakat dört adayın da testte raporlanması, bunlar arasında sonradan “kazanan” ilan etmeyi mümkün kılıyor. Ana test yalnızca önceden seçilmiş sürüm için yapılmalı. Testteki sürümler arası karşılaştırmalar keşifsel olmalı; her sürüm için ayrı üstünlük iddiası kurulursa çoklu karşılaştırma düzeltmesi gerekir.

## Yanlış veya doğrulanamayan iddialar

**Y1.** λ seçimi, doğrulamada 0,1’i üç aday arasından seçmiş ve değer aralığın üst ucunda kalmış. Bu, 0,1’in genel ya da en iyi λ olduğunu göstermiyor; yalnızca belirtilen adaylar ve ölçüt için en iyi olduğunu gösteriyor. Metinde seçim bu kapsamla ifade edilmeli.

**Y2.** “Aynı kapasitedeki no-BCE kontrolü” adil bir etik gözetimi karşılaştırmasıdır; fakat no-BCE skorunun daha kötü olması tek başına ana modelin bileşen havuzundan üstün olduğunu göstermez. Verilen doğrulama sonuçlarında TRG-Net, 1 saat geçişte en iyi bileşenin gerisinde; 4 saatte yaklaşık eşit. Ana iddia, testte belirlenen karşılaştırmaya göre desteklenmezse desteklenmediği açıkça yazılmalı.

## Eksikler

**E1.** Sürüm seçiminin yalnızca BCE’li sürümler arasında yapılacağı belirtilmeli. No-BCE kontrollerinin seçim havuzuna dahil olup olmadığı mevcut metinden kesin anlaşılmıyor.

**E2.** Dört sürümün tamamının testte raporlanması ile yalnızca seçilen sürüm için ana test yapılması ayrıştırılmalı. Seçilmemiş sürümler için test sonuçları betimsel/keşifsel olarak sunulmalı; bu sonuçlardan yeni “en iyi sürüm” iddiası çıkarılmamalı.

**E3.** Üç tohumun ortalama tahminiyle sürüm seçimi ve sonrasında tohum/test günü bootstrap’ı, belirsizliği yalnızca gözlenen üç tohum ve test günleri koşulunda verir. Üç tohumun model değişkenliğini güvenilir biçimde temsil etmediği sınırlılığı korunmalı.

**E4.** 0,3 ve 1 gibi daha yüksek λ adaylarının denenmesi karardan sonra gündeme gelirse, bu yeni doğrulama araması tarihli bir ek kararla kaydedilmeli. Adayları genişletip sonuçları gördükten sonra eski seçimi sessizce değiştirmek uygun olmaz.

## Somut öneriler

**Ö1.** Bu seçimi yapmak savunulabilir: doğrulama seçimi test açılmadan kilitleniyor. Üç dallı modeli sırf başlangıç sürümü olduğu için ana modelde tutmak, iki dallı seçenekleri keşifsel bırakmaktan daha güçlü değil; ancak seçimin sonuç görüldükten sonra eklendiği açıkça belirtilmeli.

**Ö2.** İki dallılarda λ’yı yeniden aramamak, ortak λ ile mimari sürümlerini karşılaştıran temiz ve sınırlı bir deneydir. Sonucu “her sürüm için en iyi ayar” olarak genellememek gerekir.

**Ö3.** Ana çerçeveyi “etiket gözetimli risk başlığının no-BCE’ye katkısı ve seçilmiş TRG-Net’in bileşen havuzuna karşı test performansı” olarak kurun. Bileşenleri geçme iddiasını sonuç ne olursa olsun raporlayın; doğrulama üstünlüğünü kanıt gibi sunmayın.

**Ö4.** λ ızgarasını test açılmadan genişletmek mümkün; ancak bunu yeni, tarihli bir seçim kararıyla yapıp aynı genişletilmiş ızgarayı dört sürüme de uygulamak daha tutarlı olur. Mevcut dar ızgarayla kalınırsa 0,1’in sınırda seçildiğini ve daha yüksek değerlerin denenmediğini sınırlılık olarak yazın.

**Ö5.** λ, sürüm ve karşılaştırılan model seçimlerinin tümünü doğrulama temelli, tarihli seçimler olarak raporlayın. Kilitlenmiş tek sürüm ve tek ana karşılaştırma için testte ayrıca sürüm sayısına göre düzeltme gerekmez; testte sürümler arasında ayrı üstünlük iddiaları yapılırsa düzeltme gerekir.

**Ö6.** Karar 6’yı, seçim havuzunu (yalnızca BCE’li sürümler), eşitlik kuralını, kilitlenecek seçim kaydını ve seçilmemiş sürümlerin testteki keşifsel statüsünü netleştirerek güncelleyin. Ayrıca 18 yeni eğitimin hesabını açık yazın: 4 sürüm × 2 BCE durumu × 3 tohum.

1. **Soru 1:** DKASC doğrulamasında seçin; test öncesi kilitleyin ve sonradan eklenen seçim olarak açıklayın.  
2. **Soru 2:** λ’yı yeniden aramayın; ortak 0,1 ayarının sınırını belirtin.  
3. **Soru 3:** Ana testi önceden seçilmiş sürümle yapın; sonucu ne çıkarsa raporlayın ve no-BCE karşılaştırmasını etiket gözetimi katkısı olarak yorumlayın.  
4. **Soru 4:** Genişletilecekse bunu yeni, tarihli ve test öncesi bir seçim kararıyla dört sürüme eşit uygulayın; aksi halde sınırda seçim sınırlılığını yazın.  
5. **Soru 5:** Seçimleri ve zamanlamalarını açıklayın; yalnızca kilitli ana test için sürüm sayısı düzeltmesi gerekmez.  
6. **Soru 6:** Karar 6’yı yukarıdaki kapsam ve raporlama ayrıntılarıyla düzeltin.

ONAY: hayır