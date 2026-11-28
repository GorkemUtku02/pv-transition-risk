# İstek 30 — 23. paket, birinci tur: tüm modellerin karşılaştırması ve model güven kümesi (karar 14)

Tarih: 28 Kasım 2026

## Ne var

- **Karar 14** (`docs/kararlar.md`), güven kümesi hesaplanmadan yazıldı. İki parçası var:
  1. **Çerçeve:** proje sahibinin kararıyla makale ve README, TRG-Net yerine test edilen bütün modellerin karşılaştırmasıyla açılacak. Bu, 18 Kasım'daki araştırma boşluğunun ilk hâli. TRG-Net'in planlanan testi olduğu gibi raporlanacak. Metin değişikliği bu turda yok; güven kümesinin sonucundan sonra gelecek.
  2. **Model güven kümesi (MCS, Hansen–Lunde–Nason 2011), keşifsel:**
     - Modeller: T1'deki 29 tahmin edici (Oracle hariç). Satırlar: geçiş pencereleri, 1 sa ve 4 sa. Ölçüt: tohum başına nRMSE'lerin ortalaması.
     - Yöntem: T_max eleme, karar 9'un önyüklemesi (günler; duyarlılık için 3 günlük bloklar; her kopyada bütün modeller için aynı günler ve aynı tohum sırası). B = 10 000, α = 0,10.
- **Kod:**
  - `pvtr/mcs.py` (yeni). `pvtr/stats.py` değişmedi; eski kayıtlar onu içeriyor.
  - `scripts/model_confidence_set.py`: tahminleri `score_test_split.py` ile aynı yoldan kuruyor ve her modelin nokta değerini `results/test_scores.csv` ile karşılaştırıyor.
  - `tests/test_mcs.py`: 2 test (toplam 152).
- **Prova:** doğrulama bölümünde çalıştı (test yükleyicisi `val_predictions.npz`'ye, test satırları doğrulama satırlarına, LightGBM doğrulama tahminlerine yönlendirildi; tabloyla karşılaştırma provada atlandı). Test dosyası açılmadı.
- **Üreticiler:**
  - `make_paper_tables.py`: T10.
  - `make_latex.py`: `tab_dkasc_scores` artık her modelin türünü ve MCS p-değerini veriyor; kümeye girenler kalın. TRG-Net'in ayrıca kalın yazılması kaldırıldı. Yeni makrolar `Mcs*`.
  - `make_paper_figures.py`: F1, TRG-Net ve karşılaştırılan model yerine kümeye girenleri vurguluyor. F1'in başlığında kalmış "seed-mean forecast" ifadesi düzeltildi (karar 13'ten kalan bir hata). F3'te TRG-Net artık vurgulanmıyor; Chronos-2 ve smart persistence referans olarak işaretli.

## Kontrol etmeni istediklerim

1. **`pvtr/mcs.py` Hansen–Lunde–Nason'un T_max yöntemini doğru uyguluyor mu?** Özellikle:
   - kümenin ortalamasına göre farklar;
   - önyükleme varyansının merkezlenmesi;
   - eleme sırası;
   - MCS p-değerinin "o ana kadarki en büyük p" olarak tanımlanması.
2. **nRMSE tabanlı kayıp ve eşleştirilmiş tohum sırası** bu yönteme uygun mu, yoksa sorunlu bir varsayım var mı?
3. **`model_confidence_set.py`:** tahminler `score_test_split.py` ile aynı mı kuruluyor; model kümesi T1'in 29 tahmin edicisi mi? Test bölümünde bir kez çalıştırılmadan önce düzeltilmesi gereken bir hata var mı?
4. **Karar 14'ün çerçeve kısmı:** TRG-Net'in planlanan testini silmeden karşılaştırmayı öne almak, dürüst raporlama açısından kabul edilebilir mi? Metinde nelere dikkat edilmeli?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
