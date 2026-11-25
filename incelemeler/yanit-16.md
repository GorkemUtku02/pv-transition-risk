# Yanıt 16 — İnceleme 16'ya verilen kararlar

İncelenen: TRG-Net kodu, karar 4 ve 5, inceleme 15'in düzeltmeleri. İnceleme sonucu: ONAY: hayır; gerekçe K1 (karar 4'ün sunuluşu), eğitim hazırlığı için onaylanabilir bulundu. Bu, 16 numaralı paketin birinci turu. Düzeltmelerin kontrolü 17. paketin isteğine eklenecek; paket 15 bu turla kapandı.

| Madde | Karar | Yapılan |
| --- | --- | --- |
| K1 Karar 4'ün yeni ana iddiası doğrulama sonuçları görüldükten sonra seçildi | Kabul | `docs/kararlar.md` karar 4'e "Makalede sunuluşu" maddesi: analiz, doğrulama sonuçları görüldükten sonra ve test açılmadan yeniden tanımlanmış olarak sunulur; önceden belirlenmiş ya da doğrulayıcı bir test gibi gösterilmez; tarih ve o sırada görülenler yöntem bölümünde yazılır; eski ana iddianın sonucu ne çıkarsa çıksın raporlanır. |
| Y1 Bulut test raporunun 425bbf2'de üretildiği doğrulanamadı | Kısmen ret | Bulut raporu `results/tests/linux-cpu.xml`; kaydında `git_head` 425bbf2, `worktree: clean`, 24 Kasım 22:04 UTC. İncelemede bakılan `linux-cuda.xml` Kaggle'ın GPU raporu (79139fb); bir sonraki Kaggle oturumunda yeniden kaydedilecek (`docs/paper-trace.md`, kural 5). Kanıt zinciri için bir şey eklemek gerekmiyor: rapor ve kaydı a856034'te depoda. |
| Y2, Ö3 Oracle'ın test tahminleri test etiketine bağlı | Kabul | Karar 5'e "Yorum sınırları": Oracle yalnızca ulaşılamaz üst sınır olarak, ana puanlamadan ayrı verilir. `trgnet.py` docstring'i de bunu söylüyor. |
| Y3, E2, Ö2 Ayrı GRU ve kapasite farkı; BCE dallara ulaşmıyor | Kabul | Karar 5, "Yorum sınırları": TRG-Net yaklaşık 394 bin parametre, tek uzman 109–132 bin. Parametre sayıları ve eğitim süreleri raporlanacak. Bileşenlere karşı kazanç yalnızca risk kapısına atfedilmeyecek. Aynı kapasiteli karşılaştırma TRG-Net / no-BCE; yorum "geleceğin etiketiyle gözetim kapıya yardım etti" çerçevesinde. |
| Y4 Doğrulama bölümü birden çok seçimde kullanılıyor | Kabul | Karar 5, "Yorum sınırları": doğrulama skorları bağımsız kanıt sayılmaz, çıkarım testten. |
| E1 106 testin geçtiği doğrulanmadı | Bilgi | Bulutta 106 test geçti. Bulut test raporu commit'ten sonra yeniden kaydedilecek, GPU raporu 3. Kaggle oturumunda. |
| E3 λ adları ızgarayla sınırlı değil | Kabul | `trg_rules.planned_name`: yalnızca ızgaradaki λ ya da 0. `train_trgnet.py` ve `run_trg` bunu kullanıyor; test eklendi. |
| Ö1 Karar 4'ün statüsü | Kabul | K1'de. |
| Ö4 Paket ve test raporu aynı kodu kapsamalı | Kabul | Kaggle paketi commit'ten kuruluyor ve oturumda commit listesine karşı denetleniyor; GPU test raporu aynı oturumda kaydediliyor. |
| Ö5 Kod ve belgeler uyumlu | Bilgi | Değişiklik yok. |

İnceleme dışında, proje sahibinin isteğiyle (25 Kasım): TRG-Net'in iki dallı bir sürümü kodda seçilebilir yapıldı (`trgnet-<a>+<b>-l<λ>`). Hangi sürümün TRG-Net sayılacağı, üç dallı eğitimler doğrulamada puanlandıktan sonra, test açılmadan kararlaştırılacak; kural karar 5'te. Karşılaştırılan modelin havuzu değişmiyor, bu yüzden sürüm seçimi testi kolaylaştıramıyor.

Testler: 107.
