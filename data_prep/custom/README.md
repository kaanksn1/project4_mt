# DE→TR Kamu Bilgilendirme Seti

Almanya'daki kurumların **aslı Almanca olan** bilgilendirme metinleri ve
resmî Türkçe çevirilerinden oluşan küçük test seti. Yalnızca test olarak
kullanılır, eğitimde kullanılmaz. Hedef ~300 cümle çifti, alt sınır 200.
Dondurma tarihi: 11 Aralık 2026, 12:00.

Neden ayrı bir set: FLORES'te Almanca ve Türkçe metinlerin ikisi de
İngilizce'den çevrilmiştir. Bu durum pivot rotayı kayırabilir. Bu sette
kaynak metin özgün Almanca'dır. Almanca–Türkçe kamu yönetimi alanında hazır
bir paralel veri seti bulunamadı.

## Akış

1. **Belge topla.** Aynı belgenin Almanca ve Türkçe sürümünü
   `data/raw/custom/` altına koy (gitignore'da). PDF, HTML veya TXT olabilir.
   Web sayfasında metni kopyalayıp `.txt` olarak kaydetmek de olur.
   **İki sürüm aynı baskıdan olmalı.** Türkçe sürüm eski bir baskıysa
   eşleşmeyen bölümleri metinden sil ya da belgeyi kullanma.
2. **Manifeste yaz.** `manifest.example.csv` dosyasını `manifest.csv`
   olarak kopyala. Her belge çifti için `doc_id`, yayıncı, başlık, baskı, iki
   URL ve iki dosya yolunu doldur. Yollar manifest dosyasına göredir.
3. **Kur ve çalıştır.**

   ```bash
   pip install -r data_prep/custom/requirements.txt
   python data_prep/custom/align_docs.py --manifest data_prep/custom/manifest.csv \
       --out data/processed/custom --dump-sentences
   ```

   İlk çalıştırmada LaBSE modeli indirilir (yaklaşık 1,8 GB). CPU'da birkaç
   yüz cümle için birkaç dakika sürer.
4. **Kontrol et.**
   - `data/processed/custom/sentences/` altındaki cümle bölme sonucuna göz at.
   - `summary.md`: belge başına cümle sayısı, kabul ve ret nedenleri.
   - `alignment_report.tsv`: her 1-1 eşleşme, benzerlik puanı ve karar.
   - `python data_prep/check_data.py data/processed/custom/custom_deu_Latn-tur_Latn.jsonl --src-lang deu_Latn --tgt-lang tur_Latn --final-eval`
5. **Değerlendirici kontrolü.** `alignment_check_sample.csv` (seed'li 20
   çift) değerlendiriciye gider: "Aynı anlam? Evet / Kısmen / Hayır". Hizalama
   doğruluğu veri raporuna yazılır.
6. **Dondur.** İki yön dosyası, `summary.md` ve manifest
   `data/frozen/custom/` altına commit edilir. Tahmin girdisi ve referanslar
   FLORES ile aynı biçimde ayrılır.

## Yöntem

| Adım | Ayrıntı |
|---|---|
| Metin çıkarma | PDF: `pypdf`. HTML: standart kütüphane (script, menü, altbilgi atlanır). |
| Satır birleştirme | Paragraf içi satır sonları birleştirilir. Satır sonu tiresi küçük harfle devam ediyorsa silinir (`Kinder-` + `geld`), büyük harfle devam ediyorsa korunur (`Kindergeld-Antrag`). Madde imleri ayrı blok olur. |
| Cümle bölme | Noktalama + büyük harf/rakam sınırı. Almanca (`z. B.`, `bzw.`, `Nr.` …) ve Türkçe (`vb.`, `örn.`, `T.C.` …) kısaltmalarında ve `1. Januar` gibi sıra sayılarında bölünmez. |
| Gürültü | 4 kelimeden kısa parçalar, telefon/URL/e-posta satırları, harf oranı düşük satırlar ve **noktalama ile bitmeyen parçalar** (başlık, tablo hücresi) atılır. |
| Hizalama | LaBSE gömmeleri, sırayı koruyan dinamik programlama: 1-1, 1-0, 0-1, 2-1, 1-2. Atlama maliyeti 0,3, birleşme cezası 0,2. **Çıktıya yalnızca 1-1 eşleşmeler girer.** |
| 1-1 filtreleri | Kosinüs ≥ 0,70; karakter uzunluğu oranı 1/2,2–2,2; iki taraftaki sayılar aynı (`1.500,00` = `1500,00`); çevrilmemiş cümle yok; 80 kelimeden uzun değil; normalize tekrar yok. |
| Kimlik | `custom-0001` …, manifest sırasına göre belirlenimci. `group_id` = `doc_id`, `split` = `test`. |

Değerlendirilen NLLB modeli hizalamada **kullanılmaz**; aksi halde test
verisini modelin kendisi seçmiş olurdu.

## Lisans notu

Metinler kamuya açık bilgilendirme yayınlarıdır. Ders kapsamında, ticari
olmayan değerlendirme amacıyla, kaynak gösterilerek ve özel depoda
kullanılır; veri seti dışarıda yayımlanmaz. Lisansı belirsiz kaynak (şu an
Handbook Germany) netleşmeden eklenmez. Her belgenin URL'si, yayıncısı ve
SHA-256 değeri `summary.md` ve manifestte kayıtlıdır.

## Testler

```bash
python -m unittest discover -s data_prep/tests -v
```

`test_align_docs.py` gerçek model indirmez, sahte bir gömme fonksiyonuyla
cümle bölme, gürültü, hizalama (atlama ve 2-1 birleşme), filtreler, iki yön
çıktısı ve `check_data --final-eval` uyumunu test eder.
