# İstek 14 — 13 numaralı paketin ikinci turu: İnceleme 13 düzeltmelerinin kontrolü

Tarih: 22 Kasım 2026
Bu, 13 numaralı paketin ikinci ve son turu. Yapılanlar ve gerekçeleri `incelemeler/yanit-13.md`'de. Henüz hiçbir derin model sonucu yok. Bu tur onaylanırsa Kaggle eğitimleri başlayacak ve eğitim kodu dondurulacak (yanit-13'ün son paragrafı). Bu yüzden özellikle, eğitimden sonra değiştirmek zorunda kalacağımız bir hatayı arıyorum.

Değişen dosyalar:

- `pvtr/provenance.py`: `committed_files`, `not_committed`, `package_members`, `check_package`; kayıt kontrolü buraya taşındı (`find_input`, `current_code`, `check_record`, `verify_record`).
- `scripts/check_provenance.py`: aynı kontrolü kullanıyor.
- `pvtr/deep/runner.py`: `test_forecasts.npz` (etiketsiz), `load_test_forecasts` (rakip seçimi dosyası yokken açmıyor), `data_fingerprint`, `run_status`.
- `scripts/train_models.py`: tek kopya kilidi, doğrulanmayan koşuyu `runs/rejected/` altına taşıma, GPU'yu paylaşan koşu sayısının kaydı.
- Yeni `scripts/kaggle_session.py`: oturumun bütün adımları. `kaggle/pvtr_train.ipynb` artık yalnızca plan ve başlatıcı.
- `scripts/make_kaggle_package.py`: commit'in dosya listesinden paketleme.
- `pvtr/deep/references.py`: TCN-BiLSTM, Zhang M. 2024'ün Şekil 3'üne göre düzeltildi; iki hibrit modelin kaynak notları düzeltildi.
- Testler: `tests/test_provenance.py` (paket kontrolü), `tests/test_deep.py` (koşu dosyaları, doğrulama, test tahmin kapısı, kilit). 84 test, Linux + PyTorch CPU, hepsi geçti (`results/tests/linux-cpu.xml`).
- Belgeler: README, `kaggle/README.md`, `docs/paper-trace.md`, `docs/model-secimi.md`, `docs/kararlar.md` 2.2, yeni `docs/kaynak-denetimi.md`.
- Faz 1 kayıtları yeni kodla yeniden üretildi (CSV'ler bayt bayt aynı).

Yerel bir Kaggle benzetimi yapıldı. Sahte bir commit kuruldu, paket ondan üretildi ve iki oturum çalıştırıldı (DLinear, State Grid 6, 1 tur). Birinci oturum: paket kontrolü geçti, 2 koşu bitti, `--strict` geçti. İkinci oturum: önceki çıktıdaki bir koşunun dosyası değiştirildi; o koşu reddedilip yeniden eğitildi, sağlamı alındı, 3/3 koşu doğrulandı. Pakete sonradan dokunulan bir dosya ilk adımda yakalandı.

## Kontrol etmeni istediklerim

1. K1, K2, K3, Y1–Y4, E1, E3 ve E5 gerçekten kapandı mı? Yanlış ya da eksik kapatılan var mı?
2. `check_package` ve `make_kaggle_package.py`: commit dışı ya da değiştirilmiş bir dosyanın Kaggle'da çalışmasının hâlâ bir yolu var mı? `PVTR_COMMIT.txt`'nin kendisi değiştirilirse ne olur (bu kontrol yalnızca kayıtla tutarlılığı gösterir; commit'in gerçek içeriği git geçmişinde)?
3. `run_status` ve taşıma mantığı: bitmiş bir koşu yanlışlıkla reddedilebilir mi, bozuk bir koşu kabul edilebilir mi? Proje bilgisayarında, Kaggle sonuçları depoya alındıktan sonra `train_models.py` çalıştırılırsa ne olur?
4. Test tahminleri: etiketlerin kaldırılması ve `load_test_forecasts` kapısı K2'yi yeterince karşılıyor mu? Doğrulama dosyasındaki etiketler bir sorun mu?
5. TCN-BiLSTM, Zhang M. 2024'ün Şekil 3'üyle uyumlu mu (makale proje dosyalarında yoksa makalenin anlattığı yapıya göre)?
6. Eğitim kodu donmadan önce düzeltilmesi gereken başka bir şey var mı (eğitim döngüsü, pencereler, kayıt alanları)?
7. Kod, README, `docs/` ve sonuç dosyaları arasında çelişki var mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
