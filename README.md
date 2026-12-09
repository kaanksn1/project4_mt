# Proje 4: Makine Çevirisi (MT) — Planlama Notu

> **Durum:** `project4_mt/` özel GitHub deposu hazır. Kişi 2 veri hazırlığına
> geçebilir. Makine çevirisi konusu ve teknik gereksinimler hocanın
> yönergesiyle kesinleşecek.

## 1. Şu ana kadar yapılanlar

| # | İşlem | Sonuç |
|---|---|---|
| 1 | Kullanıcının verdiği proje çerçevesi okundu. | Plan çıkarıldı. Kullanıcının isteği üzerine onay beklenmeden uygulamaya geçilmedi. |
| 2 | Ders slaytları `pdftotext` ile metne çevrilip okundu. | Konu kapsamı çıkarıldı (bkz. Bölüm 3). |
| 3 | `lec17b.pdf` metne çevrilmeye çalışıldı. | **Otomatik metin çıkarma başarısız.** Codex slaytları görsel olarak inceledi (bkz. Bölüm 3). |
| 4 | Ders eşlemesi Codex incelemesine göre düzeltildi. | Kaynak özeti Bölüm 3'te. |
| 5 | Yerel Git deposu `main` dalıyla açıldı, `.gitignore` eklendi ve ortak akış yazıldı. | Kişi 1 yerel hazırlığı tamamlandı. |
| 6 | `main` özel GitHub deposuna yüklendi ve Kişi 2–5'e yazma davetleri gönderildi. | Ekip üyeleri daveti kabul ettikten sonra kendi dallarını yükleyebilir. |

Hoca yönergesi **henüz alınmadı**. Stanford CS224N Assignment 4
(Cherokee→English) Stanford'un kendi ödevidir. Bizim görevimiz olduğu
**varsayılmıyor**.

## 2. İncelenen kaynaklar

Kullanıcının paylaştığı ders PDF'leri (özgün dosya adları):

- `lec15.pdf`
- `lec16.pdf`
- `lec17.pdf`
- `lec17b.pdf`
- `seq2seq.pdf`
- `stanford-nmt.pdf`
- `cs224n-2021-lecture07-nmt.pdf`

Metin çıkarmak için şu komut kullanıldı (Git Bash):

```bash
pdftotext -layout <dosya.pdf> -
```

Not: Depodaki `.venv` ortamında `pypdf` kurulu değil. Bu yüzden `pdftotext` (mingw64) kullanıldı.

## 3. Slaytlarda işlenen konular

| Slayt | Konu | Projeye olası etkisi |
|---|---|---|
| lec15 | Makine çevirisine giriş, gürültülü kanal modeli, BLEU, cümle hizalama (Gale–Church), IBM Model 1 | Değerlendirme protokolü, paralel veri hizalama, sözcük hizalama |
| lec16 | IBM Model 1 ve 2, EM ile eğitim, distortion, decoding | Sözcük hizalama modelleri. Decoding bir çeviri sistemi kurulursa gerekir. |
| lec17 | Phrase-based çeviri, syntax-based çeviri (Wu 1995 ITG, Yamada & Knight) | Klasik çeviri sistemi adayı |
| lec17b | Clause Restructuring for SMT (Collins vd.) | Olası ek yöntem (bkz. aşağıdaki not) |
| seq2seq, stanford-nmt, cs224n lec07 | Seq2seq, BiRNN kodlayıcı, attention, beam search, alt-kelime birimleri | NMT modelleri |

### IBM Model 1 ve 2

IBM Model 1 ve 2 **sözcük hizalama modelleridir**. EM ile P(f|e) çeviri
olasılıklarını ve (Model 2'de) hizalama/distortion olasılıklarını öğrenirler.
Kendi başlarına çeviri üretmezler.

Bunlarla tam bir çeviri sistemi kurulacaksa cümle üretme akışı ayrıca
tanımlanmalı:

1. Bir dil modeli P(e)
2. Gürültülü kanal skoru P(e)·P(f|e)
3. Bir decoder (örneğin stack veya greedy decoding)

Alternatif olarak IBM hizalamaları phrase-based sistem için öbek çıkarımında kullanılabilir (lec17).

### lec17b notu

`pdftotext` ile otomatik metin çıkarma başarısız oldu. Çıktıda başlık
okunuyor ama içerik anlamsız karakterlerden oluşuyor. Codex slaytları görsel
olarak inceledi ve slayttaki örneği doğruladı.

Çalışmanın yöntemi:
1. Almanca kaynak cümle sözdizimsel kurallarla İngilizce sözcük sırasına yaklaştırılır.
2. Yeniden sıralanmış cümle phrase-based sistemle İngilizceye çevrilir.

### Transformer

Transformer şimdilik yalnızca **olası bir yöntem**. Stanford 2021 slaytında
(cs224n lec07) sonraki dersin konusu olarak geçiyor. Paylaşılan slaytlarda
ayrıntılı işlenmiyor.

### Çıkarım

Derste klasik istatistiksel MT ve NMT birlikte işlenmiş. Bu yüzden yönergenin
klasik bir sistem (IBM tabanlı gürültülü kanal veya phrase-based) ile bir NMT
modelini birlikte istemesi **olası**. Yönerge gelmeden bu kesin kabul edilmiyor.

## 4. Kesin olanlar

Bunlar kullanıcının verdiği çerçeveden ve önceki projelerin kurallarından gelir.

### Roller

| Kişi | Sorumluluk |
|---|---|
| Claude | Onaylanan görevlerin kodu ve testleri |
| Codex | İnceleme ve düzeltme promptları |
| Kişi 1 ve Codex | Eğitim ve deneylerin çalıştırılması |
| Kişi 1 | GitHub, çalışma ortamı, entegrasyon ve merkezî koşular |
| Kişi 2 | Veri hazırlama ve bölmeler (split) |
| Kişi 3 | Yönergeye göre atanacak klasik yöntemler |
| Kişi 4 | Yönergeye göre atanacak nöral yöntemler |
| Kişi 5 | Değerlendirme, karşılaştırma, sunum |

- Her üyenin branch'i, PR'ı ve katkı raporu kendisine aittir.
- Commit, push ve PR işlemlerini görev sahibi yapar.
- Ortak entegrasyon ve çalıştırmalar model kodunun yazarlığını değiştirmez.

### Veri

- Resmi bölmeler korunur. Ham test verisi erken aşamada sabitlenir (hash ile).
- Bölmeler arasında belge veya kaynak sızıntısı engellenir.
- Tam ve normalize edilmiş tekrarlar ölçülür. Sayılar ve yöntem raporlanır.
- Proje için yeni bir sözlük veya tokenizer eğitilecekse yalnızca train verisi kullanılır.

### Seçim ve test

- Model ve ayar seçimi validation üzerinden yapılır.
- Testten önce şunlar sürüm kontrolünde dondurulur: veri sürümü, çeviri yönü, model ayarları, checkpoint, decoding ayarları ve metrik protokolü.
- Resmi test üzerinde ayar yapılmaz.
- Çıkarım sırasında modele yalnızca kaynak cümle verilir. Referans sadece puanlamada kullanılır.

### Pilot

- Gerçek eğitim komutu küçük bir train alt kümesiyle denenir.
- Pilotun geçmesi "tam eğitim bitti" veya "bütçe doğrulandı" olarak raporlanmaz.

### Tekrarlanabilirlik

- Kaydedilecekler: veri ve model kaynağı, paket sürümleri, seed, komutlar, donanım, çıktı yolları.
- Tüm modeller aynı değerlendirme kümesinde aynı yöntemle puanlanır.
- Sonuçlar türüne göre etiketlenir: `pretrained_inference`, `fine_tuned` veya `from_scratch`.
- Yalnızca gerçekten üretilmiş sonuçlar raporlanır.
- **BLEU seçilirse:** puanlama sacreBLEU ile yapılır ve sacreBLEU imzası her sonuçla birlikte kaydedilir.

## 5. Yönergeye bağlı kararlar (açık)

- Dil çifti ve çeviri yönü
- Veri seti, resmi bölmeler ve lisans
- Zorunlu modeller (klasik SMT ve/veya NMT, hangileri)
- Klasik sistem istenirse: IBM tabanlı gürültülü kanal mı, phrase-based mi?
- Transformer'ın gerekip gerekmediği
- Eğitim türü (sıfırdan, fine-tuning, hazır modelle çıkarım)
- Metrikler (BLEU, chrF, insan değerlendirmesi?)
- Donanım ve süre bütçesi
- Teslim edilecekler (rapor, sunum, kod, katkı dosyaları)
- lec17b'nin (clause restructuring) projede zorunlu olup olmadığı

## 6. Kişi 2 veri hazırlığı

Kişi 2 şimdi veri gereksinimlerini, veri kaynağı ve lisans kontrolünü, örnek
şemasını ve örtüşme raporu taslağını hazırlayabilir. Dil çifti ve veri seti
kararı hocanın yönergesine bağlı. Veri doğrulama ve hazırlama kodu, veri kaynağı
ve ortak biçim kesinleştiğinde Kişi 2'nin dalında hazırlanır.

Çeviri görevi doğrulanırsa Kişi 2 ve Kişi 5 ile gözden geçirilecek taslak:

| Çıktı | Önerilen alanlar ve kullanım |
|---|---|
| Paralel veri | `example_id`, `source_text`, `target_text`, `split`. Kaynak sağlıyorsa belge veya grup kimliği. Örnek kimlikleri benzersiz ve yeniden üretilebilir olmalı. |
| Kaynak ve bölüm raporu | Veri kaynağı, lisans, sürüm veya hash, dil yönü, bölüm başına örnek sayısı, boş veya hizasız çiftler. Bölümler arası birebir ve normalize örtüşme sayılarını kullanılan kuralla birlikte kaydet. |
| Tahmin ve puanlama | Tahmin girdisi örnek kimliği ve kaynak metni içerir. Çıktı örnek kimliği ve tahmin metnidir. Kişi 5 referans metinleri örnek kimliğiyle eşleştirir ve eksik veya yinelenen kimlikleri denetler. |

Resmî bölümleri koru. Örtüşme varsa raporla ve ekipçe değerlendir. Yeni bölüm
gerekiyorsa belge veya grup bilgisi bulunan örnekleri aynı bölümde tut. Veri
formatını ve alan adlarını ilk model kodundan önce ekipçe netleştir.

## 7. Kişi 1 entegrasyon ve koşu sırası

9 Aralık 2026 ortam ön kontrolünde WSL2 Ubuntu 24.04 üzerinde AMD Radeon RX
7800 XT ve PyTorch 2.9.1 / ROCm 7.2.1 ile küçük bir tensör işlemi geçti.
Projenin paket ortamı ve gerçek eğitim komutunun pilotu, model gereksinimleri
belirlendiğinde doğrulanacak.

1. **Yönerge ve GitHub.** Hoca duyurusundan konu, veri, yöntem, metrik ve teslim
   koşullarını doğrula. Ekip üyeleri [özel GitHub deposunun](https://github.com/kaanksn1/project4_mt)
   davetini kabul ettikten sonra kendi dallarında çalışır ve `main` dalına PR açar.
2. **Ortak giriş ve çıkışlar.** Kişi 2'nin veri hazırlığı ve Kişi 5'in
   değerlendirme biçimi üzerinden ortak veri ve tahmin arayüzünü doğrula.
   Kişi 3 ve 4'ten model ayarlarını, eğitim ve tahmin komutlarını, beklenen
   çıktı yollarını ve doğrulama sonucunu al.
3. **Ortam ve pilot.** Model gereksinimleri belli olunca Python, paket ve
   donanım sürümlerini kaydet. Her modeli gerçek komutla küçük bir train
   alt kümesinde dene. Loss, checkpoint kaydı, yeniden yükleme ve tahmin
   akışını doğrula. Tam koşuyu planlamak için pilot süresini ve bellek
   kullanımını ölç.
4. **Eğitim ve test.** Merkezî eğitim koşularını çalıştır, model ayarlarını
   validation ile seç ve koşu kayıtlarını sakla. Veri sürümünü, checkpoint'i,
   çözümleme ayarlarını ve puanlama protokolünü commit ile sabitle. Ardından
   resmî test koşusunu başlat ve sonuçları doğrulama için Kişi 5'e ver.
