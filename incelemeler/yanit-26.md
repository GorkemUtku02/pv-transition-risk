# Yanıt 26 — İnceleme 26'nın maddeleri (21. paketin birinci turu)

Tarih: 27 Kasım 2026

- **K1, E2 (ikili hibrit analizinin sonucu yoktu): durum değişti.** O sırada betik bilerek henüz çalıştırılmamıştı; inceleme Ö1'de betikte hata bulmadı.
  - Betik, 9af695d'nin temiz kopyasında test bölümünde bir kez çalıştırıldı.
  - Çıktılar ve kayıtları: `results/exploratory_pairwise.json` (worktree clean), T8 (`results/paper/tables/T8_pairwise_hybrids.csv`), `paper/generated/tab_pairwise.tex`.
  - T8'de ve LaTeX tablosunda 24 satır var. `check_provenance --strict` yeni dosyayı kabul ediyor.
  - Sonuç: 24'ten 1'i iki ölçütü sağladı (1 sa, Mamba+TimeXer ortalaması TimeXer'e karşı). Hiçbir hibrit iki bileşenini birden anlamlı biçimde geçmedi; iki dallı TRG-Net'lerin hiçbiri bileşenlerinden herhangi birini anlamlı biçimde geçmedi.
- **K2 ("test split opened once"): kabul.** Özet, giriş ve sonuçta "test puanları bir kez hesaplandı" yazıyor.
  - Girişe, ilk çalıştırmanın test tahminlerini yükleyip puan hesaplamadan durduğu da eklendi.
  - Protokol bölümü bunu zaten ayrıntılı anlatıyordu.
- **Y1 (zamanlama): kabul.** Önerilen ifade 6.4'e ve protokolün keşifsel analizler alt bölümüne eklendi: analiz testin puanlanmasından ve T1'in nokta değerleri görüldükten sonra tanımlandı; 24'lük aile hiçbiri hesaplanmadan sabitlendi; hepsi raporlanıyor.
  - Tablo notu "The family was fixed before any of these tests was run" diyor. Bu, önerilen ifadenin ikinci yarısı ve doğru.
  - Notun başında **Exploratory** yazıyor. Zamanlamanın tamamı metinde.
- **Y2 ("TRG-Net transferred better"): kabul.** Özette, 6.5'te ve tartışmada artık şöyle: iki santralde nokta hatası daha düşük, birinde daha yüksek; karşılaştırmalar betimsel, istatistiksel destek karışık.
- **Y3 (Mamba ve Chronos-2 arXiv): itiraz.** Karar 3'teki kural açıkça şöyle: kullanılan bir modelin orijinal makalesine, nerede yayımlandıysa ona atıf yapılır. Karar 3 Mamba'yı adıyla sayıyor; kural "ileride kullanılan başka bir mimari" için de geçerli, Chronos-2 de buna giriyor.
  - İlgili çalışmalardaki iki atıf, yalnızca bu çalışmada kullanılan modelleri tanıtan paragrafta.
  - Literatüre dayanan bir iddia için arXiv kullanılmıyor. Değişiklik yok.
- **E1: kabul.** Sonuçlara 6.4 "Two-model hybrids against their components" eklendi (`\input{generated/tab_pairwise}`). Özet, tartışma (7.2) ve sonuç birer cümleyle güncellendi.
- **Ö3: yapıldı.** T4'ten hücre hücre yeniden hesaplandı:
  - 1 sa'de hiçbir DKASC modeli smart persistence'ı geçmiyor (3 istasyonda).
  - Chronos-2 en düşük: sg1 1 sa, sg2 1 sa, sg2 4 sa, sg6 4 sa (dört/altı).
  - DKASC modelleri arasında en kötü xLSTM: sg1 1/4 sa, sg2 1/4 sa, sg6 1 sa (beş/altı; sg6 4 sa'de Mamba).
- **Ö1, Ö4, Ö5:** not edildi.
- **Ek:** yerel derleme (`local_check.tex`) hatasız; tanımsız referans yok.
