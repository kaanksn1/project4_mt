# Kişi 4 — Sunum için slayt metni (pivot rotası)

> **Örnekler aday niteliğinde.** İki dilli doğrulama yapılmadı. Kaynak: [`pivot_hata_adaylari.md`](pivot_hata_adaylari.md) (resmî koşular, `kisi1-runs@5b8eadc`). Slayttaki skorlar Kişi 1'in `runs/eval/all/scores.md` dosyasından alındı; burada yeniden hesaplanmadı.

---

## Slayt 1 — Pivot rotası nasıl çalışıyor?

**Başlık:** İngilizce üzerinden çeviri: iki adım, tek model

```
Almanca / Türkçe kaynak ──(adım 1)──▶ İngilizce ara metin ──(adım 2)──▶ Türkçe / Almanca çıktı
        NLLB-200 600M, src = deu/tur          pivot_en_text           NLLB-200 600M, tgt = tur/deu
```

- Direct rotayla **aynı model, aynı revision ve aynı decoding** kullanılıyor: 4 beam, `max_new_tokens` 256. Tek fark, çevirinin iki çağrıda yapılması.
- Adım 2'nin girdisi adım 1'in çıktısı; arada yalnızca boşluk kırpılıyor.
- İngilizce ara metin her satırda `pivot_en_text` alanına kaydediliyor. Böylece bir hatanın **hangi adımda başladığı** görülebiliyor:
  - ara metin yanlışsa hata adım 1'de başlamış;
  - ara metin doğru, son çeviri yanlışsa hata adım 2'de başlamış.
- **Resmî sonuç (chrF++, direct → pivot):**

  | Set | DE→TR | TR→DE |
  |---|---|---|
  | FLORES | 46.3 → 47.0 | 48.0 → 50.0 |
  | Kamu bilgilendirme seti | 41.6 → 43.1 | 49.5 → 48.2 |

*Konuşmacı notu:* Pivot toplamda çoğu sette biraz önde. Ancak İngilizce ara adım bazı bilgileri kaybettiriyor; bir sonraki slayttaki örnekler bunu gösteriyor. FLORES cümleleri İngilizce asıllı olduğu için pivota avantaj sağlayabilir; bu Kişi 5'in raporunda bir kısıt olarak geçiyor.

---

## Slayt 2 — Pivot hatası nerede başlıyor? Üç örnek

| | Kaynak | İngilizce ara (adım 1) | Pivot çıktı (adım 2) | Direct | Hata nerede |
|---|---|---|---|---|---|
| **1** `custom-0227` DE→TR | … stellt ggf. einen **„Befreiungsausweis“** aus. | … issue a **discharge card**. | … bir **boşaltma kartı** verecektir. | (tekrar döngüsü: *eçim kartı* ×27) | **Adım 1:** *muafiyet belgesi*, İngilizcede *taburcu kartına* dönüşüyor |
| **2** `flores-devtest-0085` TR→DE | Su **100 fit** genişlikteki bir kesitten … | … a **100-foot-wide** incision … | … einem **200 Meter** breiten Schnitt … | … einem **100 Fuß** breiten Schnitt … | **Adım 2:** ara metin doğru; Almancada sayı ve birim değişiyor |
| **3** `flores-devtest-0381` DE→TR | … **Ohne Pflanzen könnten Tiere nicht überleben.** | … **Without plants, animals could not survive.** | *(bu cümle yok)* | … Bitkiler olmadan hayvanlar hayatta kalamaz. | **Adım 2:** olumsuz cümle İngilizcede var, Türkçede düşüyor |

- **Bulunan örüntü:** FLORES DE→TR'de pivot çıktısı 29 satırda direct'e göre belirgin kısa; ters durum yalnızca 5 satırda. Bu 29 satırın 25'inde İngilizce ara metin tam, yani içerik **EN→TR adımında** düşüyor.
- **İki rotanın ortak sorunu:** Tekrar döngüleri iki rotada da var. Kesilme kaydı (`truncated`) yalnızca 256 token sınırına takılanları yakalıyor. Pivotun `flores-devtest-0469` döngüsü 214 token'da kendiliğinden durduğu için bu kayıtta görünmüyor (Kişi 3, PR #11).

*Konuşmacı notu:* Bu örnekler tek kişinin okumasıyla seçildi; iki dilli bir değerlendiricinin doğrulaması bekleniyor. Tam liste (14 aday) ve seçim yöntemi `reports/kisi4/pivot_hata_adaylari.md` içinde.
