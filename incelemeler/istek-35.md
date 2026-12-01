# İstek 35 — 25. paketin ikinci (son) turu: TRG-Net'in sunuşu ve inceleme 34'ün düzeltmeleri

Tarih: 1 Aralık 2026

Birinci turun cevabı `incelemeler/yanit-34.md`'de. Kod ve metin commit'i d269f23; şekiller, `paper/generated/` ve test
kaydı bu commit'ten temiz bir kopyada üretildi (kayıtlarda `worktree clean`) ve bu istekle birlikte repoda.

## Ne değişti

- **Karar 17 (proje sahibinin kararı, `docs/kararlar.md`):** TRG-Net makalede, README'de ve belgelerde ana odak değil,
  karşılaştırılan modellerden biri. Makalede "Combinations of the experts" altında bir paragraf; mimari şeması (Şekil
  S1), TRG-Net'e özgü fark şekli (Şekil S2) ve planlı test tabloları (Tablo S2, S3) ek materyalde. Planlı testin
  tanımı Bölüm 4.2'de kısaca, tam olarak ek materyal S1'de; sonucu Bölüm 5.2'de sayılarıyla. Analiz ve sonuç değişmedi.
  Kod adları, geçmiş kararlar ve incelemeler değiştirilmedi; `docs/teklif.md` ve `docs/model-secimi.md` başına
  tarihli birer not eklendi.
- **Karar 18 (proje sahibinin kararı):** veri kaynakları verinin kaynağı olarak atıf alır; `KURALLAR.md` madde 2.
- **İnceleme 34'ün maddeleri:** `yanit-34.md`. Özetle: şekil yolları (`\graphicspath`, `paper/figures_src/*.pdf`),
  literatür cümlesi tam metni okunan dört makaleyle sınırlandı, Computers makalesinin ilk yazarı düzeltildi
  (Mauladdawilah), SCImago bağlantıları, yapay zekâ kullanımı Bölüm 4.1'de, özet 250 kelimenin altında, ön yazıdaki
  yanlış ifade düzeltildi.
- **Kod:** `scripts/make_paper_figures.py` (grafik özet; aile adı "Risk-gated network (TRG-Net)"; transfer şeklinde
  model sırası), `scripts/make_latex.py` (kullanılmayan `ROLE` kaldırıldı). Çıktılar: `results/paper/figures/`
  (F1–F3, S1, GA), `paper/generated/` (yalnız kayıtlar değişti), `results/tests/linux-cpu.xml` (161 test geçti).

## Neye bakılsın

1. **Sunuş:** Makalenin hiçbir yerinde (özet, giriş, katkılar, sonuç, highlights, ön yazı) ve README'de TRG-Net ana
   odak ya da "önerilen model" olarak sunuluyor mu? TRG-Net diğer modellerle aynı düzeyde mi anlatılıyor?
2. **Dürüstlük:** Planlı test ve sonucu gizlenmiş ya da yumuşatılmış mı? Hangi kuralların testten önce, hangilerinin
   sonra konduğu (Bölüm 4.1, giriş son paragrafı, sınırlılıklar, özet "exploratory", ön yazı) doğru ve tutarlı mı?
   Bir açıklamanın gereksiz tekrarı ya da eksikliği var mı?
3. **İnceleme 34:** `yanit-34.md`'deki her madde dosyalarda gerçekten yapılmış mı? K1 için T4 tablosundaki altı vakayı
   persistence hariç yeniden say.
4. **Ek materyal:** Ana metindeki "Supplementary Table S1–S8" ve "Fig. S1–S3" atıfları `paper/supplementary.tex`'teki
   sırayla eşleşiyor mu?
5. **Kaynaklar:** Yeni ve düzeltilen künyeler (`paper/references.bib`: husein2026benchmark, zheng2026xlstm,
   guarino2026foundation) ve `docs/kaynak-denetimi.md`'deki SCImago bağlantıları doğru mu?
6. **Kayıtlar:** `results/paper/figures/*.meta.json` ve `results/tests/linux-cpu.xml.meta.json` commit d269f23'ü ve
   `worktree clean`'i gösteriyor mu?

Bu, 25. paketin ikinci ve son turu.
