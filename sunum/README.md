# Sunum (Kişi 5)

`proje4_sunum.pptx` üreteçten (`build_deck.js`) çıkar; elle düzenlemek yerine üreteci değiştirin, yoksa veriler gelince yeniden üretimde değişiklik kaybolur.

```bash
npm install pptxgenjs   # bir kez, herhangi bir klasörde
NODE_PATH=<o klasörün node_modules yolu> node sunum/build_deck.js
```

- Sunum İngilizce, 2 dakika, 5 slayt: soru ve kurulum, değerlendirme, otomatik skorlar, hakem + insan (κ), hata örneği + sonuç. Ayrıntı ve sınırlar konuşma notlarında ve `eval/reports/report.md` içinde.
- `sunum/data.json` yoksa sonuç alanları "Sonuç bekleniyor" kutusu olarak çizilir.
- Veriler gelince `data.json` değerlendirme raporlarından üretilir ve aynı komut slaytları doldurur.
- Renk kodu her slaytta aynı: petrol = direct, turuncu = pivot.
