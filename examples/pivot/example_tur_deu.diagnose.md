# Pivot dil teşhisi (sezgisel)

- Ara dil: `eng_Latn`, hedef: `deu_Latn`, kayıt: 5
- Yöntem: yazı sistemi + sık sözcük oranı. Sınırlar için `mt/diagnose.py` başlığına bakın.

| example_id | ara tahmin | adım 1 uygun | son tahmin | adım 2 uygun | sonuç | not |
|---|---|---|---|---|---|---|
| ornek-001 | eng_Latn | evet | deu_Latn | evet | sorun görülmedi | — |
| ornek-002 | eng_Latn | evet | Latn? | belirsiz | belirsiz — elle bakılmalı | — |
| ornek-003 | eng_Latn | evet | deu_Latn | evet | sorun görülmedi | — |
| ornek-004 | eng_Latn | evet | deu_Latn | evet | sorun görülmedi | — |
| ornek-005 | eng_Latn | evet | deu_Latn | evet | sorun görülmedi | — |

## Özet

- belirsiz — elle bakılmalı: 1
- sorun görülmedi: 4
