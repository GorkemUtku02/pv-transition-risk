# İstek 15 — Kaggle eğitimleri, sonuçların içe alınması ve doğrulama puanlaması

Tarih: 24 Kasım 2026
Bu, 15 numaralı paketin birinci turu. Kod ve sonuç paketidir. İki bölümü var: 13. paket kapandıktan sonra incelemesiz yapılan düzeltmeler ve yeni puanlama kodu. Test bölümü hiçbir model için puanlanmadı. En güçlü rakip henüz seçilmedi; seçim, rakip havuzunun tamamı puanlanınca yapılacak.

## A. 13. paketten sonra incelemesiz yapılan düzeltmeler (yanit-14'teki ek ve kaggle/OTURUMLAR.md)

1. **Veri dosyaları (ed6652f).** Kaggle yüklenen `.gz` dosyalarını açtığı için ilk oturum veriyi bulamadı. Veri zip'indeki dosyalar artık `.pvtr` ekiyle yükleniyor, oturum kopyalarken eki kaldırıyor (`scripts/kaggle_session.py: copy_data`). Eğitime başlamadan duran oturum Kaggle'da hata olarak görünüyor (`kaggle/launch.py`).
2. **Eğitim zamanlayıcısı (79139fb).** 1. oturumda 96 eğitimden 11'i başlar başlamaz durdu. GPU'lar kuyruk sırasına göre dağıtılıyordu ve işçi süreçler biten eğitimlerin GPU belleğini tutuyordu; büyük olasılıkla bellek yetmedi, hata metni yalnızca Kaggle logunda kaldı. Düzeltme `scripts/train_models.py`'de:
   - `pick_device`: en az dolu ve yeri olan GPU seçiliyor;
   - GPU başına ayrı süreç havuzu ve `max_tasks_per_child=1`: her eğitim yeni süreçte çalışıyor;
   - hata metni `runs/failed/` altına yazılıyor (`record_failure`).
   `train_models.py` her eğitimin kaydında olduğu için 96 eğitimin hepsi yeniden yapıldı. 1. oturumun çıktısı kullanılmadı.
3. **2. oturum (79139fb).** 96/96 eğitim bitti ve doğrulandı; bütün adımlar geçti.
4. **İçe alma (a05ef3e).** `scripts/import_kaggle_results.py` her eğitimi depodaki yerine kopyalıyor ve proje bilgisayarında `run_status` ile doğruluyor. Geçmeyen `runs/rejected/` altına alınıyor; betik hiçbir şey silmiyor. 96 eğitim ve iki kayıt proje bilgisayarında `--strict` kontrolünden geçti.
5. **Test raporu kuralı (a05ef3e).** Test raporları makaleye sayı vermiyor. Kod sonradan değişince `check_provenance.py` eski raporu "testleri yeniden kaydet" notu olarak gösteriyor, `--strict`'te de hata saymıyor; rapor dosyası değişirse yine hata (`docs/paper-trace.md`, kural 5). Gerekçe: Kaggle'ın GPU test raporu ancak bir sonraki oturumda yeniden kaydedilebiliyor.

## B. Doğrulama puanlaması (bu paket)

- `pvtr/scoring.py`:
  - ortak satırlar (karar 2.1): kaynak ve hedef gündüz ve aynı bölümde, hedef güç biliniyor, 24 saatlik girdi penceresinde ölçülen seriler (güç, GHI, DHI, sıcaklık, nem) boşluksuz; geçiş alt kümesi için rejim iki uçta tanımlı ve farklı;
  - modelin bir ortak satırda tahmini yoksa hata, satır atılmıyor;
  - tohum ortalaması, karar 2.2'deki rakip seçimi (`select_rival`) ve rakip havuzunun sırası.
- `docs/kararlar.md` 2.1'e açıklama: k açık gök indeksi listede yok, çünkü gece tanımsız. Bu açıklama, eğitim özetlerindeki doğrulama skorları görüldükten sonra ama ortak satırlarda puanlamadan önce yazıldı. Etkisi: geçiş satırlarının DKASC'de yaklaşık %1'i, State Grid 6'da %10'u dışarıda kalıyor.
- `scripts/score_validation.py`:
  - sekiz derin model (`results/deep`, tohum 0–2), LightGBM (tohum 0–2, 1. aşamadaki gibi yeniden eğitiliyor, `random_state` = tohum), persistence ve smart persistence;
  - her veri seti, ufuk ve alt küme için tohum ortalaması tahmini ve tohum tohum skorlar;
  - girdiler kaydediliyor: ham veri ve kullanılan her `val_predictions.npz`;
  - her derin eğitimin `run_status`'u ve pencere SHA-256'sı kontrol ediliyor.
- **Pencere SHA-256'sı.** İlk denemede bulutta yeniden kurulan pencereler Kaggle'dakilerle eşleşmedi. Neden: Kaggle'da pandas 2.3 zaman damgalarını nanosaniye, bulutta pandas 3.0 mikrosaniye tutuyor; zaman indeksi de SHA-256'ya giriyor. Zaman birimi nanosaniyeye eşitlenince dört veri setinde bütün diziler bit bit aynı çıktı. Betik bu eşitlemeyi açıkça yapıyor.
- Sonuç: `results/validation_scores.csv` (+ kayıt).
- Testler: `tests/test_scoring.py` (pencere kuralı, ortak satırlar, eksik tahmin hatası, tohum ortalamasında boşluk, rakip kuralı: tolerans yok, eşitlikte tüm gündüz, sonra havuz sırası, eksik havuz hatası). Toplam 95 test.

Henüz yok: Chronos-2, B1a/B1b/B2/statik topluluk (TRG-Net paketiyle), rakip seçimi, test puanlaması.

## Kontrol etmeni istediklerim

1. **Ortak satırlar:** `common_rows` ve `window_observed` karar 2.1'e uyuyor mu? k'nin listeden çıkarılması savunulabilir mi, sonradan yapılmış bir seçim gibi mi duruyor? Geçiş etiketi ve gündüz koşulu doğru alınmış mı?
2. **Rakip kuralı:** `select_rival` karar 2.2'yi birebir uyguluyor mu (DKASC doğrulama, tohum ortalaması tahmini, geçiş nRMSE'si, tolerans yok, eşitlik kuralları, havuz eksikse ret)? Havuz listesi ve sırası karar 2.2 ile aynı mı?
3. **Adil karşılaştırma:** LightGBM'in üç tohumla yeniden eğitilmesi, derin modellerle LightGBM'in doğrulamada erken durması (iyimser doğrulama skoru) ve tohum ortalamasının bir topluluk etkisi yaratması karşılaştırmayı bozuyor mu?
4. **Pencere SHA-256'sı:** zaman biriminin eşitlenmesi, verinin aynı olduğunu gösterme açısından doğru ve yeterli mi?
5. **A bölümü:** zamanlayıcı düzeltmesi (GPU başına sınır, yeni süreç, hata kaydı), `.pvtr` eki, içe alma betiği ve test raporu kuralında hata ya da kanıtı zayıflatan bir nokta var mı? Test raporu kuralı kanıt düzenini gevşetiyor mu?
6. **Puanlama kodu:** `metrics.evaluate`'in kullanımı, smart persistence referansı, tohum tohum skorlar ve sonuç dosyasının kaydında hata var mı?
7. Kod, README, `docs/` ve sonuç dosyaları arasında çelişki var mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
