# Pivot dil teşhisi (sezgisel)

- Ara dil: `eng_Latn`, hedef: `tur_Latn`, kayıt: 5
- Yöntem: yazı sistemi + sık sözcük oranı. Sınırlar için `mt/diagnose.py` başlığına bakın.

| example_id | ara tahmin | adım 1 uygun | son tahmin | adım 2 uygun | sonuç | not |
|---|---|---|---|---|---|---|
| ornek-de-001 | eng_Latn | evet | tur_Latn | evet | sorun görülmedi | — |
| ornek-de-002 | Latn? | belirsiz | Latn? | belirsiz | belirsiz — elle bakılmalı | — |
| ornek-de-003 | eng_Latn | evet | tur_Latn | evet | sorun görülmedi | — |
| ornek-de-004 | eng_Latn | evet | tur_Latn | evet | sorun görülmedi | — |
| ornek-de-005 | eng_Latn | evet | Latn? | belirsiz | belirsiz — elle bakılmalı | — |

## Özet

- belirsiz — elle bakılmalı: 2
- sorun görülmedi: 3
