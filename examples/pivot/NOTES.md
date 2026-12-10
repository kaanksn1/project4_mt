# Pivot rota örnek koşuları

Bunlar resmî koşu değil; kodun uçtan uca çalıştığını göstermek için yapıldı.
Cümleler uydurmadır, dondurulmuş test setinden alınmadı.

> **Dil:** Almanca–Türkçe (PR #4, #5 ve #6'daki veri ve komutlar). **Resmî yön kaydı yok:**
> Veri iki yönde de hazırlanmış. Bu yüzden örnek koşu iki yönde yapıldı.

## Koşular

| Yön | Girdi | Çıktı | Koşu kaydı | Dil teşhisi |
|---|---|---|---|---|
| tur_Latn → eng_Latn → deu_Latn | `examples/pivot/input.jsonl` | `example_tur_deu.jsonl` | `example_tur_deu.run.json` | `example_tur_deu.diagnose.md` |
| deu_Latn → eng_Latn → tur_Latn | `examples/direct/input_deu.jsonl` (Kişi 3'ün direct girdisi) | `example_deu_tur.jsonl` | `example_deu_tur.run.json` | `example_deu_tur.diagnose.md` |

Türkçe girdi Kişi 3'ün `examples/direct/input_tur.jsonl` dosyasıyla aynı 5 cümle. Almanca girdi
doğrudan onun dosyasından okundu. Böylece iki rota aynı girdilerde yan yana karşılaştırılabiliyor.

Koşu bilgileri (iki kayıtta da aynı):
- **Kod:** Ortak NLLB çağrısı Kişi 3'ün `mt/nllb.py` dosyası (PR #6). Koşu `c8890d2` commit'inden, temiz çalışma ağacıyla yapıldı (`git_dirty: false`).
- **Model:** `facebook/nllb-200-distilled-600M`, revision `f8d333a0…`, `pytorch_model.bin` (sha256 `c266c2cf…`). Tokenizer dosyalarının sha256'ları kayıtta.
- **Ayarlar:** `num_beams` 4, `max_new_tokens` 256, `do_sample` false, `batch_size` 8, seed 42.
- **Ortam:** `cuda:0` (Windows 10, RTX 5070 Ti, torch 2.11.0+cu128).
- **Kesilme ve boş çıktı:** İki adımda da `max_new_tokens` sınırına takılan çıktı yok. Boş çıktı yok.
- **`tur_Latn → deu_Latn` çıktısı:** sha256 `0118ef80…`. Geçici `mt/nllb.py` ile yapılan önceki koşularla aynı.

Direct çıktıları Kişi 3'ün `examples/direct/` koşularından alındı; o koşular macOS'ta CPU üzerinde yapıldı. İki rota farklı cihazlarda çalıştı.
Kişi 4'ün daha önce GPU'da yaptığı tek `tur_Latn → deu_Latn` direct tanı denemesi, Kişi 3'ün direct çıktısıyla 5 satırda da aynıydı.

## Komutlar

```bash
python -m mt.pivot --config configs/nllb.yaml --input examples/pivot/input.jsonl \
    --output runs/pivot/example_tur_deu.jsonl --src tur_Latn --tgt deu_Latn
python -m mt.pivot --config configs/nllb.yaml --input examples/direct/input_deu.jsonl \
    --output runs/pivot/example_deu_tur.jsonl --src deu_Latn --tgt tur_Latn
python -m mt.diagnose --pivot-output runs/pivot/example_deu_tur.jsonl --tgt tur_Latn \
    --input examples/direct/input_deu.jsonl --report runs/pivot/example_deu_tur.diagnose.md
```

## deu_Latn → tur_Latn

| example_id | Kaynak | İngilizce ara (`pivot_en_text`) | Pivot son | Direct (Kişi 3) |
|---|---|---|---|---|
| ornek-de-001 | Der Bus hält heute nicht am Campus. | The bus doesn't stop on campus today. | Otobüs bugün kampüste durmaz. | Bugün otobüs kampüste durmayacak. |
| ornek-de-002 | Bitte bringen Sie Ihren Personalausweis mit. | Please bring your ID card. | Lütfen kimliğinizi getirin. | Lütfen kimlik belgenizi getirin. |
| ornek-de-003 | Der Antrag auf Kindergeld muss schriftlich gestellt werden. | The child allowance application must be made in writing. | Çocuk ödemesi başvuru yazılı olarak yapılmalıdır. | Çocuk ödemesi için başvuru yazılı olarak yapılmalıdır. |
| ornek-de-004 | Die Beratung ist kostenlos und vertraulich. | The consultation is free and confidential. | Görüşme ücretsizdir ve gizlidir. | Danışmanlık ücretsizdir ve gizlidir. |
| ornek-de-005 | Das Bürgeramt bleibt am Freitag geschlossen. | The mayor's office will be closed on Friday. | Belediye başkanlığı Cuma günü kapalı olacak. | Belediye Ofisi Cuma günü kapalı kalacak. |

## tur_Latn → deu_Latn

| example_id | Kaynak | İngilizce ara (`pivot_en_text`) | Pivot son | Direct (Kişi 3) |
|---|---|---|---|---|
| ornek-001 | Servis bugün kampüse uğramayacak. | The service won't be coming to campus today. | Der Dienst kommt heute nicht auf den Campus. | Der Service kommt heute nicht zum Campus. |
| ornek-002 | Kütüphane yarın sabah dokuzda açılıyor. | The library opens at nine in the morning tomorrow. | Die Bibliothek öffnet morgen um neun Uhr morgens. | Die Bibliothek öffnet sich morgen um neun Uhr. |
| ornek-003 | Sınav tarihi henüz kesinleşmedi. | The date of the exam has not yet been determined. | Das Datum der Prüfung ist noch nicht festgelegt. | Das Prüfungsdatum ist noch nicht festgestellt. |
| ornek-004 | Lütfen kimlik kartınızı yanınızda getirin. | Please bring your ID card with you. | Bitte bringen Sie Ihre Ausweiskarte mit. | Bitte bringen Sie Ihre Ausweiskarte mit. |
| ornek-005 | Yemekhane hafta sonu kapalı olacak. | The restaurant will be closed for the weekend. | Das Restaurant ist für das Wochenende geschlossen. | Das Restaurant wird am Wochenende geschlossen sein. |

## Gözlemler

Bu gözlemler Kişi 4'ün (Claude ile) okumasıdır. **İki dilli doğrulama yapılmadı**
(TODO, Kişi 5). Her yön için tek bir koşuya dayanıyor.

**Pivota özgü, yani yalnızca pivot çıktısında görülen farklar:**
- **ornek-de-005, Bürgeramt:** İngilizce arada `The mayor's office` oldu, pivotun Türkçesi de `Belediye başkanlığı`. Direct ise `Belediye Ofisi` diyor. Anlam kayması 1. adımda başlıyor: ara metin zaten "belediye başkanlığı" anlamında.
- **ornek-de-003, ek düşmesi:** Pivotun Türkçesi `Çocuk ödemesi başvuru …`. İngilizce ara metin (`The child allowance application …`) tamlama yapısında; direct'te bulunan `için` pivotta yok. Fark 2. adımın çıktısında görülüyor.
- **ornek-005, gelecek zaman kaybı:** İngilizce arada gelecek zaman var (`will be closed`), pivotun Almancası şimdiki zamanda (`ist … geschlossen`). Direct `wird … geschlossen sein` diyor. Kayıp 2. adımda.
- **ornek-de-001, zaman farkı:** Pivot `durmaz` (geniş zaman), direct `durmayacak` (gelecek zaman). İngilizce ara metin şimdiki/geniş zamanda (`doesn't stop`). Kaynaktaki `hält heute nicht` için hangisinin daha uygun olduğu iki dilli değerlendiriciye bırakıldı.

**Her iki rotada da görülen sözcük seçimleri:** Bunlar pivota özgü değil; iki dilli doğrulama yapılmadı.
- `Kindergeld` → `Çocuk ödemesi`.
- `Servis` → `Dienst` / `Service`.
- `Yemekhane` → `Restaurant`.

**Olumsuzluk:** Bütün olumsuz cümlelerde iki rotada da korundu.
- ornek-001: `won't be coming` → `kommt … nicht`.
- ornek-003: `has not yet been determined` → `ist noch nicht festgelegt`.
- ornek-de-001: `doesn't stop` → `durmaz`.

**Dil teşhisinin sınırı:** `mt.diagnose`, yukarıdaki anlam, ek ve zaman farklarını yakalamaz; yalnızca yanlış dil veya yanlış yazı sistemini yakalar.
- "Belirsiz" sonuçları: `deu→tur` yönünde ornek-de-002 (ara ve son metin) ve ornek-de-005 (son metin); `tur→deu` yönünde ornek-002.
- Nedeni: Metinler kısa olduğu ya da sezgisel sözcük listesine yeterince takılmadığı için karar verilemedi. Bu yöntemin sınırıdır, yanlış alarm değildir.
