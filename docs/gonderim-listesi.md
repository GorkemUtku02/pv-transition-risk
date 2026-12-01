# Solar Energy gönderim listesi

Dergi: Solar Energy (Elsevier, ISES). Gönderim: https://www.editorialmanager.com/SEJ/ — makale türü "Regular Paper".
Kurallar 29 Kasım 2026'da derginin "Guide for authors" sayfasından okundu.

## Yüklenecek dosyalar

| Dosya | Nereden | Not |
| --- | --- | --- |
| Makale (LaTeX kaynağı ve PDF) | `paper/main.tex`, `sections/`, `generated/`, `references.bib`; şekiller `results/paper/figures/` ve `paper/figures_src/` altında (Overleaf paketinde hepsi `figures/` klasöründe) | Satır ve sayfa numaralı (`lineno`), tek sütun, numaralı kaynaklar |
| Highlights | `paper/highlights.txt` | 5 madde, her biri en çok 85 karakter; dosya adında "Highlights" geçmeli |
| Ek materyal | `paper/supplementary.tex` → PDF | Tablo S1–S8, Şekil S1–S3, protokol ayrıntıları |
| Şekiller (ayrı dosyalar) | `results/paper/figures/*.pdf` (F0–F3, S1), `paper/figures_src/*.pdf` (akış ve TRG-Net şemaları) | Vektör PDF, Arial benzeri yazı |
| Ön yazı | `paper/cover_letter.md` | Yenilik, önem, 3 hakem önerisi (adı, kurumu, kurumsal e-postası) |
| Çıkar çatışması beyanı | Elsevier'in .docx şablonu | "No interests to declare" seçeneği |
| Grafik özet (isteğe bağlı) | `results/paper/figures/GA_graphical_abstract.png` | En az 1328 × 531 piksel |

## Gönderimden önce doldurulacaklar (yazarlar)

- [ ] E-posta ve ORCID (`paper/main.tex`, `\cortext`). Yazar yalnız Görkem Utku Kaymaz, sorumlu yazar da o (proje sahibinin kararı, 1 Aralık 2026).
- [ ] Hocanın onayı: yazar sırası, iletişim yazarı, CRediT rolleri, yapay zekâ beyanı.
- [ ] Üç hakem önerisi: son üç yılda ortak çalışma yok, derginin editör kurulunda değil, farklı ülkelerden.
- [ ] Repo private yapıldıysa makaledeki "Code availability" cümlesi doğru (editör ve hakemlere, istek üzerine).
- [ ] Overleaf'te derlenmiş PDF'te bütün şekil ve tablolar görünüyor, kaynaklar numaralı.
