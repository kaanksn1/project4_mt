# Özel set — lisans, kullanım ve iki dilli kontrol notu

Hazırlayan: Kişi 2 (Samet). Kaynak bilgileri belgelerin künyelerinden (Impressum) alındı, 12 Aralık 2026.
Sayılar son temizlikten (`cleaning_report.md`) sonraki 264 çiftlik sürüme aittir: `drk-fair1` 109, `drk-fair2` 80, `muenster-gesundheit` 75.

## Kaynakların lisans ve kullanım durumu

| doc_id | Belge | Yayıncı | Baskı | Asıl dil | Lisans / kullanım |
|---|---|---|---|---|---|
| `drk-fair1` | Fair für alle 1: Kindergeld, Kinderzuschlag, Bildung und Teilhabe, Wohngeld | DRK Kreisverband Euskirchen e.V. (Team Migration / Integration) | Stand Dezember 2025 (ilk yayın Aralık 2023, gözden geçirilmiş baskı Aralık 2025) | Almanca | **CC BY-SA 3.0 DE** (künyede açıkça belirtilmiş) |
| `drk-fair2` | Fair für alle 2: Mindestlohn und Schwarzarbeit | DRK Kreisverband Euskirchen e.V. (Team Migration / Integration) | Stand Dezember 2025 (ilk yayın Aralık 2024, gözden geçirilmiş baskı Aralık 2025) | Almanca | **CC BY-SA 3.0 DE** (künyede açıkça belirtilmiş) |
| `muenster-gesundheit` | Gesundheitswegweiser für geflüchtete Menschen (deutsch-türkisch) | Stadt Münster, Gesundheits- und Veterinäramt | Stand Januar 2021 | Almanca (Türkçe metin "çevrilen dil" olarak işaretli; çeviri: acj SPRACHLOS GmbH) | **Açık lisans yok.** Künyede telif, çoğaltma veya yeniden kullanım ifadesi bulunmuyor; telif hakları yayıncıda kabul edilir. |

Lisans metni: https://creativecommons.org/licenses/by-sa/3.0/de/

## Kullanım kararı

- **DRK belgeleri (189 çift: Fair 1 109, Fair 2 80):** CC BY-SA 3.0 DE, atıf ve aynı lisansla paylaşım şartıyla yeniden kullanıma izin veriyor. Proje içinde kullanım ve türetilmiş paralel cümlelerin paylaşımı bu şartlarla uyumlu; paylaşılırsa kaynak (DRK KV Euskirchen, "Fair für alle") belirtilir ve aynı lisans korunur.
- **Münster belgesi (75 çift):** Projedeki kullanım amacı ders içi değerlendirmedir. GitHub deposu şu an herkese açık. Belgeden türetilen çiftlerin açık dağıtım izni doğrulanmadı.
- **Familienkasse belgeleri:** Sete dahil değil. Almanca ve Türkçe sürümler farklı baskı (DE 2026, 50 sayfa; TR daha eski baskı, 25 sayfa; tutarlar farklı) olduğu için çıkarıldı.
- **Handbook Germany:** Lisans durumu netleşmediği için kullanılmadı.
- FLORES+ (CC BY-SA 4.0) ayrı olarak `data/frozen/flores/README.md` içinde belgelendi.

## İki dilli hizalama kontrolü

Bağımsız iki dilli değerlendirici, 264 çiftlik son sürümden belge büyüklüklerine göre seçilen 20 çifti (8/6/6) inceledi. Sonuçlar [değerlendirme kaydından](../../../eval/reports/human/alignment_result.md) alınmıştır.

| Sonuç | Çift |
|---|---|
| Evet | 15 |
| Kısmen | 5 |
| Hayır | 0 |
| **Tam anlam eşleşmesi (Evet / 20)** | **%75** |

Kişi 1'in [ek formu](../../../runs/eval/all/Proje_4_Ozel_Set_Hizalama_Kontrolu_264.csv) ayrıca hazırlandı. Değerlendiriciye yalnızca yukarıdaki sonuçların ait olduğu örneklem gönderildi. `custom-0033` ek formda yer alıyor. Bu çiftte Almanca cümle bildirim, Türkçe karşılığı koşul kipinde. Nihai rapor bu durumu Kişi 2'nin gözlemi olarak kaydediyor.

Not: Bu bir örneklem kontrolüdür; setin tamamı için hata oranı tahmini değildir.
