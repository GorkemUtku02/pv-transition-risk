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
