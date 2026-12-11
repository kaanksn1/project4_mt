# Kişi 4 — Token sınırı vakaları: pivot tarafı

> **Durum:** Bu not yalnızca okuma ve analizden oluşur. Resmî çıktılar değiştirilmedi, yeniden koşu yapılmadı, skorlar yeniden hesaplanmadı. Örnekleri iki dilli bir değerlendirici doğrulamadı.

- **Kaynak:** `kisi1-runs` dalı, commit [`5b8eadc`](https://github.com/kaanksn1/project4_mt/commit/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97) (Serdar Kaan, Kişi 1, `kaanksn1`). Koşular `main` `c4ca248` kodundan, 4 beam ve **`max_new_tokens` 256** ile yapıldı.
- **Kişi 3'ün analizi:** Bu iki vakanın tekrar döngüsü olduğunu ve `truncated` listesinin bazı döngüleri kaçırdığını Kişi 3 açık [PR #11](https://github.com/kaanksn1/project4_mt/pull/11)'de (`analysis/kisi3/README.md`) zaten gösterdi. Döngü sayıları, skor duyarlılığı ve `no_repeat_ngram_size` neden eklenmedi soruları için oraya bakın.
- **Bu notun kapsamı:** Aynı vakaların **pivot tarafı** ve pivot kaydına özgü kısıtlar.

## Token sınırına takılan iki çıktı

Koşu kayıtlarındaki `truncated` alanları:

- **Direct:** Sınıra takılan iki çıktı var, ikisi de DE→TR.
  - `flores_deu_Latn-tur_Latn.run.json`: `["flores-devtest-0469"]`
  - `custom_deu_Latn-tur_Latn.run.json`: `["custom-0224"]`
- **Pivot:** Dört kayıtta da `step1_to_eng` ve `step2_to_tgt` boş. Pivotta sınıra takılan çıktı yok.

| Koşu | Kimlik | Rota | Adım | Kaynak | Çıktı (kayıtlı metin) | Metin token'ı* |
|---|---|---|---|---:|---|---:|
| [FLORES DE→TR](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/flores_deu_Latn-tur_Latn.jsonl#L469) | `flores-devtest-0469` | direct | tek çağrı (DE → TR) | 55 tok | "Yukarı yukarı yukarı …": *yukarı* 74 kez üst üste, ardından başka sözcük tekrarları; "… doğru doğru doğru" ile sınırda kesiliyor | 255 |
| [custom DE→TR](https://github.com/kaanksn1/project4_mt/blob/5b8eadc4ec304ccc868e3f5f933c5e84a0fd5d97/runs/direct/custom_deu_Latn-tur_Latn.jsonl#L222) | `custom-0224` | direct | tek çağrı (DE → TR) | 78 tok | "Doktorunuzdan bir ilaç reçetesini veya ilaç ya da yardımcı ilaç reçetesini bir hastaneye yatırmanızı isteyebilirsiniz İSAK İSAK …": *İSAK* 74 kez, sınırda kesiliyor | 249 |

\* **Sayım yöntemi:**
- Token sayısı, kayıtlı çıktı metninin NLLB tokenizer'ıyla (revision `f8d333a0…`) yeniden tokenize edilmesiyle bulundu. Dil etiketi ve `</s>` sayılmadı.
- Koşu kayıtları üretilen token id'lerini saklamadığı için bu sayı **yaklaşıktır**. Üretim sırasında hedef dil etiketi de 256'lık bütçeden bir token kullanır. Çözülüp yeniden tokenize edilen metin de aynı uzunluğu vermeyebilir; `custom-0224`'teki 249 bu yüzden 256'nın altında kalıyor.
- Komut: `python reports/kisi4/token_counts.py --rev 5b8eadc` ([`token_counts.py`](token_counts.py)).
  - Gerekenler: `pip install transformers==5.27.0 "huggingface_hub>=1.0" sentencepiece==0.2.3` (sürümler `requirements.txt`'teki gibi; torch gerekmez) ve `git fetch origin kisi1-runs`.
  - İlk çalıştırmada tokenizer dosyaları (yalnızca `*.json` ve `*.model`) Hugging Face'ten indirilir. Önbellekte varsa `HF_HUB_OFFLINE=1` ile ağsız çalışır.

## Aynı kimliklerin pivot tarafı

| Kimlik | İngilizce ara (adım 1) | Pivot son (adım 2) | `truncated`'da mı |
|---|---|---|---|
| `flores-devtest-0469` | 41 tok, doğru: *"Upwards means you should start at the top and push the bow. Downwards means you should start at the frog (that's where your hand holds the bow) and pull the bow."* | ≈214 tok: *yukarı* 62 kez üst üste, sonra "… çekmek gerekir." ile kendiliğinden bitiyor | **hayır** |
| `custom-0224` | 50 tok, kaynağın iki parçasını da taşıyor: reçete ve sevk listesi, pembe reçete cümlesi | 17 tok, yalnızca *"Doktorunuzdan ilaçlar veya tıbbi malzemeler için reçete alabilirsiniz."* | hayır (döngü yok) |

- **`flores-devtest-0469`: pivot 2. adımda (EN → TR) döngüye girdi.**
  - İngilizce ara metin doğru, yani döngü Türkçe üretimde başlıyor.
  - Model 256 sınırından önce EOS üretip durduğu için bu çıktı **`truncated` listesine girmedi**. Kayıtlı metin yeniden tokenize edilince yaklaşık 214 token çıkıyor; üretilen token sayısı kayıtta yok.
  - Bu, **kesilme tespitinin tekrar döngülerini yakalamadığını** gösteriyor. `truncated` yalnızca 256 sınırına EOS'suz varan çıktıları sayar; sınırdan önce biten bir döngü orada görünmez.
  - Kişi 3 aynı sonuca vardı: 4 döngüden yalnızca 2'si `truncated`'da (PR #11, §2).
- **`custom-0224`: pivotta içerik 2. adımda düştü.**
  - İngilizce ara metin sevk ("admission to the hospital") ve pembe reçete cümlesini içeriyor; Türkçe son çeviri yalnızca ilk parçayı veriyor.
  - Bu bir döngü ya da sınır sorunu değil, **eksik çeviri**. Ne `truncated` ne de tekrar denetimi bunu yakalar.
  - FLORES DE→TR'de aynı türden 2. adım içerik düşmeleri de var (bkz. [`pivot_hata_adaylari.md`](pivot_hata_adaylari.md) "Bulunan örüntü").
- **`custom-0227`:**
  - Bu çıktı sınıra takılmadı, `truncated`'da yok. Ancak Kişi 3'ün bulduğu üçüncü direct döngüsü burada: *eçim kartı* 27 kez, 147 tok.
  - Pivotta döngü yok (25 tok). Fakat *Befreiungsausweis* 1. adımda *discharge card* oluyor ve Türkçeye *boşaltma kartı* olarak geçiyor.

## Rapor için özet (2–3 cümle)

Resmî koşularda `max_new_tokens` = 256 sınırına takılan iki çıktı var: `flores-devtest-0469` ve `custom-0224`. İkisi de direct rotanın DE→TR çıktısı ve ikisi de uzun bir çevirinin kesilmesi değil, tekrar döngüsü (*yukarı* ×74, *İSAK* ×74). Pivotta sınıra takılan çıktı yok; ancak `flores-devtest-0469`'da pivot da İngilizce→Türkçe adımında döngüye girdi ve sınırdan önce (yeniden tokenize edilince yaklaşık 214 token) kendiliğinden durduğu için `truncated` listesine girmedi, yani kesilme kaydı döngüleri tek başına yakalamıyor. `custom-0224`'te ise pivot döngüye girmedi ama İngilizce ara metinde bulunan içeriğin bir kısmını Türkçe adımda düşürdü.

## Kısıtlar (kayıt ve araçlar)

### Pivot koşu kaydında çağrı sayısı alanı yok

- **Eksik olan:** Direct kaydında `translate_calls` alanı var, pivot kaydında karşılığı yok.
- **Şu an iki çağrının kanıtı:** Koddaki sıra ([`mt/pivot.py` `run_pivot`](https://github.com/kaanksn1/project4_mt/blob/c4ca248d54da73af73146a59f4471b724669d2b0/mt/pivot.py#L144-L162)), `test_two_calls_in_order_with_same_model` testi ve gerçek model duman testi.
  - Bunlara ek olarak, koşu kaydındaki `pivot_lang: eng_Latn` alanı ile adım adım `truncated` alanı (`step1_to_eng` / `step2_to_tgt`) da iki adımlı yapıyı gösteriyor.
- **Neden düzeltilmedi:** Resmî koşular bittiği için kod değiştirilmedi.
- **İleride:** Bir alan eklenirse, örneğin `translate_calls: {"step1_to_eng": 1, "step2_to_tgt": 1}`, yeni koşularda bu kanıt kayda da girer.

### `mt/diagnose.py` resmî çıktılarda işe yaramadı

Araç dört pivot koşusunun hepsinde çalıştırıldı (`python -m mt.diagnose --pivot-output … --tgt … --input …`):

| Koşu | n | belirsiz | "hayır": hata 1. adımda | "hayır": hata 2. adımda | sorun görülmedi |
|---|---:|---:|---:|---:|---:|
| FLORES DE→TR | 1012 | 572 | 0 | 5 | 435 |
| FLORES TR→DE | 1012 | 136 | 0 | 10 | 866 |
| custom DE→TR | 264 | 164 | 4 | 0 | 96 |
| custom TR→DE | 264 | 48 | 2 | 0 | 214 |

FLORES TR→DE'deki 10 satırın birinde (`flores-devtest-0604`) ara metin de "belirsiz" çıktı.

- **21 "hayır" satırının hepsi elle okundu. Dil tahmini olarak 21'i de yanlış alarm;** son çeviri ve ara metin doğru dilde.
  - Tek kısmi istisna `flores-devtest-0299`: Almanca son çeviride çevrilmemiş bir İngilizce ad (*Interim Board of Selectmen*) duruyor. Cümle Almanca, ama bu ad 1. adımda yanlış çevrilip 2. adımda olduğu gibi bırakıldı. Bu satır [`pivot_hata_adaylari.md`](pivot_hata_adaylari.md) içinde 13. aday. Yanlış alarmın nedenleri:
  - Almanca son çevirilerde *in / die / er* gibi sözcükler Felemenkçe sayılıyor.
  - Kısa İngilizce ara metinlerde *a / as* gibi sözcükler Portekizce sayılıyor.
- **"Belirsiz" oranı yüksek.** En yüksek FLORES DE→TR'de: 572 / 1012. Türkçe sık sözcük listesi bu iş için zayıf.
- **Sonuç:** Resmî çıktılarda araç yanlış dilde bir çıktı bulmadı; `flores-devtest-0299`'daki çevrilmemiş ad dışında işaretlediği satırlarda dil sorunu yok. Elle yapılan okumada da yanlış dilde bir çıktı görülmedi. Araç bu ölçekte adım tespiti için kullanılamıyor.
- **Neden düzeltilmedi:** İstenmediği için araç şimdi düzeltilmedi. İyileştirme olarak Türkçe sözcük listesinin genişletilmesi ya da gerçek bir dil tanıma modeli düşünülebilir. Bunlar ölçülmedi.
- **Ne yapıldı:** Adım tespiti [`pivot_hata_adaylari.md`](pivot_hata_adaylari.md) içinde İngilizce ara metne bakılarak elle yapıldı.
