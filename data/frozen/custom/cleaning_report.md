# Kendi set — son temizlik raporu

Model çıktısı görülmeden yapıldı. Kural: `data_prep/custom/clean_frozen.py`.

## deu_Latn-tur_Latn (267 → 264 çift; Türkçe alan: `target_text`)

| example_id | Değişiklik |
|---|---|
| custom-0002 | Familien-kasse → Familienkasse; (Fe-deral → (Federal |
| custom-0004 | deu: baştaki artık silindi ('themen/familie/familienleistungen/kinder…') |
| custom-0006 | Alman-ya’da → Almanya’da |
| custom-0008 | büyük-se, → büyükse, |
| custom-0024 | ola-rak, → olarak, |
| custom-0035 | yu-karıdaki → yukarıdaki |
| custom-0058 | şart-ları → şartları |
| custom-0060 | başvurabili-rim. → başvurabilirim. |
| custom-0063 | an-cak → ancak |
| custom-0068 | Be-nim → Benim; Job-center’dır. → Jobcenter’dır. |
| custom-0084 | tur: baştaki artık silindi ('https://www.bmwsb.bund.de/DE/ wohnen/woh…') |
| custom-0085 | masraf-larının → masraflarının |
| custom-0106 | hesa-playıcısını → hesaplayıcısını |
| custom-0108 | gönderebi-lirim. → gönderebilirim. |
| custom-0112 | tur: baştaki artık silindi ('Arbeitsrecht/Mindestlohn/uebersetzungenm…') |
| custom-0192 | tur: baştaki artık silindi ('https://www.stadt-muenster.de/gesundheit…') |
| custom-0256 | deu: baştaki artık silindi ('kinder-und-jugendgesundheit/ beratungsst…') |

## tur_Latn-deu_Latn (267 → 264 çift; Türkçe alan: `source_text`)

| example_id | Değişiklik |
|---|---|
| custom-0002 | Familien-kasse → Familienkasse; (Fe-deral → (Federal |
| custom-0004 | deu: baştaki artık silindi ('themen/familie/familienleistungen/kinder…') |
| custom-0006 | Alman-ya’da → Almanya’da |
| custom-0008 | büyük-se, → büyükse, |
| custom-0024 | ola-rak, → olarak, |
| custom-0035 | yu-karıdaki → yukarıdaki |
| custom-0058 | şart-ları → şartları |
| custom-0060 | başvurabili-rim. → başvurabilirim. |
| custom-0063 | an-cak → ancak |
| custom-0068 | Be-nim → Benim; Job-center’dır. → Jobcenter’dır. |
| custom-0084 | tur: baştaki artık silindi ('https://www.bmwsb.bund.de/DE/ wohnen/woh…') |
| custom-0085 | masraf-larının → masraflarının |
| custom-0106 | hesa-playıcısını → hesaplayıcısını |
| custom-0108 | gönderebi-lirim. → gönderebilirim. |
| custom-0112 | tur: baştaki artık silindi ('Arbeitsrecht/Mindestlohn/uebersetzungenm…') |
| custom-0192 | tur: baştaki artık silindi ('https://www.stadt-muenster.de/gesundheit…') |
| custom-0256 | deu: baştaki artık silindi ('kinder-und-jugendgesundheit/ beratungsst…') |

## Çıkarılan çiftler

| example_id | Neden |
|---|---|
| custom-0056 | Almanca metin kesik: sorunun baş kısmı eksik ('Bildung und Teilhabe beantragen?') |
| custom-0094 | Türkçe metin cümle ortasından başlıyor ('makamları, ...'); Almancadaki 'Vorsicht: Manche Ausländerbehörden' karşılığı eksik |
| custom-0266 | Türkçe metnin öznesi eksik ('sağlık konularındaki ...'); Almancadaki 'Das Kommunale Integrationszentrum' karşılığı yok |
