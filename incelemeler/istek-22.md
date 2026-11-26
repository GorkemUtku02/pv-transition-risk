# İstek 22 — 19. paket, birinci tur: transfer puanlama betiği

Tarih: 26 Kasım 2026

## Durum

- **DKASC testi:** test bölümü bir kez puanlandı (`scripts/score_test_split.py`, temiz commit 4c09de7; a935961'de commit'lendi). Ana iddia desteklenmedi: TRG-Net iki ufukta da karşılaştırılan modelden kötü (anlamlı değil), koruma şartı geçmedi. Seçimler değiştirilmedi.
- **Bir hata ve prova:** ilk resmi çalışma bir programlama hatasıyla durdu. Hata, test tahminleri okunduktan sonra ama hiçbir skor hesaplanmadan önce çıktı. Düzeltildi; betik doğrulama bölümünde prova edildi (`scripts/rehearse_score_test_split.py`). Ayrıntı karar 9'un uygulama notunda.
- **Belge hatası:** aynı notta, `score_test_split.py`'nin açıklamasındaki bir hata ve sonradan yapılan kontrol var. Açıklama `run_status`'u anıyor, ama kod onu çağırmıyor. Sonradan bakıldı: kullanılan 52 eğitimin hepsi `run_status`'tan geçiyor ve test dosyası özetleri tutuyor.
- **6. Kaggle oturumu (transfer):** 31e540a paketiyle çalıştı (1,40 saat, 63/63) ve içe alındı (0 red, `--strict` geçti; `kaggle/OTURUMLAR.md`, 6. satır). Transfer henüz puanlanmadı: önce bu inceleme, sonra doğrulama provası, sonra tek resmi çalışma. İçe alma kontrolü kod özetlerini karşılaştırdığı için o eğitimlerin kullandığı kod dosyaları içe almaya kadar değiştirilmeyecek: `pvtr/transfer.py`, `scripts/run_transfer.py`, `scripts/run_chronos.py` ve ortak eğitim kodu.

## Yeni: `scripts/score_transfer.py` (karar 10'un puanlaması)

- **Önce kontroller:** seçimler `score_test_split.recheck_choices` ile yeniden kontrol ediliyor. TRG-Net ve no-BCE kontrolü `pvtr.transfer.MODELS` içinde olmalı.
- **DKASC testi:**
  - Ana testin ortak satırları kullanılıyor (DHI'lı çerçeve). DHI'sız pencerelerin hedef, etiket ve bölümleri aynı olmalı.
  - DHI'sız TRG-Net, DHI'sız karşılaştırılan modelle (ikili ortalama ise DHI'sız üyelerinden) ve DHI'sız no-BCE kontrolüyle karşılaştırılıyor; karar 9'un istatistikleri: üstünlük, koruma, 3 günlük bloklar, DM.
  - DHI'nın katkısı: her model DHI'lı ve DHI'sız haliyle karşılaştırılıyor (betimsel).
- **State Grid 1, 2, 6 testi:**
  - Aynı iki karşılaştırma, istasyon başına, betimsel.
  - Aynı satırlarda Chronos-2, smart persistence ve persistence skorları.
  - Her uygulama kaynak eğitimini (`dkasc-nodhi/<model>/seed<n>`), kaynağın veri parmak izini ve "Total solar irradiance" sütununu adlandırmalı.
- **Her eğitim:** `run_status`'tan geçmeli ve burada yeniden kurulan pencerelerle yapılmış olmalı.
- **`--rehearse`:** aynı hesap doğrulama bölümlerinde; test dosyası açılmıyor, kayıt yazılmıyor, çıktılar geçici bir klasöre gidiyor. Resmi çalışmadan önce, 6. oturum içe alındıktan sonra çalıştırılacak.
- **Testler:** `tests/test_score_transfer.py`, 6 test (DHI'sız üyelerden kurulan karşılaştırılan model, birleştirmenin reddi, uygulama kontrolleri). Toplam 136.
- **Duman testi:** bulutta, gerçek verilerle, kısa eğitimle (1 tohum, 1 dönem; Chronos yerine xLSTM).
  - `run_transfer.py --smoke` 5 DHI'sız DKASC eğitimini yaptı ve sg1/sg2/sg6'ya uyguladı: 15/15. Işınım kontrolü üç istasyonda "Total solar irradiance"ı buldu.
  - Ardından `score_transfer.py --rehearse` sonuna kadar çalıştı (çıkış 0; sonuçta sonlu olmayan değer yok).
  - Not: buluttaki pandas mikrosaniyelik zaman indeksi veriyor, bu yüzden duman eğitimlerinin veri parmak izi Kaggle'dakinden farklı. Duman provası bu farkı kendi içinde düzeltti. Betik, ana eğitimlerdeki gibi nanosaniyelik indeksi kullanıyor.

## Kontrol etmeni istediklerim

1. Betik karar 10'u doğru uyguluyor mu?
   - DKASC'de ana testin ortak satırlarının kullanılması.
   - Karşılaştırılan modelin DHI'sız karşılığı.
   - DHI katkısının yönü (DHI'lı = A).
   - State Grid'de ortak satırlar ve smart persistence referansı.
2. Uygulama kontrolleri yeterli mi? Ağırlıklar depoda değil; bağ kaynak eğitimin adı ve veri parmak izi üzerinden kuruluyor.
3. Karar 9'un uygulama notu (hata, prova, `run_status` belge hatası ve sonradan yapılan kontrol) DKASC test sonucunun geçerliliği için yeterli ve dürüst mü?
4. Test açıldıktan sonra yazılan bu betikte, DKASC test sonucunu gördükten sonra yapılmış ve sonucu etkileyebilecek bir tasarım seçimi görüyor musun? Karar 10, 25 Kasım'da, test açılmadan yazıldı.

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
