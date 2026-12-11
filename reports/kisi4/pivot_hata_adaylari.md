# Kişi 4 — Pivot hata adayları (resmî koşular)

> **Durum: aday listesi.** Buradaki 14 örneğin hiçbiri iki dilli bir değerlendiriciyle doğrulanmadı. Her biri **"aday – iki dilli doğrulama yapılmadı"** olarak okunmalı. Seçim ve yorumlar Kişi 4'e (Adnan) ait. Hakem (LLM) ya da insan kararlarına dayanmıyor.

## Kaynak dosyalar

- **Koşular:** `kisi1-runs` dalı, commit [`5b8eadc`](https://github.com/kaanksn1/project4_mt/commit/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97) (Serdar Kaan, Kişi 1, `kaanksn1`). Bu commit `main` `c4ca248` üzerinde ve şu dosyaları içeriyor:
  - `runs/direct/*.jsonl`
  - `runs/pivot/*.jsonl`
  - dondurulmuş girdiler ve referanslar (`data/frozen/`)
- **Ayarlar:** NLLB-200 distilled 600M, revision `f8d333a0…`, 4 beam, `max_new_tokens` 256. İki rotada aynı.
- **Dokunulmayanlar:** Resmî çıktı dosyaları değiştirilmedi, yeniden koşu yapılmadı. Skor tablosu (`runs/eval/all/scores.md`) yeniden hesaplanmadı.
- **Cümle chrF++:** Yalnızca adayları sıralamak için kullanıldı; resmî bir sayı değildir.
- **Bağlantılar:** Her örneğin altındaki bağlantılar, ilgili satıra `5b8eadc` permalink'iyle gider.

## Seçim yöntemi

1. **Otomatik işaretleme** ([`select_candidates.py`](select_candidates.py)): Betik 2 set × 2 yön = 4 koşunun toplam 2.552 pivot satırını, her birini direct karşılığıyla birlikte okur. Cümle chrF++ için sacreBLEU 2.6.0 kullanır (`word_order=2`, `scores.md` imzasındaki sürüm). Aday sayılması için şu koşullardan biri yeter:
   - **chrF farkı:** Δ = pivot − direct ≤ −15.
   - **`omission`:** Pivot son çevirisi direct'in %60'ından kısa ve direct'te tekrar döngüsü yok. Ara metin kaynağın en az %70'i uzunluktaysa adım 2, değilse adım 1 sayılır.
   - **`negation`:** Kaynakta ve direct'te olumsuzluk var, pivot son çevirisinde yok. Ara metinde de yoksa adım 1, varsa adım 2 sayılır.
   - **`number`:** Kaynaktaki bir sayı direct'te var, pivotta yok. Ara metinde de yoksa adım 1 sayılır.
   - **`pronoun`:** TR→DE'de ara metinde cinsiyetli İngilizce zamir var, kaynakta cinsiyet belirten sözcük yok.
   - **`loop`:** 1–4 sözcüklük bir öbek arka arkaya en az 4 kez tekrarlanıyor (Kişi 3'ün PR #11'deki eşiği).

   Sonuç: 249 satır, tam liste [`pivot_aday_listesi.csv`](pivot_aday_listesi.csv). Bayrak sayıları (bir satır birden çok bayrak taşıyabildiği için toplam 249'dan büyüktür):

   | Bayrak | Satır |
   |---|---:|
   | yalnızca chrF farkı | 81 |
   | `pronoun` | 78 |
   | `omission` | 35 |
   | `number` | 32 |
   | `negation` | 28 |
   | `loop` | 1 |

2. **Elle okuma:** Her bayrak türünde en düşük Δ'li satırlar okundu: `loop` 1, `omission` 9, `negation` 8, `number` 6, `pronoun` 7, yalnızca chrF farkı 10. Bunların dışında:
   - `custom-0224` ve `custom-0227`, token sınırı ve döngü incelemesinden eklendi (bkz. [`token_siniri.md`](token_siniri.md)).
   - `flores-devtest-0299`, `mt/diagnose.py` çıktısı okunurken bulundu.
3. **Seçim ölçütü:** Bir satır listeye ancak şu iki koşulu birlikte sağlıyorsa alındı:
   - pivot ile direct **anlamca ayrışıyor**, yani biri bir bilgiyi taşıyıp öteki taşımıyor ya da farklı bir şey söylüyor;
   - hatanın başladığı adım ara metinden okunabiliyor.

   Yalnızca farklı ifade edilmiş ama anlamı aynı çeviriler alınmadı.

### Elenenler ve neden

- **`pronoun` bayrağı (okunan 7 satır):** Hepsinde referans da `er` / `sie` kullanıyor ya da direct aynı zamiri seçiyor. Bunlar pivota özgü bir hata değil.
  - Örnek: `flores-devtest-0144` (Winfrey). İngilizce adımda *his / he* oluyor ve Almancada *er* olarak taşınıyor; referansta *sie*. Ancak direct de *er* diyor, bu yüzden iki rotanın **ortak** hatası sayıldı ve listeye alınmadı.
- **Yalnızca chrF farkı (okunan 10 satırın 9'u):** Kısa cümlelerde farklı ama doğru ifadeler, örneğin `custom-0238` *Keep medicines out of the reach of children.* → *Halten Sie Medikamente außer Reichweite von Kindern.*. Cümle chrF++ kısa cümlelerde bu tür ifade farklarını hata gibi gösteriyor.
- **`flores-devtest-0135`:** Pivotun *22:00–23:00* çevirisi kaynaktaki *11:00* yerine referansla uyuşuyor; kaynak cümlenin kendisi tutarsız. Hata adayı sayılmadı.
- **`flores-devtest-0469` (döngü):** İki rota da tekrar döngüsünde, aralarında anlam farkı yok. [`token_siniri.md`](token_siniri.md) içinde ele alınıyor.

## Bulunan örüntü: FLORES DE→TR'de pivot 2. adımda içerik düşürüyor

`select_candidates.py` aynı eşikle simetrik bir sayım da yapıyor. İki çıktıda da tekrar döngüsü olmayan satırlarda, bir rotanın çıktısı ötekinin %60'ından kısa mı diye bakılıyor:

| Set | Yön | n | Pivot < 0.6 × direct | Bunlardan ara metni ≥ 0.7 × kaynak olanlar | Direct < 0.6 × pivot |
|---|---|---:|---:|---:|---:|
| FLORES | DE→TR | 1012 | **29** | **25** | 5 |
| FLORES | TR→DE | 1012 | 4 | 3 | 8 |
| custom | DE→TR | 264 | 1 | 0 | 4 |
| custom | TR→DE | 264 | 1 | 0 | 1 |

- **DE→TR'de belirgin asimetri:** FLORES DE→TR'de pivot 29 satırda direct'e göre çok kısa; ters durum yalnızca 5 satırda.
- **Düşme büyük olasılıkla 2. adımda:** Bu 29 satırın 25'inde İngilizce ara metin karakter sayısıyla kaynağın en az %70'i uzunlukta. Bu bir uzunluk ölçüsüdür, ara metnin tam olduğunu tek başına göstermez; ama içeriğin İngilizcede durup **EN→TR adımında düştüğüne** işaret ediyor. Liste bu 25 satırdan 4'ünü içeriyor: `flores-devtest-0353`, `0562`, `0626`, `0782`. Listedeki öbür 2. adım örnekleri (`custom-0224`, `flores-devtest-0381`, `0817`, TR→DE `0085`) bu sayıma girmiyor.
- **Uzunluk ölçüsü yaklaşık:** Karakter oranı yalnızca bir işaret. Her vaka aşağıda elle okundu, ama 25 satırın hepsi okunmadı.
- **Skorla ilişki kurulmadı:** Bu örüntü toplam skorda pivotun DE→TR'de önde olmasıyla çelişmiyor (`scores.md`: chrF++ 46.3 → 47.0). Skorlar yeniden hesaplanmadı. Bu düşmelerin skora etkisi ölçülmedi.

## Özet tablo

| # | example_id | Set / yön | Tür | Hatanın başladığı adım |
|---:|---|---|---|---|
| 1 | `custom-0224` | custom DE→TR | içerik düşmesi | 2 |
| 2 | `custom-0227` | custom DE→TR | sözcük / kurum adı kayması | 1 |
| 3 | `custom-0137` | custom DE→TR | anlam kayması (kapsam) | 1 |
| 4 | `flores-devtest-0381` | FLORES DE→TR | içerik düşmesi + olumsuzluk kaybı | 2 |
| 5 | `flores-devtest-0562` | FLORES DE→TR | içerik düşmesi (tarih) | 2 |
| 6 | `flores-devtest-0817` | FLORES DE→TR | içerik düşmesi (sayı) | 2 |
| 7 | `flores-devtest-0626` | FLORES DE→TR | içerik düşmesi | 2 |
| 8 | `flores-devtest-0353` | FLORES DE→TR | içerik düşmesi | 2 |
| 9 | `flores-devtest-0782` | FLORES DE→TR | içerik düşmesi + olumsuzluk kaybı | 2 |
| 10 | `flores-devtest-0706` | FLORES DE→TR | sözcük kayması + olumsuz yan cümle kaybı | 1 (2'de devam) |
| 11 | `flores-devtest-0611` | FLORES TR→DE | içerik düşmesi | 1 |
| 12 | `flores-devtest-0085` | FLORES TR→DE | sayı / birim değişimi | 2 |
| 13 | `flores-devtest-0299` | FLORES TR→DE | kurum adı kayması | 1 |
| 14 | `custom-0257` | custom TR→DE | sayı / aralık birleşmesi | 1 |

Toplam: 8 örnekte hata 2. adımda (EN → hedef), 6 örnekte 1. adımda (kaynak → EN) başlıyor. Bu sayım elle yapıldı; betiğin `steps` sütunu bir yerde ayrılıyor: `flores-devtest-0706` betikte yalnızca 2. adım (`negation`) olarak işaretli, elle okumada ise 1. adımda başlayan bir sözcük kayması da bulundu. Bu örnekte ayrıca olumsuz yüklem 2. adımda düşüyor.

## Örnekler

### 1. `custom-0224` — custom DE→TR · içerik düşmesi

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 15.7, pivot 13.7 (Δ -2.0).

| | Metin |
|---|---|
| Kaynak | Vielleicht bekommen Sie vom Arzt/von der Ärztin » ein Rezept für Medikamente oder für Heil- und Hilfsmittel » eine Einweisung ins Krankenhaus DAS REZEPT Wenn Sie Medikamente brauchen, bekommen Sie vom Arzt ein rosafarbenes Rezept, auf dem die Handelsnamen der Medikamente aufgeführt sind. |
| Referans | » Size ilaç veya kürler ve yardımcı gereçler için bir reçete verebilir » Sizi hastaneye sevk edebilir REÇETE İlaca ihtiyacınız olduğunda doktor size üzerinde ilaçların ticari adlarının bulunduğu pembe renkli bir reçete verir. |
| Direct | Doktorunuzdan bir ilaç reçetesini veya ilaç … [‘İSAK’ ×74 tekrar; tam metin 89 sözcük, bağlantıda] |
| İngilizce ara (`pivot_en_text`) | You may receive a prescription from your doctor  for medicines or for medical supplies  an admission to the hospital  The prescription If you need medicines, you will receive a pink prescription with the trade names of the medicines on it. |
| Pivot | Doktorunuzdan ilaçlar veya tıbbi malzemeler için reçete alabilirsiniz. |

İngilizce ara metin kaynağın iki parçasını da taşıyor: reçete/sevk listesi ve "pembe reçete" cümlesi. Türkçe son çeviri ise yalnızca ilk parçayı veriyor; sevk ("admission to the hospital") ve pembe reçete cümlesi 2. adımda düşmüş. Direct burada tekrar döngüsüne girip `max_new_tokens` sınırına takıldı (bkz. `token_siniri.md`). İki rota farklı biçimde bozuluyor: direct'te akıcılık çöküyor, pivotta içerik eksik kalıyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/deu_Latn-tur_Latn.input.jsonl#L222) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/deu_Latn-tur_Latn.ref.jsonl#L222) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/custom_deu_Latn-tur_Latn.jsonl#L222) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/custom_deu_Latn-tur_Latn.jsonl#L222)

### 2. `custom-0227` — custom DE→TR · sözcük / kurum adı kayması

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **1. adım (kaynak → EN)**. Cümle chrF++: direct 13.9, pivot 29.2 (Δ +15.3).

| | Metin |
|---|---|
| Kaynak | Hierzu berät Sie die Krankenkasse und stellt ggf. einen „Befreiungsausweis“ aus. |
| Referans | Sağlık sigortası bu konuda size danışmanlık yapar ve duruma göre bir “muafiyet kimliği” düzenler. |
| Direct | Bu konuda sağlık kuruluşuna danışın ve … [‘eçim kartı’ ×27 tekrar; tam metin 62 sözcük, bağlantıda] |
| İngilizce ara (`pivot_en_text`) | The health insurance fund will advise you and, if necessary, issue a discharge card. |
| Pivot | Sağlık sigortası fonu size tavsiyelerde bulunacak ve gerekirse bir boşaltma kartı verecektir. |

*Befreiungsausweis* (muafiyet belgesi) İngilizcede *discharge card* oldu; Türkçeye *boşaltma kartı* olarak geçti. Kayma 1. adımda başlıyor, 2. adım İngilizceyi sadık biçimde aktarıyor. Direct'te ise *eçim kartı* tekrar döngüsü var. Bu vakayı Kişi 3 de PR #11'de (`analysis/kisi3/README.md` §2) pivota özgü 1. adım hatası olarak not etti.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/deu_Latn-tur_Latn.input.jsonl#L225) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/deu_Latn-tur_Latn.ref.jsonl#L225) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/custom_deu_Latn-tur_Latn.jsonl#L225) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/custom_deu_Latn-tur_Latn.jsonl#L225)

### 3. `custom-0137` — custom DE→TR · anlam kayması (kapsam)

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **1. adım (kaynak → EN)**. Cümle chrF++: direct 41.8, pivot 6.3 (Δ -35.5).

| | Metin |
|---|---|
| Kaynak | Für wen gilt der Mindestlohn nicht? |
| Referans | Asgari ücret kimler için geçerli değildir? |
| Direct | Kimler için minimum maaş geçerli değil? |
| İngilizce ara (`pivot_en_text`) | Who doesn't get the minimum wage? |
| Pivot | Kim minimum maaş almıyor? |

Kaynak, asgari ücretin *kimler için geçerli olmadığını* soruyor: yasal kapsam. İngilizce ara metin bunu *Who doesn't get the minimum wage?* ("kim almıyor?") diye çevirmiş; Türkçe pivot da *Kim minimum maaş almıyor?* olmuş. Kapsam sorusu fiilen ücret alamama sorusuna dönmüş. Direct anlamı koruyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/deu_Latn-tur_Latn.input.jsonl#L135) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/deu_Latn-tur_Latn.ref.jsonl#L135) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/custom_deu_Latn-tur_Latn.jsonl#L135) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/custom_deu_Latn-tur_Latn.jsonl#L135)

### 4. `flores-devtest-0381` — FLORES DE→TR · içerik düşmesi + olumsuzluk kaybı

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 68.8, pivot 48.1 (Δ -20.7).

| | Metin |
|---|---|
| Kaynak | Wir bauen unsere Häuser aus Pflanzen und stellen Kleidung aus Pflanzen her. Wir ernähren uns hauptsächlich von Pflanzen. Ohne Pflanzen könnten Tiere nicht überleben. |
| Referans | Evlerimizi bitkilerden yapıyoruz ve kıyafetlerimizi bitkilerden yapıyoruz. Yediğimiz yiyeceklerin çoğu bitkidir. Bitkiler olmadan hayvanlar hayatta kalamazdı. |
| Direct | Evlerimizi bitkilerden yapıyoruz, kıyafetlerimizi bitkilerden yapıyoruz, esas olarak bitkilerden besleniyoruz. Bitkiler olmadan hayvanlar hayatta kalamaz. |
| İngilizce ara (`pivot_en_text`) | We build our houses out of plants, we make clothing out of plants, we feed mainly on plants. Without plants, animals could not survive. |
| Pivot | Evlerimizi bitkilerden yapıyoruz, kıyafetlerimizi bitkilerden yapıyoruz, esas olarak bitkilerle besleniyoruz. |

Olumsuz son cümle (*Ohne Pflanzen könnten Tiere nicht überleben*) İngilizce ara metinde var (*Without plants, animals could not survive*). Türkçe son çeviride yok; 2. adımda düşmüş. Direct bu cümleyi olumsuzluğuyla birlikte koruyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.input.jsonl#L381) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl#L381) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L381) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_deu_Latn-tur_Latn.jsonl#L381)

### 5. `flores-devtest-0562` — FLORES DE→TR · içerik düşmesi (tarih)

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 42.4, pivot 22.2 (Δ -20.2).

| | Metin |
|---|---|
| Kaynak | Schließlich wurden die Holzräder durch Eisenräder ersetzt. 1767 wurden die ersten vollständig eisernen Schienen eingeführt. |
| Referans | Sonuç olarak, ağaçtan yapılmış tekerleklerin yerini demir tekerlekler aldı. 1767'de, tamamen demirden yapılma ilk raylar kullanıma sokuldu. |
| Direct | Sonunda ahşap tekerlekler demir tekerleklerle değiştirildi. 1767'de ilk tamamen demirli raylar kullanıldı. |
| İngilizce ara (`pivot_en_text`) | Finally, wooden wheels were replaced by iron wheels. In 1767, the first fully iron railways were introduced. |
| Pivot | Sonunda ahşap tekerlekler demir tekerleklerle değiştirildi. |

İkinci cümle (*1767'de ilk demir raylar*) İngilizce ara metinde tam. Türkçe son çeviride yok; tarih bilgisi 2. adımda kaybolmuş. Direct iki cümleyi de veriyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.input.jsonl#L562) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl#L562) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L562) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_deu_Latn-tur_Latn.jsonl#L562)

### 6. `flores-devtest-0817` — FLORES DE→TR · içerik düşmesi (sayı)

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 46.5, pivot 29.4 (Δ -17.1).

| | Metin |
|---|---|
| Kaynak | Man geht davon aus, dass die meisten Tickets für die Veranstaltung zwischen 2.500¥ und 130.000¥ kosten werden, ein durchschnittliches Ticket ungefähr 7.000¥. |
| Referans | Etkinlik biletlerinin büyük çoğunluğunun fiyatının 2.500 ila 130.000 ¥ arasında olması ve ortalama fiyatlarının yaklaşık 7.000 ¥ olması bekleniyor. |
| Direct | İbadet için en çok biletlerin fiyatının 2.500 ¥ ile 130.000 ¥ arasında olacağı tahmin ediliyor, ortalama bir bilet yaklaşık 7.000 ¥. |
| İngilizce ara (`pivot_en_text`) | It is estimated that most tickets for the event will cost between ¥2,500 and ¥130,000, an average ticket of about ¥7,000. |
| Pivot | Bu etkinliğe yapılan biletlerin çoğunun fiyatının ¥2,500 ile ¥130,000 arasında olacağı tahmin ediliyor. |

Ortalama bilet fiyatı (*about ¥7,000*) İngilizce ara metinde var, Türkçe son çeviride yok. Direct'te sayı korunuyor, ama direct *Veranstaltung* sözcüğünü *İbadet* diye yanlış çevirmiş. Pivot bu sözcükte daha doğru, sayıda eksik.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.input.jsonl#L817) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl#L817) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L817) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_deu_Latn-tur_Latn.jsonl#L817)

### 7. `flores-devtest-0626` — FLORES DE→TR · içerik düşmesi

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 47.0, pivot 36.0 (Δ -11.0).

| | Metin |
|---|---|
| Kaynak | Der Amazonas ist der zweitlängste und der wasserreichste Fluss der Erde. Er führt mehr als achtmal so wie Wasser wie der zweitgrößte Strom. |
| Referans | Amazon Nehri yeryüzündeki en uzun ikinci ve en büyük nehirdir. En büyük ikinci nehrin 8 mislinden daha fazla su taşımaktadır. |
| Direct | Amazon, yeryüzündeki en uzun ve en su dolu nehirdir. İkinci en büyük akım kadar 8 kat daha fazla su akıtır. |
| İngilizce ara (`pivot_en_text`) | The Amazon is the second-longest and most water-rich river on earth, carrying more than eight times the amount of water as the second-largest stream. |
| Pivot | Amazon, yeryüzündeki en uzun ve en su dolu ikinci nehirdir. |

İngilizce ara metin iki cümleyi tek cümlede birleştiriyor ama içeriği koruyor (*carrying more than eight times …*). Türkçe son çeviri "sekiz kat su" kısmını atmış. Direct bu kısmı veriyor; ancak direct de *zweitlängste* (en uzun ikinci) bilgisini kaybetmiş.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.input.jsonl#L626) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl#L626) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L626) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_deu_Latn-tur_Latn.jsonl#L626)

### 8. `flores-devtest-0353` — FLORES DE→TR · içerik düşmesi

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 51.7, pivot 25.0 (Δ -26.7).

| | Metin |
|---|---|
| Kaynak | Auch im alten Ägypten, Persien und China gab es Toiletten. In der römischen Kultur waren Toiletten manchmal Teil von öffentlichen Badehäusern, die Männer und Frauen in gemischter Gesellschaft besuchten. |
| Referans | Eski Mısır, İran ve Çin'de de tuvaletler vardı. Roma medeniyetinde tuvaletler bazen kadın ve erkeklerin karma bir şirkette bir arada olduğu hamamların bir parçasıydı. |
| Direct | Eski Mısır'da, Pers'de ve Çin'de de tuvaletler vardı. Roma kültüründe bazen tuvaletler karışık bir toplumda erkek ve kadınların ziyaret ettiği kamu banyolarının bir parçasıydı. |
| İngilizce ara (`pivot_en_text`) | In ancient Egypt, Persia, and China, toilets were also used. In Roman culture, toilets were sometimes part of public bathhouses visited by men and women in mixed society. |
| Pivot | Eski Mısır, Pers ve Çin'de de tuvaletler kullanılıyordu. |

Roma hamamlarıyla ilgili ikinci cümle İngilizce ara metinde tam, Türkçe son çeviride yok. Ayrıca *gab es* (vardı) İngilizcede *were used* (kullanılıyordu) olmuş; bu küçük kayma 1. adımda. Direct iki cümleyi de veriyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.input.jsonl#L353) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl#L353) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L353) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_deu_Latn-tur_Latn.jsonl#L353)

### 9. `flores-devtest-0782` — FLORES DE→TR · içerik düşmesi + olumsuzluk kaybı

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 42.6, pivot 27.8 (Δ -14.9).

| | Metin |
|---|---|
| Kaynak | "Für Australier ist die Idee des Kaffees ""Flat White"" fremd. Ein kleiner Schwarzer ist ""Espresso"", Cappuccino wird hoch mit Sahne (nicht mit Schaum) aufgefüllt und Tee wird ohne Milch serviert." |
| Referans | Avustralyalılar için 'düz beyaz' kahve düşüncesi yabancıdır. Bir kısa siyah 'espresso'dur, cappuccino yüksek krema ile (köpüklü değil) tepeleme olarak gelir ve çay sütsüz servis edilir. |
| Direct | "Avustralyalılar için "Flat White" kahvesinin fikri yabancıdır. Küçük bir siyah "Espresso", "Cappuccino" kremle (buharla değil) yüksek bir şekilde doldurulur ve çay süt olmadan servis edilir". |
| İngilizce ara (`pivot_en_text`) | "For Australians, the idea of 'flat white' coffee is foreign. A little black is 'espresso', cappuccino is filled high with cream (not foam) and tea is served without milk". |
| Pivot | "Avustralya'lılar için 'düz beyaz' kahve kavramı yabancıdır. |

İngilizce ara metin tam (espresso, *not foam*, *without milk*). Türkçe son çeviri yalnızca ilk cümleyi veriyor; *köpüklü değil* ve *sütsüz* bilgileri 2. adımda düşmüş. Direct hepsini veriyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.input.jsonl#L782) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl#L782) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L782) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_deu_Latn-tur_Latn.jsonl#L782)

### 10. `flores-devtest-0706` — FLORES DE→TR · sözcük kayması + olumsuz yan cümle kaybı

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **1. adım (kaynak → EN), 2. adımda devam**. Cümle chrF++: direct 53.6, pivot 39.8 (Δ -13.8).

| | Metin |
|---|---|
| Kaynak | Frauen sollten erkennen, dass kulturelle Unterschiede zu dem führen können, was sie als Übergriff betrachten würden, und dass es nicht ungewöhnlich ist, verfolgt, am Arm gepackt usw. zu werden. |
| Referans | Kadınlar, kültürel farklılıkların taciz olarak addedecekleri şeylerle sonuçlanabileceğini ve takip edilmelerinin, kollarından tutulmalarının vb. alışılmamış olmadığını fark etmelidir. |
| Direct | Kadınlar, kültürel farklılıkların saldırıya yol açabileceğini ve takip edilmeleri, kollarından alınmaları ve benzeri şeylerin alışılmadık olmadığını anlamalıdırlar. |
| İngilizce ara (`pivot_en_text`) | Women should realize that cultural differences can lead to what they would consider an assault, and that it is not uncommon to be persecuted, grabbed by the arm, etc. |
| Pivot | Kadınlar kültürel farklılıkların bir saldırıya yol açabileceğini ve zulüm görmeleri, kollarından tutulmaları, vb. |

İki ayrı kayma var. (1) *verfolgt* (takip edilmek) İngilizcede *persecuted* olmuş; Türkçeye *zulüm görmeleri* diye geçmiş. Bu kayma 1. adımda. (2) İngilizce ara metinde *it is not uncommon* var, ama Türkçe son çeviri "…vb." ile yarım kalıyor; "alışılmadık olmadığı" yüklemi 2. adımda düşmüş. Direct iki noktada da referansa yakın (*takip edilmeleri*, *alışılmadık olmadığını*).

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.input.jsonl#L706) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/deu_Latn-tur_Latn.ref.jsonl#L706) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L706) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_deu_Latn-tur_Latn.jsonl#L706)

### 11. `flores-devtest-0611` — FLORES TR→DE · içerik düşmesi

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **1. adım (kaynak → EN)**. Cümle chrF++: direct 51.0, pivot 18.0 (Δ -32.9).

| | Metin |
|---|---|
| Kaynak | Herkes toplumun bir parçası ve ulaşım sistemlerini kullanıyor. Neredeyse herkes ulaşım sistemlerinden şikayet ediyor. |
| Referans | Jeder nimmt an der Gesellschaft teil und benutzt Transportsysteme. Fast jeder beklagt sich über die Transportsysteme.x |
| Direct | Jeder ist ein Teil der Gesellschaft und nutzt die Verkehrssysteme. Fast jeder beschwert sich über die Verkehrssysteme. |
| İngilizce ara (`pivot_en_text`) | Everybody's part of the community and they're using the transportation system. |
| Pivot | Alle sind Teil der Gemeinschaft und nutzen das Verkehrssystem. |

İkinci cümle (*Neredeyse herkes ulaşım sistemlerinden şikayet ediyor*) İngilizce ara metinde yok; 1. adımda düşmüş. Almanca son çeviri bu yüzden onu içeremiyor. Direct iki cümleyi de veriyor. (Referansın sonundaki `.x` veride olduğu gibi duruyor.)

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/tur_Latn-deu_Latn.input.jsonl#L611) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/tur_Latn-deu_Latn.ref.jsonl#L611) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_tur_Latn-deu_Latn.jsonl#L611) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_tur_Latn-deu_Latn.jsonl#L611)

### 12. `flores-devtest-0085` — FLORES TR→DE · sayı / birim değişimi

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **2. adım (EN → hedef)**. Cümle chrF++: direct 34.8, pivot 22.3 (Δ -12.5).

| | Metin |
|---|---|
| Kaynak | Su 100 fit genişlikteki bir kesitten setin üzerine dökülüyor. |
| Referans | Auf einem 100 Fuß langen Teilabschnitt läuft Wasser über den Damm. |
| Direct | Das Wasser fließt aus einem 100 Fuß breiten Schnitt auf das Set. |
| İngilizce ara (`pivot_en_text`) | Water is pouring out of a 100-foot-wide incision onto the set. |
| Pivot | Wasser strömt aus einem 200 Meter breiten Schnitt auf das Set. |

İngilizce ara metinde sayı ve birim doğru: *100-foot-wide*. Almanca son çeviri *200 Meter breiten* olmuş; hem sayı hem birim 2. adımda değişmiş. Direct *100 Fuß* diyor. Bu listedeki en açık pivota özgü sayı hatası.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/tur_Latn-deu_Latn.input.jsonl#L85) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/tur_Latn-deu_Latn.ref.jsonl#L85) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_tur_Latn-deu_Latn.jsonl#L85) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_tur_Latn-deu_Latn.jsonl#L85)

### 13. `flores-devtest-0299` — FLORES TR→DE · kurum adı kayması

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **1. adım (kaynak → EN), 2. adımda çevrilmeden kalıyor**. Cümle chrF++: direct 55.0, pivot 43.0 (Δ -12.0).

| | Metin |
|---|---|
| Kaynak | Bu Martelly'nin dört yıl içindeki beşinci Geçici Seçim Konseyi olacak. |
| Referans | Es ist Martellys fünftes CEP innerhalb von vier Jahren. |
| Direct | Dies ist Martellys fünfter Vorläufiger Wahlkampf in vier Jahren. |
| İngilizce ara (`pivot_en_text`) | This will be Martelly's fifth Interim Board of Selectmen in four years. |
| Pivot | Dies wird Martellys fünfter Interim Board of Selectmen in vier Jahren sein. |

*Geçici Seçim Konseyi* (Haiti'nin geçici seçim konseyi; referansta *CEP*) İngilizcede *Interim Board of Selectmen* olmuş; bu, ABD'de bir belediye kurulunu çağrıştıran bir ad. Kayma 1. adımda başlıyor. 2. adım bu adı Almancaya çevirmeden İngilizce bırakıyor. Direct de yanlış (*Vorläufiger Wahlkampf*, "geçici seçim kampanyası"), ama hata başka türden. İki rota farklı biçimde ayrışıyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/tur_Latn-deu_Latn.input.jsonl#L299) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/flores/tur_Latn-deu_Latn.ref.jsonl#L299) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_tur_Latn-deu_Latn.jsonl#L299) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/flores_tur_Latn-deu_Latn.jsonl#L299)

### 14. `custom-0257` — custom TR→DE · sayı / aralık birleşmesi

**Aday – iki dilli doğrulama yapılmadı.** Hatanın başladığı adım: **1. adım (kaynak → EN)**. Cümle chrF++: direct 61.8, pivot 46.0 (Δ -15.7).

| | Metin |
|---|---|
| Kaynak | Muayeneler ve aşılar ücretsiz olup bir yaşına kadar daha sık (U1-U5) sonrasında ise her doğum gününde (U6-U9) yapılır. |
| Referans | Die Untersuchungen und Impfungen sind kostenlos und werden im ersten Lebensjahr häufiger angeboten (U1-U5) und dann immer zum Geburtstag (U6-U9). |
| Direct | Die Untersuchungen und Impfungen sind kostenlos und werden häufiger an jedem Geburtstag (U6-U9) nach einem Alter (U1-U5) durchgeführt. |
| İngilizce ara (`pivot_en_text`) | Tests and vaccinations are free and are done more often every birthday (U1-U9) after one year of age. |
| Pivot | Tests und Impfungen sind kostenlos und werden nach einem Jahr häufiger jeden Geburtstag (U1-U9) durchgeführt. |

Kaynakta iki ayrı muayene aralığı var: bir yaşına kadar (U1-U5) ve sonra her doğum günü (U6-U9). İngilizce ara metin bunları tek bir *U1-U9* aralığına birleştirmiş; Almanca pivot da bunu taşıyor. Direct'in cümle yapısı da bozuk, ama iki aralığı ayrı tutuyor.

Kaynak: [girdi](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/tur_Latn-deu_Latn.input.jsonl#L255) · [referans](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/data/frozen/custom/tur_Latn-deu_Latn.ref.jsonl#L255) · [direct](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/custom_tur_Latn-deu_Latn.jsonl#L255) · [pivot](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/pivot/custom_tur_Latn-deu_Latn.jsonl#L255)

## Kısıtlar

- **Doğrulama yok:** Yorumlar tek kişinin (Kişi 4) okumasına dayanıyor. Hiçbiri iki dilli bir değerlendiriciyle doğrulanmadı.
- **Sezgisel bayraklar:** Olumsuzluk, sayı ve zamir bayrakları basit düzenli ifadelerle çalışıyor; hem kaçırabilir hem yanlış alarm verebilir. Okunan örneklerde `pronoun` bayrağının hepsi yanlış alarmdı.
- **Adım tespiti:** Hatanın hangi adımda başladığı, yalnızca İngilizce ara metne bakılarak belirlendi. Ara metin doğruysa hata 2. adıma yazıldı.
- **`mt/diagnose.py`:** Bu araç resmî çıktılarda işe yaramadı. 21 satırı "hayır" diye işaretledi; dil tahmini olarak hepsi yanlış alarmdı (yalnızca `flores-devtest-0299`'da son çeviride çevrilmemiş bir İngilizce ad var, bkz. örnek 13). "Belirsiz" oranı da yüksekti (ayrıntı [`token_siniri.md`](token_siniri.md) "Kısıtlar"). Bu yüzden adım tespiti için kullanılmadı.
- **Kapsam:** Liste temsilî değil, örnek göstermek için seçildi. Örneklerden hata oranı çıkarılmamalı.

## Yeniden üretme

```bash
git fetch origin kisi1-runs            # 5b8eadc yerelde olmalı
pip install sacrebleu==2.6.0
python reports/kisi4/select_candidates.py --rev 5b8eadc --out reports/kisi4/pivot_aday_listesi.csv
```

Betik dosyaları çalışma ağacından değil, `git show 5b8eadc:<yol>` ile commit'ten okur. Bu yüzden `kisi1-runs` dalına geçmek gerekmez.
