# FLORES+ devtest — 10 cümlelik anlam kontrolü

Revizyon `286d1e920e5ad8cf3a5bbbb5baac111d13d082de`, seed 42. Her satırda DE ve TR metnin EN aslıyla aynı anlamı taşıyıp taşımadığına bakılır.

## flores-devtest-0026 (FLORES id 25)

- **EN:** The announcement was made after Trump had a phone conversation with Turkish President Recep Tayyip Erdoğan.
- **DE:** Die Ankündigung erfolgte nach einem Telefongespräch von Trump mit dem türkischen Präsidenten Recep Tayyip Erdoğan.
- **TR:** Duyuru, Trump'ın Türkiye Cumhurbaşkanı Recep Tayyip Erdoğan ile yaptığı telefon görüşmesinden sonra yapıldı.
- **Sonuç:** ✅ Uygun. DE ve TR, EN ile aynı anlamda.

## flores-devtest-0105 (FLORES id 104)

- **EN:** They are still trying to determine just how large the crash was and how the Earth will be affected.
- **DE:** Sie versuchen immer noch herauszufinden, wie umfangreich der Zusammenstoß war und wie die Erde davon beeinträchtigt werden wird.
- **TR:** Hala kazanın ne kadar büyük olduğunu ve Dünyanın nasıl etkileneceğini tespit etmeye çalışıyorlar.
- **Sonuç:** ✅ Uygun. DE ve TR, EN ile aynı anlamda.

## flores-devtest-0115 (FLORES id 114)

- **EN:** The outbreak has prompted the Indian government to undertake such measures as deployment of pig catchers in seriously affected areas, distributing thousands of mosquito curtains and spraying pesticides.
- **DE:** Der Ausbruch der Krankheit veranlasste die indische Regierung dazu, in stark betroffenen Gebieten Schweinefänger zu beauftragen, tausende Moskitonetze zu verteilen sowie Pflanzenschutzmittel zu versprühen.
- **TR:** Salgın, Hint hükümetininin ciddi etkilenen bölgelerde domuz yakalayıcılarını işe almak, binlerce cibinlik dağıtmak ve böcek ilacı sıkmak gibi önlemler almasına sebep oldu.
- **Sonuç:** ✅ Uygun. Küçük notlar: DE "Pflanzenschutzmittel" (bitki koruma ilacı) EN "pesticides" için kabul edilebilir; TR'de yazım hatası "hükümetininin".

## flores-devtest-0143 (FLORES id 142)

- **EN:** Despite there being no tsunami threat, residents started to panic and began to leave their businesses and homes.
- **DE:** Obwohl es keine Tsunami-Gefahr gab, gerieten die Einwohner in Panik und begannen ihre Unternehmen und Häuser zu verlassen.
- **TR:** Tsunami tehlikesi olmamasına rağmen, bölgede yaşayanlar paniğe kapıldı ve işyerlerini ve evlerini terk etmeye başladı.
- **Sonuç:** ✅ Uygun. DE ve TR, EN ile aynı anlamda.

## flores-devtest-0229 (FLORES id 228)

- **EN:** Del Potro had the early advantage in the second set, but this too required a tie break after reaching 6-6.
- **DE:** Del Potro hatte im zweiten Satz einen frühen Vorteil, doch auch diesmal war ein Tie Break erforderlich, nachdem das 6:6 erreicht wurde.
- **TR:** Del Potro, ikinci sette erken avantajı vardı ancak bu da 6-6'ya gelindikten sonra bir beraberlik molasını gerektirdi.
- **Sonuç:** ⚠️ Anlam korunuyor, TR'de terim hatası: "tie break" → "beraberlik molası" (doğrusu tie-break / uzatma oyunu). DE uygun.

## flores-devtest-0251 (FLORES id 250)

- **EN:** Hokuriku Electric Power Co. reported no effects from the earthquake and that the Number 1 and 2 reactors at its Shika nuclear power plant were shut down.
- **DE:** Hokuriku Electric Power Co. berichtete, dass das Erdbeben keine Auswirkungen gehabt hatte und dass die Reaktoren Nummer 1 und 2 des Kernkraftwerks Shika abgeschaltet worden waren.
- **TR:** Hokuriku Electric Power Co., sarsıntının herhangi bir zarar vermediğini ve Shika nükleer santralindeki 1 ve 2 Numaralı reaktörlerin çalışmasının durdurulduğunu belirtti.
- **Sonuç:** ✅ Uygun. TR "herhangi bir zarar vermediğini" EN "no effects"ten biraz daha dar ama anlam aynı yönde.

## flores-devtest-0282 (FLORES id 281)

- **EN:** Although three people were inside the house when the car impacted it, none of them were hurt.
- **DE:** Obwohl sich drei Menschen im Haus befanden, als das Auto hineinraste, wurde keiner von ihnen verletzt.
- **TR:** Araba çarptığında evde üç kişi vardı, ancak hiçbiri zarar görmedi.
- **Sonuç:** ✅ Uygun. TR "although" bağlacını "ancak" ile vermiş; anlam aynı.

## flores-devtest-0655 (FLORES id 654)

- **EN:** Content theories are centered on finding what makes people tick or appeals to them.
- **DE:** Inhaltliche Theorien konzentrieren sich darauf, das zu finden, was Menschen bewegt beziehungsweise anspricht.
- **TR:** İçerik teorileri insanları tetikleyen ya da cezbeden şeyleri bulmayı merkeze alır.
- **Sonuç:** ✅ Uygun. "what makes people tick" deyimi DE "bewegt", TR "tetikleyen" ile yaklaşık karşılanmış.

## flores-devtest-0755 (FLORES id 754)

- **EN:** The official Falklands currency is the Falkland pound (FKP) whose value is set equivalent to that of one British pound (GBP).
- **DE:** Die offizielle Währung der Falklandinseln ist das Falkland Pound (FKP), dessen Wert in Einklang mit dem Wert des Britischen Pfunds (GBP) festgelegt wird.
- **TR:** Falklands resmi para birimi değeri bir İngiliz sterlinine (GBP) denk şekilde ayarlanmış olan Falkland sterlinidir (FKP).
- **Sonuç:** ✅ Uygun. DE "in Einklang mit dem Wert" (değeriyle uyumlu) EN "equivalent to one GBP" anlamını koruyor.

## flores-devtest-0760 (FLORES id 759)

- **EN:** Since Montevideo is south of the Equator, it is summer there when it's winter in the Northern Hemisphere and vice versa.
- **DE:** Da Montevideo südlich des Äquators liegt, ist es dort Sommer, wenn es in der nördlichen Hemisphäre Winter ist und umgekehrt.
- **TR:** Montevideo, ekvatorun güneyinde olduğundan kuzey yarımkürede kış varken orada yaz, kuzey yarımkürede yaz varken orada kış olur..
- **Sonuç:** ✅ Uygun. TR "vice versa"yı açarak yazmış; cümle sonunda çift nokta ("..") yazım hatası.

## Özet

| Sonuç | Cümle |
|---|---|
| Anlam korunuyor (DE ve TR) | 10 / 10 |
| Yanlış eşleşmiş çift | 0 |
| Küçük terim / yazım sorunu (anlamı değiştirmiyor) | 3 (0115 TR yazım, 0229 TR terim, 0760 TR noktalama) |

Kontrolü Claude (dil modeli) yaptı; Kişi 2 inceleyip onayladı. Bu bir örneklem
kontrolüdür, veri setinin tamamı için hata oranı tahmini değildir.
