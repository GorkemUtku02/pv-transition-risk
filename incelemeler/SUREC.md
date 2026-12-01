# GPT kontrol süreci

Claude'un yaptığı her iş paketi, makaleye girmeden önce GPT'ye (Codex) kontrol ettirilir.

## Akış

1. Claude işi bitirir, incelenecek dosyaları repoya koyar (dokümanlar `docs/` altına dışa aktarılır) ve `incelemeler/istek-N.md` dosyasını yazar: ne yapıldı, hangi dosyalar, neye bakılsın.
2. Görkem `_calistir/INCELE.bat` dosyasına çift tıklar. Betik Codex'i salt-okunur ve canlı web aramasıyla çalıştırır, `incelemeler/KURALLAR.md` ile isteği birleştirip gönderir, cevabı `incelemeler/inceleme-N.md` dosyasına yazar. Git işlemi yapmaz.
3. Claude incelemeyi okur, her maddeye `incelemeler/yanit-N.md` içinde "kabul / ret + gerekçe" yazar, kabul edilenleri düzeltir. GPT'nin her dediği doğru sayılmaz; ret edilen maddelerin gerekçesi yazılır.
4. Gerekirse aynı paket için bir kez daha kontrol (en fazla 2 tur). Sonra `_calistir/CALISTIR.bat` ile commit ve GitHub'a gönderim.

## Ne kontrol edilir

İş paketi sonunda bir kez: dokümanlar (öneri, model seçimi), her kod turu, her karar noktası (KARAR 2), sonuç tabloları ve grafikler, makalenin her bölümü. Sohbetteki kısa cevaplar ve ara adımlar kontrol edilmez; Codex limiti buna yetmez.

## Kayıt

| No | Paket | Durum |
| --- | --- | --- |
| 1–3 | Aşama 1 kodu (veri hazırlama, rejimler, baseline'lar) | Tamam, ONAY: evet |
| 4 | Model seçimi dokümanı | ONAY: hayır → 13 maddeden 12'si kabul, 1'i kısmen ret (`yanit-4.md`) |
| 5 | Model seçimi dokümanı, ikinci kontrol | ONAY: hayır → K2, E1, Y1 kabul; K1 ret (State Grid'de kilitli ayarlarla eğitim, Görkem'in onayına sunuldu); K3 kodlama hatası. Paket iki turla kapatıldı (`yanit-5.md`) |
| 6 | Yeni metrikler (kod, testler, yeniden üretilen sonuçlar) | ONAY: hayır → MCC hatası (K1) ve 5 eksik düzeltildi; State Grid eşikleri (K2) kısmen ret, DKASC'de kilitli ek protokol eklendi (`yanit-6.md`) |
| 7 | Yeni metrikler, ikinci kontrol | ONAY: hayır → K1 ret (hata yok, testle gösterildi); K2 Görkem'in kararıyla çözüldü: ana protokol DKASC'de kilitli eşikler. Paket iki turla kapatıldı (`yanit-7.md`) |
| 8 | Birincil ölçüt kararı (`docs/kararlar.md`) | ONAY: hayır → 10 maddenin hepsi kabul, karar netleştirildi (`yanit-8.md`) |
| 9 | Birincil ölçüt kararı, ikinci kontrol | ONAY: hayır → kalan 6 madde kabul ve işlendi; paket iki turla kapatıldı (`yanit-9.md`) |
| 10 | Güncellenmiş araştırma önerisi (`docs/teklif.md`) | ONAY: hayır → bütün maddeler kabul (serbest kapı yeniden tanımlandı, TRG-Net ayrıntıları sabitlendi, kaynak kuralı karar 3) (`yanit-10.md`) |
| 11 | Araştırma önerisi, ikinci kontrol | ONAY: hayır → K1 (no-BCE control, gradyan tanımı) ve Y1/Y4 (Iqbal ve ADrift tam metinden doğrulandı, Ding yalnızca özet) kabul; C-ramp eklendi. Paket iki turla kapatıldı (`yanit-11.md`) |
| 12 | Kanıt düzeni, 2. aşama model kodu (xLSTM, Mamba, TimeXer), GPU hız testi | ONAY: hayır → 13 maddeden 12'si kabul, K2 ret (karar 3). Düzeltmelerin kontrolü 13. pakete eklendi (`yanit-12.md`) |
| 13 | Karşılaştırma modelleri (PatchTST, iTransformer, DLinear, CNN-BiLSTM-Attention, TCN-BiLSTM), tam eğitim betiği, Kaggle paketi; 12'nin ikinci turu | ONAY: hayır → 12'nin düzeltmeleri kapalı bulundu (paket 12 kapandı). K1–K3, Y1–Y4, E1, E3, E5 kabul: paket commit'ten kuruluyor ve Kaggle'da denetleniyor, test tahminleri etiketsiz ve kapılı, koşular doğrulanmadan bitmiş sayılmıyor, TCN-BiLSTM kaynağa göre düzeltildi, kaynak denetimi başladı. Kontrol 14. istekte (13'ün ikinci ve son turu) (`yanit-13.md`) |
| 14 | 13. paketin ikinci turu: inceleme 13 düzeltmelerinin kontrolü | ONAY: hayır → K2, K3, Y1, Y2, E3, E5 kabul; K1 kısmen (notebook mantığı pakete taşındı, başlatıcı hücre commit'le karşılaştırılıyor; imzalama yok, dayanak proje bilgisayarındaki katı kontrol); Y3 ret (Şekil 3 tam metinden karşılaştırıldı); Y4 açık iş. Paket 13 iki turla kapandı; eğitim kodu donuyor (`yanit-14.md`) |
| 15 | Kaggle eğitimleri, içe alma, 13. paketten sonraki düzeltmeler (.gz, zamanlayıcı, test raporu kuralı), doğrulama puanlaması | ONAY: hayır → K1 (tam hassasiyetli skorlar), Y2, Y3, E1 (sonuçlar commit'ten yeniden üretilecek), E2, E3 (±sonsuz) kabul. Kontrol 16. istekte (`yanit-15.md`) |
| 16 | TRG-Net kodu (karar 5), karar 4, inceleme 15'in ikinci turu | ONAY: hayır (gerekçe K1; eğitim hazırlığı onaylanabilir) → K1, Y2–Y4, E2, E3, Ö1–Ö4 kabul; Y1 kısmen ret (bulut raporu `linux-cpu.xml`, 425bbf2). Paket 15 kapandı. İki dallı sürüm proje sahibinin isteğiyle eklendi. Kontrol 17. istekte (`yanit-16.md`) |
| 17 | Danışma: TRG-Net'in sürüm seçimi (karar 6 taslağı) | ONAY: hayır (karar metninde belirsizlikler; yaklaşım savunulabilir) → K1, K2, Y1, Y2, E1–E4, Ö1–Ö5 kabul; Ö6 kısmen ret (yeni eğitim 18, 24 değil). Karar 6 düzeltildi (`yanit-17.md`) |
| 18 | Donmuş uzmanlarla birleştirmeler (karar 7), sürüm ve rakip seçim betikleri, 3. oturum | ONAY: hayır (K1: C ve C-ramp'in sınıflandırıcıları doğrulama etiketleriyle erken duruyordu) → K1, Y1, Y2, Y4, E1–E3 kabul; K2 bilgi. Kod 759c55f'te (mesajı yanlış). Kontrol bir sonraki istekte (`yanit-18.md`) |
| 19 | 17. paketin ikinci turu: K1 düzeltmesi, Chronos-2 (karar 8), test istatistiği (karar 9), sürüm seçimi | ONAY: hayır (K1: Holm'a verilen p kalibre değildi) → K1, Y2, Y3, E1, E2 kabul. İnceleme 18 kapandı. Paket 17 kapandı; kontrol test puanlama paketinin isteğinde (`yanit-19.md`) |
| 20 | Test puanlama betiği, transfer kodu (karar 10), 5. oturum ve rakip seçimi | ONAY: hayır → `yanit-20.md` |
| 21 | 18. paketin ikinci (son) turu: inceleme 20'nin düzeltmeleri | ONAY: hayır → `yanit-21.md`; paket iki turla kapatıldı |
| 22 | 19. paket, birinci tur: transfer puanlama betiği | ONAY: hayır → `yanit-22.md` |
| 23 | 19. paketin ikinci (son) turu | ONAY: hayır → `yanit-23.md`; paket iki turla kapatıldı |
| 24 | 20. paket, birinci tur: keşifsel karşılaştırmalar, tablolar ve şekiller (karar 11) | ONAY: hayır → `yanit-24.md` (p formülü itirazı simülasyonla savunuldu) |
| 25 | 20. paketin ikinci (son) turu | ONAY: hayır → `yanit-25.md`; p formülü kabul edildi; paket iki turla kapatıldı |
| 26 | 21. paket, birinci tur: makalenin ilk taslağı (LaTeX) ve ikili hibrit analizi (karar 11 eki) | ONAY: hayır → `yanit-26.md` |
| 27 | 21. paketin ikinci (son) turu | ONAY: hayır → `yanit-27.md`; KURALLAR madde 2 ile karar 3 arasındaki çelişki proje sahibine bırakıldı; paket iki turla kapatıldı |
| 28 | 22. paket, birinci tur: λ ızgarasının keşifsel genişletilmesi (karar 12) | ONAY: hayır → `yanit-28.md` (K1: test öncesi run_status, Y1: donanım ifadesi) |
| 29 | 22. paketin ikinci (son) turu: λ sonucu, tablolarda tek tanım (karar 13), metin ve README | **ONAY: evet** |
| 30 | 23. paket, birinci tur: tüm modellerin karşılaştırması ve model güven kümesi (karar 14) | ONAY: hayır → `yanit-30.md` |
| 31 | 23. paketin ikinci (son) turu: model güven kümesinin sonucu, makale ve README'nin yeni çerçevesi | ONAY: hayır (yalnızca K1, kaynak denetimi) → `yanit-31.md`; paket iki turla kapatıldı, kaynak denetimi 24. pakete taşındı |
| 32 | 24. paket, birinci tur: kaynak denetimi | ONAY: hayır → `yanit-32.md`; karar 15 (model ve istatistik yöntemi kaynakları istisna); üç derginin çeyreği proje sahibine bırakıldı |
| 33 | 24. paketin ikinci (son) turu: kaynak denetiminin düzeltmeleri | **ONAY: evet** → `yanit-33.md`; üç dergi 2025'te Q1 (canlı arama); paket kapandı |
| 34 | 25. paket, birinci tur: Solar Energy'ye gönderim hazırlığı (metin, karar 16, şekiller, yeni kaynaklar) | ONAY: hayır → `yanit-34.md`; karar 17 (TRG-Net karşılaştırılan modellerden biri) ve karar 18 (veri kaynakları) |
| 35 | 25. paketin ikinci (son) turu: TRG-Net'in sunuşu (karar 17), veri kaynakları (karar 18), inceleme 34'ün düzeltmeleri | ONAY: hayır (Şekil 1 açıklaması ve ön yazıdaki öneri) → `yanit-35.md`; ikisi düzeltildi, paket iki turla kapatıldı |
| 36 | 26. paket, birinci tur: yeni tesiste ince ayarın tasarımı (karar 19), eğitimden önce | ONAY: hayır → `yanit-36.md`; karar 19'a ek |
| 37 | 26. paketin ikinci (son) turu: inceleme 36'nın düzeltmeleri, karar 19'un eki; eğitimler bu turla aynı anda | **ONAY: evet** → `yanit-37.md`; hiçbir eğitim yeniden yapılmadı; paket kapandı |
| 38 | 27. paket, birinci tur: öğrenme hızı duyarlılığı (karar 20), eğitimden önce | ONAY: hayır → `yanit-38.md` (K1 zaman çizelgesi, E1 donanım, E2 test tahminleri, E3 kapsam) |
