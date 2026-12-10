# Kişi 2 — Paralel Veri Kontrol Listesi (Taslak)

> **Durum:** Taslak. Dil çifti, veri seti ve resmî bölmeler hocanın yönergesiyle
> kesinleşecek. Eşik değerleri (uzunluk, oran vb.) şimdilik **öneridir**; veri
> geldiğinde train dağılımına bakılarak sabitlenir ve rapora yazılır.
>
> **İlke:** Hiçbir satır sessizce silinmez. Elenen her çift gerekçe koduyla
> `quarantine` dosyasına yazılır, sayılar her bölüm için raporlanır.

Kaynaklar: Week 11 (COE025) s.13–14, 20, 34, 37; MIT 6.864 Lec15 s.12, 28–33;
Lec16 (IBM EM); seq2seq s.84 (alt-kelime); README Bölüm 4 ve 6.

---

## 1. Kaynak, lisans, sürüm

- [ ] Veri kaynağı (URL / kütüphane / sürüm) ve lisans kaydedildi.
- [ ] Çeviri yönü yazıldı (kaynak → hedef). Tersine kullanım ayrıca belirtilir.
- [ ] Ham dosyaların SHA-256 hash'i alındı. **Ham test** dosyası bu aşamada
      dondurulur, sonra değişmez.
- [ ] Resmî bölmeler (train/validation/test) varsa aynen korunur.
- [ ] Alan (domain) ve tür bilgisi not edildi (haber, meclis, altyazı, dini metin vb.).
      Train ile test alanı farklıysa raporda belirtilir (CS224N s.52: domain mismatch).
- [ ] Belge / grup kimliği (doc_id, talk_id vb.) varsa korunur — bölme ve sızıntı
      kontrolü buna dayanır.

## 2. Şema ve kimlikler

Ekip taslağıyla (9 Aralık) uyumlu ortak biçim, JSONL:

```json
{"example_id": "train-000001", "source_text": "...", "target_text": "...", "split": "train", "group_id": "doc-17"}
```

Tahmin girdisi: `example_id`, `source_text`. Tahmin çıktısı: `example_id`, `prediction_text`.

- [ ] `example_id` benzersiz ve yeniden üretilebilir (bölüm + orijinal sıra
      numarası; karıştırma sonrası değişmemeli).
- [ ] `group_id` veya `document_id` kaynak sağlıyorsa doldurulur, yoksa boş bırakılır ve raporda yazılır.
- [ ] Kaynak ve hedef satır sayıları eşit; sayılar ham veriyle karşılaştırıldı.
- [ ] Alan adları Kişi 3, 4, 5 ile model kodundan **önce** onaylandı.

## 3. Biçim ve kodlama

- [ ] Tüm dosyalar UTF-8; hatalı bayt yok.
- [ ] Unicode NFC normalizasyonu uygulandı (ham metin ayrıca saklanır).
- [ ] Kontrol karakterleri, sıfır genişlikli karakterler, BOM temizlendi.
- [ ] HTML/XML etiketleri, URL'ler, e-posta adresleri sayıldı; ne yapılacağı
      (silme / koruma / yer tutucu) kararlaştırılıp yazıldı.
- [ ] Baştaki/sondaki boşluklar ve çoklu boşluklar düzeltildi.
- [ ] **Boş çift kontrolü:** kaynak veya hedefi boş olan çiftler karantinaya.
- [ ] **Türkçe büyük/küçük harf tuzağı** (dilde Türkçe varsa): Python'da
      `"İ".lower()` → `"i̇"` (i + birleşik nokta), `"I".lower()` → `"i"` (yanlış,
      `ı` olmalı). Küçük harfe çevirme gerekiyorsa önce `İ→i`, `I→ı` eşlemesi
      yapılır. Karşılaştırma anahtarlarında da aynı kural kullanılır.

## 4. Hizalama kalitesi

- [ ] **Uzunluk oranı filtresi** (Gale–Church fikri, Lec15 s.30): karakter
      uzunluğu oranı train dağılımında aykırı olan çiftler işaretlenir
      (öneri: oran > 3 veya < 1/3, ya da log-oranda ortalama ± 3 std).
- [ ] **Çevrilmemiş çift:** kaynak == hedef (veya normalize hali aynı) →
      karantina. İstisna: sayı/özel isim gibi kısa satırlar ayrı sayılır.
- [ ] **Yanlış dil:** dil tespiti (ör. `fasttext lid.176` veya `langid`) ile
      kaynak/hedefin beklenen dilde olmadığı çiftler işaretlenir.
- [ ] **Sayı uyumu:** kaynakta ve hedefte geçen rakam kümeleri farklıysa işaret
      (tarih, saat, miktar hataları için ucuz bir sinyal).
- [ ] **1–2 / 2–1 segment** (Week 11 s.14, Lec15 s.28): bir cümlenin iki cümleye
      bölündüğü çiftler aynı satırda kalır; satır kaydırma (off-by-one) varsa
      ardışık satırlarda topluca bozulma görülür — rastgele örnekte kontrol.
- [ ] **Elle örneklem denetimi** (Week 11 s.13): her bölümden rastgele 100 çift
      + filtrelerin işaretlediklerinden 50 çift okunur. Anlam çelişkisi
      (olumsuzluk, zaman, kişi, sayı) → karantina + gerekçe. Hata oranı raporlanır.

## 5. Uzunluk sınırları

- [ ] Token uzunluk dağılımı (min / ortalama / p95 / max) her bölüm için çıkarıldı.
- [ ] **Direct ve pivot çıkarımı için:** test cümlelerinin NLLB token uzunluğu
      `max_new_tokens` sınırıyla karşılaştırıldı; kesilme riski olan kimlikler
      Kişi 3 ve 4'e bildirildi. Pivotta İngilizce ara metin de bu sınıra tabidir.
- [ ] (Yalnız fine-tune bonusu seçilirse) train alt kümesi için uzunluk sınırı belirlendi.
- [ ] Uzunluk filtresi **yalnızca train**'e uygulanır. Validation/test
      filtrelenmez; gerekirse sadece raporlanır.

## 6. Tekrarlar

Her kontrol iki seviyede yapılır: **birebir** ve **normalize** (NFC + Türkçe
duyarlı küçük harf + noktalama ve fazla boşluk silme). Kullanılan kural rapora yazılır.

- [ ] Bölüm içi birebir tekrar eden **çiftler** sayıldı; train'de tekilleştirme
      kararı (tut / sil) kaydedildi.
- [ ] Aynı kaynağın **farklı hedeflerle** eşleştiği durumlar sayıldı (geçerli
      parafraz olabilir; silinmez, raporlanır).
- [ ] Aynı hedefin farklı kaynaklarla eşleştiği durumlar sayıldı.
- [ ] (İsteğe bağlı) Neredeyse-aynı çiftler: karakter n-gram Jaccard veya
      MinHash ile eşik üstü çiftler örneklenip incelenir.

## 7. Sızıntı (leakage)

- [ ] Bölümler arası örtüşme sayıldı — **kaynak**, **hedef** ve **çift** için
      ayrı ayrı, birebir ve normalize: train∩val, train∩test, val∩test.
- [ ] Resmî bölmeler korunuyorsa örtüşme **silinmez**, raporlanır ve ekipçe
      değerlendirilir (README Bölüm 6).
- [ ] Yeni bölme gerekiyorsa **gruplu bölme** (Week 11 s.20): aynı belge,
      kopyası ve neredeyse-aynıları tek gruba konur, grup bütün olarak tek bölüme
      gider. Seed kaydedilir.
- [ ] Tokenizer / BPE / sözlük **yalnızca train** ile eğitilir (README Bölüm 4).
- [ ] Gürültülü kanal sistemi kurulursa P(e) dil modeli için kullanılan tek dilli
      veride **test hedef cümleleri bulunmamalı** — ayrıca kontrol edilir.
- [ ] Hazır (pretrained) model kullanılırsa test setinin yaygın bir kamu
      benchmark'ı olup olmadığı not edilir (önceden görülmüş olma riski).
- [ ] Filtre ve eşik kararları train/validation'a bakılarak verilir; test
      içeriğine göre karar verilmez.
- [ ] Tahmin girdisinde yalnızca `example_id` + `source_text` bulunur; referans
      sadece Kişi 5'in puanlamasında kullanılır.
- [ ] **Direct ve pivot aynı sabit test kimlik listesini kullanır.** Liste ve
      referans dosyası model çıktısı görülmeden commit edilir (hash ile).
- [ ] Sabit test dosyası `--final-eval` ile kontrol edildi: test kaydı var, her
      test kimliğinin kaynağı ve referansı dolu, kimlikler benzersiz.
- [ ] Veri setinin metinleri hangi dilden çevrildi (orijinal dil İngilizce mi)
      raporlandı; bu pivot rotayı kayırabilir (Kişi 5'e bildirilir).

## 8. Veri raporu çıktıları

- [ ] Kaynak, lisans, sürüm, hash, yön.
- [ ] Her bölüm için **adım adım sayı tablosu**: ham → boş → kodlama → uzunluk
      → oran → dil → tekrar → son. Her adımda elenen sayı ve gerekçe kodu.
- [ ] Bölümler arası örtüşme tablosu (birebir / normalize, kaynak / hedef / çift).
- [ ] Uzunluk dağılımı özeti ve elle denetim hata oranı.
- [ ] Karantina dosyası (`example_id`, gerekçe kodu, örnek).
- [ ] Çalıştırma komutları, paket sürümleri, seed.

## 9. Yönergeyle netleşecekler

- Dil çifti ve yön (iki yön bonusu seçildi: X → Y ve Y → X), veri seti ve resmî bölmeler
- Her iki yönün NLLB kodları (`--src-lang` / `--tgt-lang`)
- Metrik (BLEU ise sacreBLEU imzası) — normalizasyon kararlarının puanlamayla uyumu Kişi 5 ile kontrol edilir
