# Yanıt 34 — İnceleme 34'ün maddeleri (25. paketin birinci turu)

Tarih: 1 Aralık 2026

Bu turda ayrıca proje sahibinin kararıyla sunuş değişti (karar 17): TRG-Net makalede, README'de ve raporlarda ana odak değil, karşılaştırılan modellerden biri. Analizler ve sonuçlar değişmedi; planlı test (karar 9) eksiksiz raporlanıyor (ana metin Bölüm 4.2 ve 5.2; tablo ve şekil ek materyalde: Tablo S2, S3, Şekil S2).

- **K1 (xLSTM "altıda beş"): kabul edilmedi, ifade netleştirildi.** `results/paper/tables/T4_transfer_scores.csv`'de persistence dışarıda bırakılınca DKASC'de eğitilen modeller arasında en yüksek hata altı durumun beşinde xLSTM'de (SG1 1 sa 27,16; SG1 4 sa 26,88; SG2 1 sa 16,95; SG2 4 sa 25,96; SG6 1 sa 13,54); SG6 4 sa'te Mamba (20,87). SG2 1 sa'te TRG-Net 14,41, xLSTM'den düşük. İncelemedeki "dördü" persistence'ı da sayınca çıkıyor. Metin artık "DKASC-trained models" diyor; README Mamba istisnasını da yazıyor.
- **K2 (şekil yolları): düzeltildi.** `\graphicspath` artık `figures/`, `figures_src/` ve `../results/paper/figures/`; akış ve TRG-Net şemalarının derlenmiş PDF'leri `paper/figures_src/` altında. Repodan derleme şekilleri buluyor; gönderim listesi gerçek yolları yazıyor.
- **K3 (e-posta, ORCID, hakemler):** proje sahibinden gelecek; gönderimden önce doldurulacak.
- **Y1 (literatür genellemesi): düzeltildi.** Cümle artık yalnızca tam metnini okuduğumuz dört Solar Energy makalesi hakkında: üçü tek tesis ya da sitede, biri iki tesiste değerlendirilmiş; hiçbiri farkların test günlerinin seçiminden büyük olup olmadığını sınamıyor (proje PDF'leri; denetim tablosuna "no significance test" notu eklendi).
- **Y2 (DKASC veri sayfası): proje sahibi karar verdi (karar 18).** Kullanılan verilerin kaynakları verinin kaynağı olarak atıf alır; çeyreklik kuralı veri sayfasına uygulanmaz. KURALLAR madde 2'ye işlendi.
- **Y3:** doğrulama için teşekkürler; değişiklik yok.
- **Y4 (özet ve başlık düzeyindeki kaynaklar):** Dai 2025 için metin yalnızca başlığın söylediğini söylüyor; denetim notuna bu açıkça yazıldı. Ayrıca Computers makalesinin ilk yazarının soyadı MDPI sayfasından düzeltildi: Mauladdawilah, H. (önceden yanlışlıkla "Husein").
- **E1 (yapay zekâ beyanı):** başlık zaten Elsevier'in önerdiği ifade, kaynakçadan hemen önce. Araştırma sürecindeki kullanım artık yöntemde de yazıyor (Bölüm 4.1, son paragraf).
- **E2 (SCImago bağlantıları): düzeltildi.** Dört derginin satırları 2025 Q1 sonucunu doğrudan SCImago bağlantısıyla veriyor.
- **Ö5:** açıklamalar korunuyor; her biri bir kez ve nötr biçimde (Bölüm 4.1, Sınırlılıklar).
- **Ek:** özet 250 kelimenin altına indirildi; ön yazıdaki "bütün kurallar test açılmadan sabitlendi" anlamına gelen ifade düzeltildi (karşılaştırma keşifsel).
- **Kontrol:** 161 test geçti; makale ve ek materyal yerel olarak hatasız derleniyor.
