# Direct rota örnek koşusu

Resmî koşu değildir. Kodun uçtan uca çalıştığını göstermek için hazırlandı.
Girdiler uydurma cümlelerdir, dondurulmuş test setinden alınmadı.
`input_tur.jsonl`, pivot örneğiyle (`examples/pivot/input.jsonl`, PR #2) aynı 5 cümledir.
Böylece iki rota aynı girdide yan yana görülebilir.

Ortam: macOS, CPU, Python 3.14.2, torch 2.15.0, transformers 5.27.0.
Model `facebook/nllb-200-distilled-600M` @ `f8d333a0`. Ayarlar `configs/nllb.yaml` dosyasında: 4 beam, örnekleme yok.

```bash
python -m mt.direct --config configs/nllb.yaml --input examples/direct/input_deu.jsonl \
    --output examples/direct/example_deu_tur.jsonl --src deu_Latn --tgt tur_Latn
python -m mt.direct --config configs/nllb.yaml --input examples/direct/input_tur.jsonl \
    --output examples/direct/example_tur_deu.jsonl --src tur_Latn --tgt deu_Latn
```

Koşu kayıtları `*.run.json` dosyalarındadır. Her yön 5 kayıttan oluşur ve tek `translate` çağrısıyla çevrildi.
Boş çıktı ve sınıra takılan çıktı yok.

## Gözlemler

Bu gözlemler iki dilli bir kişi tarafından doğrulanmadı.

- `Kindergeld` → "Çocuk ödemesi". Resmî Türkçe metinlerde terim "çocuk parası" olarak geçiyor. Bu bir terim seçimi hatası.
- `Bürgeramt` → "Belediye Ofisi". Kurum adı genel bir ifadeyle karşılanmış.
- `servis` → "Service", `yemekhane` → "Restaurant". Pivot örneğinde de aynı sözcük seçimi hataları görülüyor, yani bunlar pivota özgü değil.
- "Yemekhane hafta sonu kapalı olacak." → "… wird am Wochenende geschlossen sein". Direct rotada gelecek zaman korunmuş. Pivot örneğinde bu zaman ikinci adımda kayboluyor (bkz. PR #2 notu).
