# Hata analizi adayları

Otomatik sıralama: bayraklılar, pivotun direct'ten en kötü olduğu ve direct'in pivottan en kötü olduğu ilk 8 cümle. Sunumdaki örnekler bunların içinden elle seçilir ve yorumlanır.

## flores · deu_Latn-tur_Latn

### flores-devtest-0001  (chrF++ direct 47.5 · pivot 49.5) — direct sayı kaybı: 4; pivot sayı kaybı: 4 — adım 1 (kaynak→İngilizce)

- **Kaynak:** „Wir haben jetzt 4 Monate alte Mäuse, die Diabetes hatten und jetzt keinen mehr haben“, fügte er hinzu.
- **Direct:** Şimdi diyabetli dört aylık farelerimiz var ve artık hiçbiri yok  diye ekledi.
- **İngilizce ara:** We now have four-month-old mice who had diabetes and now have none, he added.
- **Pivot:** Şu anda diyabet hastası olan dört aylık farelerimiz var ve şimdi hiçbiri yok, diye ekledi.
- **Referans:** Daha önce diyabetik olup şimdi diyabetik olmayan 4 aylık farelerimiz var, diye ekledi.

### flores-devtest-0024  (chrF++ direct 55.9 · pivot 70.0) — direct sayı kaybı: 26

- **Kaynak:** Zwei Lieder aus dem Kinofilm, Audition (The Fools Who Dream) und City of Stars, bekamen Nominierungen für das beste eigenständige Lied. Lionsgate Studio bekam 26 Nominierungen – mehr als jedes andere Filmstudio.
- **Direct:** Filmden iki şarkı, Audition (The Fools Who Dream) ve City of Stars, en iyi bağımsız şarkı için adaylık aldı.
- **İngilizce ara:** Two songs from the film, Audition (The Fools Who Dream) and City of Stars, received nominations for best independent song. Lionsgate Studio received 26 nominations  more than any other film studio.
- **Pivot:** Filmden iki şarkı, Audition (The Fools Who Dream) ve City of Stars, en iyi bağımsız şarkı için adaylık aldı. Lionsgate Studio, diğer herhangi bir film stüdyosundan daha fazla 26 adaylık aldı.
- **Referans:** Filmden iki şarkı, Audition (The Fools Who Dream) ve City of Stars, en iyi orijinal şarkı için aday gösterildi. Lionsgate stüdyosu 26 adaylık aldı - ve bu diğer tüm stüdyolardan daha fazla.

### flores-devtest-0083  (chrF++ direct 39.2 · pivot 33.2) — pivot sayı kaybı: 6 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Der US-amerikanische Ingenieurskorps schätzte , dass 6 Zoll Regen die schon zuvor beschädigten Dämme brechen lassen könnten.
- **Direct:** ABD Mühendislik Kurulu, 6 inç yağmurun daha önce hasar gören barajları kırabileceğini tahmin etti.
- **İngilizce ara:** The U.S. Army Corps of Engineers estimated that six inches of rain could cause damages already damaged to break.
- **Pivot:** ABD Ordusu Mühendisler Birliği'nin tahminlerine göre altı santimetrelik yağmur zaten hasar gören hasarlara yol açabilir.
- **Referans:** ABD Mühendisler Birliği, 6 inçlik yağışın daha önce zarar gören setleri aşabileceğine ihtimal vermiştir.

### flores-devtest-0135  (chrF++ direct 28.5 · pivot 18.6) — pivot sayı kaybı: 11 — adım 2 (İngilizce→hedef)

- **Kaynak:** Zwischen 22:00 und 11:00 Uhr MDT wurde von den Insassen im Hof ein Feuer gelegt.
- **Direct:** Saat 22:00 ile 11:00 arasında MDT'de mahkeme üyeleri tarafından bir ateş açıldı.
- **İngilizce ara:** Between 10:00 p.m. and 11:00 p.m. MDT, the inmates set fire to the yard.
- **Pivot:** Saat 22:00 ile 23:00 arasında mahkûmlar bahçeyi ateşe verdiler.
- **Referans:** 22.00-23.00 MDT saatleri arasında, avludaki mahkumlar tarafından yangın çıkarıldı.

### flores-devtest-0137  (chrF++ direct 48.1 · pivot 32.8) — direct sayı kaybı: 23, 35

- **Kaynak:** Die Feuerwehr konnte das Feuer schließlich um 23:35 Uhr löschen.
- **Direct:** İtfaiye sonunda 11.35'te yangını söndürdü.
- **İngilizce ara:** The fire department was finally able to extinguish the fire at 23:35.
- **Pivot:** İtfaiye nihayet 23:35'te yangını söndürmeyi başardı.
- **Referans:** İtfaiye ekipleri sonunda yangını gece 11:35'te söndürdü.

### flores-devtest-0153  (chrF++ direct 35.6 · pivot 33.0) — direct sayı kaybı: 00; pivot sayı kaybı: 00, 7 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Die Spiele starteten um 10:00 Uhr bei großartigem Wetter und außer etwas Nieselregen am Vormittag, der sich schnell verzog, war es ein idealer Tag für 7er-Rugby.
- **Direct:** Oyunlar saat 10'da harika hava koşullarında başladı ve sabahın birazcık sıvıştığı yağmur hariç, bu gün 7'li futbol için ideal bir gündü.
- **İngilizce ara:** The games started at 10 a.m. with great weather, and apart from a little sneezing rain in the morning, which quickly slowed down, it was an ideal day for rugby sevens.
- **Pivot:** Oyunlar sabahın 10'unda güzel bir hava ile başladı ve sabahın biraz boğazlayan yağmuru dışında, hızla yavaşlayan, rugbi yedi için ideal bir gündü.
- **Referans:** Oyunlar gündüz saat 10:00'da başladı, hava harikaydı ve erken saatlerde hafifçe çiseleyen yağmurun dışında gün 7's ragbi için harikulade bir gündü.

### flores-devtest-0182  (chrF++ direct 51.6 · pivot 50.3) — pivot sayı kaybı: 08, 22 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Ein mittleres Erdbeben erschütterte am Montag um 22:08 Uhr den Westen Montanas.
- **Direct:** Pazartesi günü saat 22:08'de orta bir deprem batı Montana'yı sarstı.
- **İngilizce ara:** A moderate earthquake hit western Montana at 10:08 p.m. on Monday.
- **Pivot:** Pazartesi günü akşam 10.08'de Batı Montana'yı hafif bir deprem çarptı.
- **Referans:** Orta şiddette bir deprem Pazartesi 22:08'de Batı Montana'yı salladı.

### flores-devtest-0197  (chrF++ direct 36.5 · pivot 34.7) — pivot sayı kaybı: 20 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Berichten zufolge war er in seinen 20er Jahren. In einer Stellungnahme sagte Bieber: „Obwohl ich bei diesem tragischen Unfall weder anwesend noch direkt an ihm beteiligt war, sind meine Gedanken und Gebete bei der Familie des Opfers“.
- **Direct:** Raporlara göre 20'li yaşlarındaydı. Bieber, bir açıklamada şöyle dedi: "Bu trajik olayda ne yanımda olsam da, ne de doğrudan onun yanında olsam da, düşüncelerim ve dualarım kurbanın ailesiyle birlikte".
- **İngilizce ara:** In a statement, Bieber said: "Although I was neither present nor directly involved in this tragic accident, my thoughts and prayers are with the victim's family".
- **Pivot:** Bieber bir açıklamada şöyle dedi: "Bu trajik kazaya ne şahit olsam da ne de doğrudan dahil olsam da, düşüncelerim ve dualarım kurbanın ailesiyle birlikte".
- **Referans:** 20li yaşlarda olduğu bildirildi. Bieber yaptığı açıklamada, "Bu trajik kazada bulunmamış veya kazaya direkt olarak karışmamış olsam da kurbanın ailesine sabırlar diliyorum." dedi.

### flores-devtest-0231  (chrF++ direct 50.3 · pivot 54.7) — direct sayı kaybı: 00, 20

- **Kaynak:** Das Programm begann um 20:30 Ortszeit (15:00 UTC).
- **Direct:** Program yerel saat 15:30'da başladı.
- **İngilizce ara:** The program started at 20:30 local time (15:00 UTC).
- **Pivot:** Program yerel zamanla saat 20:30'da (15:00 UTC) başladı.
- **Referans:** Program saat 20:30'da başladı. yerel saat (15.00 UTC).

### flores-devtest-0235  (chrF++ direct 60.7 · pivot 51.0) — pivot sayı kaybı: 56 — adım 2 (İngilizce→hedef)

- **Kaynak:** Baba Shyam wurden 108 Teller Chhappan Bhog (im Hinduismus 56 verschiedene essbare Dinge wie Süßigkeiten, Früchte, Nüsse, Gerichte usw., die der Gottheit dargebracht werden) serviert.
- **Direct:** Baba Shyam'a 108 tabak Chhappan Bhog (Hinduizm'de 56 farklı yiyebilir şey, şeker, meyve, fındık, yemek vb. gibi tanrıya sunulmuştur) sunuldu.
- **İngilizce ara:** Baba Shyam was served 108 plates of Chhappan Bhog (in Hinduism 56 different edible things such as sweets, fruits, nuts, dishes, etc., which are offered to the deity).
- **Pivot:** Baba Shyam'a 108 tabak Chhappan Bhog (Hinduizmde tanrıya sunulan tatlılar, meyveler, fındıklar, yemekler vb.) sunuldu.
- **Referans:** Baba Shyam'a 108 tabak Chhappan Bhog (Hinduizm inancında tanrıya ikram edilen tatlı, meyve, kuruyemiş, yemek vb. oluşan 56 farklı yiyecek) sunuldu.

### flores-devtest-0245  (chrF++ direct 31.8 · pivot 37.8) — direct sayı kaybı: 3; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Etwa 3 Minuten nach dem Start zeigte eine Bordkamera, wie sich zahllose Teile aus Isolierschaum vom Treibstofftank lösten.
- **Direct:** Uçuştan yaklaşık üç dakika sonra, bir kamera, sayısız isolat çamurunun yakıt tankından çözülmesini gösterdi.
- **İngilizce ara:** About three minutes after launch, an on-board camera showed countless pieces of insulating foam dissolving from the fuel tank.
- **Pivot:** Uçuştan yaklaşık üç dakika sonra, kabindeki bir kamera, yakıt tankından çözülmekte olan sayısız izoletif köpük parçasını gösterdi.
- **Referans:** Mekik üzerindeki kameralardan biri kalkıştan yaklaşık 3 dakika sonra, yalıtım için kullanılan köpüğün birçok parçasının yakıt deposundan koptuğunu gösterdi.

### flores-devtest-0266  (chrF++ direct 37.6 · pivot 36.0) — pivot sayı kaybı: 1000 — adım 2 (İngilizce→hedef)

- **Kaynak:** Der Gesetzesvorschlag sieht vor, dass im Bundesstaat Kalifornien verkaufte Videospiele mit einem Aufkleber mit der Zahl „18“ versehen werden und der Verkauf an Minderjährige mit einer Geldbuße von 1000 $ bestraft wird.
- **Direct:** Yasa, Kaliforniya eyaletinde satılan video oyunlarının 18 numaralı bir plakata sahip olmasını ve küçüklere satılmasını 1000 dolarlık bir ceza ile cezalandırmasını öngörüyor.
- **İngilizce ara:** The bill provides for video games sold in the state of California to be labeled with a sticker number 18 and for sale to minors to be fined $1,000.
- **Pivot:** Kanun, Kaliforniya eyaletinde satılan video oyunlarının 18 numaralı etiketle etiketlenmesini ve küçüklere satılmasını öngörüyor.
- **Referans:** Tasarı, Kaliforniya eyaletinde satılan şiddet içeren video oyunlarının "18" ifadesiyle etiketlenmesini zorunlu kılıyor ve reşit olmayanlara satıldıklarında her ihlal için 1000 ABD doları para cezası ile cezalandırıyor.

### flores-devtest-0275  (chrF++ direct 25.5 · pivot 15.8) — pivot sayı kaybı: 116 — adım 2 (İngilizce→hedef)

- **Kaynak:** Ihr erstes war der Slalom, bei dem sie in ihrem ersten Lauf ein „Did not Finish“ erhielt. 36 der 116 Teilnehmer erzielten in diesem Rennen das gleiche Ergebnis.
- **Direct:** İlk katılımcısı, ilk koşusunda bir Did not Finish aldığı slalom oldu. 116 katılımcıdan 36'sı bu yarışta aynı sonuca ulaştı.
- **İngilizce ara:** Her first was the slalom, in which she received a Did not finish in her first run. 36 of the 116 participants scored the same result in this race.
- **Pivot:** İlk yarışta 36 katılımcı aynı sonuca ulaştı.
- **Referans:** İlki Slalom yarıştı ve ilkinde yarışı tamamlayamadı. 116 yarışmacının 36'sı aynı kaderi paylaştı.

### flores-devtest-0276  (chrF++ direct 43.8 · pivot 44.4) — direct sayı kaybı: 1160, 2

- **Kaynak:** Ihr anderes Rennen, den Riesenslalom, beendete sie mit dem 10. Platz in der Damengruppe mit einer kombinierten Laufzeit von 4:41,30. Damit war sie 2:11,60 Minuten langsamer als die erstplatzierte Österreicherin Claudia Lösch und 1:09,02 Minuten schneller als Gyöngyi Dani aus Ungarn, die den neunten Platz belegte.
- **Direct:** Diğer yarışları olan Dev Slalom, kadın grubu'nda 10. sırada 4:41.30'luk bir kombinasyon süresiyle 2.11.60 dakika daha yavaş ve dokuzuncu sırada yer alan Macaristanlı Gyöngyi Dani'den 1:09.02 dakika daha hızlıydı.
- **İngilizce ara:** Her other race, the giant slalom, finished 10th in the women's category with a combined time of 4:41.30, 2:11.60 minutes slower than first-place Austrian Claudia Lösch and 1:09.02 minutes faster than Gyöngyi Dani of Hungary, who finished ninth.
- **Pivot:** Diğer yarışı, dev slalom, kadın kategorisinde toplam 4:41.30, 2:11.60 dakika ilk yerli Avusturyalı Claudia Lösch'tan ve dokuzuncu olan Macaristanlı Gyöngyi Dani'den 1:09.02 dakika daha hızlı bir zamanla 10. oldu.
- **Referans:** Diğer yarışı Dev Slalom’u ise, 4:41:30’luk süreyle, birinci yarışmacı Avusturyalı Claudia Loesch'ten 2:11:60 dakika daha geç ve dokuzuncu olan Macaristanlı Gyöngyi Dani'den 1:09:02 dakika daha yavaş tamamlayarak kadınlar oturarak kayma grubunu onuncu sırada bitirdi.

### flores-devtest-0307  (chrF++ direct 28.3 · pivot 33.3) — pivot sayı kaybı: 07, 19, 21 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Das Erdbeben erschütterte Mariana um 07:19 Uhr Ortszeit (21:19 GMT am Freitag).
- **Direct:** Deprem, Mariana'yı saat 07:19'de (Friday'de 21:19 GMT) sarstı.
- **İngilizce ara:** The earthquake shook Mariana at 7:19 a.m. local time (21:19 GMT on Friday).
- **Pivot:** Deprem, Mariana'yı yerel zamanla Cuma günü saat 21.19'da sarstı.
- **Referans:** Deprem yerel saatle 07:19'da (GMT Cuma günü 09:19) Mariana'da meydana geldi.

### flores-devtest-0405  (chrF++ direct 35.9 · pivot 30.3) — direct sayı kaybı: 24, 29; pivot sayı kaybı: 24, 29 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Zwar weiß niemand mit Sicherheit, wer es geschrieben hat, es ist allerdings bekannt, dass das große Pergamentdokument (welches 29¾ Zoll x 24½ Zoll misst) zu Beginn seines Lebens zur Aufbewahrung zusammengerollt wurde.
- **Direct:** Kim tarafından yazıldığını kimse kesin olarak bilmiyorsa da, büyük bir parşömen belgesinin (293⁄4 inç x 241⁄2 inç boyutunda) hayatının başlangıcında depolanmak için yuvarlanmış olduğu bilinmektedir.
- **İngilizce ara:** Although no one knows for sure who wrote it, it is known that the large parchment document (which measures 293⁄4 inch x 241⁄2 inch) was rolled up for storage at the beginning of its life.
- **Pivot:** Onu kimin yazdığını kimse kesin olarak bilmese de, büyük bir pergman belgesinin (büyüklüğü 293⁄4 inç x 241⁄2 inç) ömrünün başlangıcında depolanmak için yuvarlanmış olduğu bilinmektedir.
- **Referans:** Bunu yazanın kim olduğunu hiçkimsenin tam olarak bilmemesine karşın, yaşamının başlangıcında, büyük parşömen dökümanın (29¾ inçe 24½ inç ölçülerinde) saklanmak amacıyla sarıldığı biliniyor.

### flores-devtest-0469  (chrF++ direct 4.4 · pivot 7.3) — direct üretim sınırı

- **Kaynak:** Aufwärts bedeutet, dass Sie an der Spitze anfangen und den Bogen schieben sollten. Abwärts bedeutet, dass Sie beim Frosch (das ist dort, wo Ihre Hand den Bogen hält) anfangen und den Bogen ziehen.
- **Direct:** Yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru doğru
- **İngilizce ara:** Upwards means you should start at the top and push the bow. Downwards means you should start at the frog (that's where your hand holds the bow) and pull the bow.
- **Pivot:** Yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı aşağı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı yukarı çekmek gerekir.
- **Referans:** Yukarı uçta başlayıp yayı ittirmeniz gerektiği, aşağı ise sap (elinizin yayı tuttuğu yer) kısmından başlayıp yayı çekmeniz gerektiği anlamına gelir.

### flores-devtest-0480  (chrF++ direct 33.0 · pivot 33.4) — pivot sayı kaybı: 1000, 1300 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Die Epoche, in der die Ereignisse stattfanden, wird gemeinhin als Hochmittelalter bezeichnet, ein Zeitalter in der europäischen Geschichte, das sich über das 11., 12. und 13 Jahrhundert erstreckt (1000–1300 n. Chr.).
- **Direct:** Bu olayların yaşandığı dönem, Avrupa tarihinin 11., 12. ve 13. yüzyılları boyunca (1000~1300 MS) geçen bir çağ olarak adlandırılır.
- **İngilizce ara:** The epoch in which the events took place is commonly referred to as the High Middle Ages, an era in European history spanning the 11th, 12th, and 13th centuries (10001300 CE).
- **Pivot:** Olayların gerçekleştiği dönem genellikle Avrupa tarihinde 11., 12. ve 13. yüzyılda (10001300 MS) geçen bir dönem olan Yüksek Orta Çağ olarak adlandırılır.
- **Referans:** Olayların yaşandığı çağ çoğunlukla Avrupa tarihçesindeki 11'inci, 12'nci ve 13'üncü yüzyılın zaman dilimi olarak geçen Yüksek Ortaçağ olarak bahsedilir. (MS 1000-1300)

### flores-devtest-0493  (chrF++ direct 54.5 · pivot 54.0) — pivot sayı kaybı: 14 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Der gotische Stil erreichte seinen Höhepunkt in der Zeit zwischen dem 10.-11. und dem 14. Jahrhundert.
- **Direct:** Gotik tarzı 10.-11. ve 14. yüzyıllar arasında zirveye ulaştı.
- **İngilizce ara:** The Gothic style reached its peak between the 10th and 11th centuries.
- **Pivot:** Gotik tarzı 10. ve 11. yüzyıllar arasında zirveye ulaştı.
- **Referans:** Gotik tarz 10. ile 11. yüzyıllar arasında ve 14. yüzyılda zirve yapmıştır.

### flores-devtest-0562  (chrF++ direct 42.4 · pivot 22.2) — pivot sayı kaybı: 1767 — adım 2 (İngilizce→hedef)

- **Kaynak:** Schließlich wurden die Holzräder durch Eisenräder ersetzt. 1767 wurden die ersten vollständig eisernen Schienen eingeführt.
- **Direct:** Sonunda ahşap tekerlekler demir tekerleklerle değiştirildi. 1767'de ilk tamamen demirli raylar kullanıldı.
- **İngilizce ara:** Finally, wooden wheels were replaced by iron wheels. In 1767, the first fully iron railways were introduced.
- **Pivot:** Sonunda ahşap tekerlekler demir tekerleklerle değiştirildi.
- **Referans:** Sonuç olarak, ağaçtan yapılmış tekerleklerin yerini demir tekerlekler aldı. 1767'de, tamamen demirden yapılma ilk raylar kullanıma sokuldu.

### flores-devtest-0572  (chrF++ direct 37.5 · pivot 49.5) — direct sayı kaybı: 10

- **Kaynak:** Eine wurde am 6. Juli an George Washington geschickt, der es seinen Truppen in New York am 9. Juli vorlesen ließ. Eine Kopie erreichte London am 10. August.
- **Direct:** Bir tane 6 Temmuz'da George Washington'a gönderildi ve 9 Temmuz'da New York'ta askerlerine okumasına izin verdi.
- **İngilizce ara:** One was sent to George Washington on July 6, who had it read to his troops in New York on July 9, and a copy arrived in London on August 10.
- **Pivot:** Bir tanesi 6 Temmuz'da George Washington'a gönderildi, 9 Temmuz'da New York'taki askerlerine okundu ve bir kopyası 10 Ağustos'ta Londra'ya ulaştı.
- **Referans:** Bu belgelereden bir tanesi 9 Temmuz tarihinde New York'ta emrinde bulunan askerlerine okuması için 6 Temmuz'da George Washington'a yollandı. Bir kopya ise 10 Ağustos tarihinde Londra'ya ulaştı.

### flores-devtest-0629  (chrF++ direct 38.6 · pivot 36.8) — direct sayı kaybı: 3980; pivot sayı kaybı: 6387 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Der Amazonas-Hauptstrom ist 6387 km (3980 Meilen) lang. Es nimmt Wasser von tausenden kleineren Flüssen in sich auf.
- **Direct:** Amazon ana akımı 6387 kilometre uzunluğunda binlerce küçük nehirden su alıyor.
- **İngilizce ara:** The Amazon's main stream is 3,980 miles long and absorbs water from thousands of smaller rivers.
- **Pivot:** Amazon'un ana akışı 3.980 mil uzunluğundadır ve binlerce küçük nehirden suyu emiyor.
- **Referans:** Amazon Nehri'nin ana kolu 6,387 km'dir (3,980 mil). Binlerce küçük nehirden su toplar.

### flores-devtest-0717  (chrF++ direct 38.0 · pivot 36.9) — pivot sayı kaybı: 500 — adım 2 (İngilizce→hedef)

- **Kaynak:** Sie können Bodabodas (Motorradtaxis) benutzen, um in Goma herumzukommen. Der übliche (lokale) Preis liegt bei ~500 Kongolesischen Francs für die kurze Fahrt.x
- **Direct:** Goma'yı dolaşmak için Bodabodas'ı kullanabilirsiniz. Genel (yerel) fiyatı kısa yolculuk için ~500 Kongo frank.x
- **İngilizce ara:** You can use Bodabodas (motorcycle taxis) to get around Goma.The usual (local) price is ~500 Congolese francs for the short drive.x
- **Pivot:** Goma'yı dolaşmak için Bodabodas (motosiklet taksi) kullanabilirsiniz.
- **Referans:** Goma'da gezinmek için boda-boda (motosiklet taksi) kullanabilirsiniz. Normal (yerel) fiyat, kısa mesafe için yaklaşık 500 Kongo Frangı'dır.

### flores-devtest-0761  (chrF++ direct 21.0 · pivot 62.6) — direct sayı kaybı: 30

- **Kaynak:** Montevideo liegt in den Subtropen. In den Sommermonaten sind Temperaturen über +30 °C üblich.
- **Direct:** Montevideo, alttropik bölgelerde yer almaktadır.
- **İngilizce ara:** Montevideo is located in the subtropics, and temperatures above 30°C are common during the summer months.
- **Pivot:** Montevideo, subtropik bölgelerde yer almaktadır ve yaz aylarında 30°C'nin üzerinde sıcaklıklar yaygındır.
- **Referans:** Montevideo, subtropikal iklim bölgesindedir. Yaz aylarında 30°C'nin üzerinde sıcaklıklar yaygın görülür.

### flores-devtest-0813  (chrF++ direct 21.9 · pivot 51.8) — direct sayı kaybı: 2021

- **Kaynak:** Die Paralympics werden vom 24. August bis 5. September 2021 stattfinden. Einige Veranstaltungen werden an anderen Orten in ganz Japan abgehalten.
- **Direct:** Paralimpikler 24 Ağustos'tan 5 Eylül'e kadar düzenlenecek.
- **İngilizce ara:** The Paralympics will be held from August 24 to September 5, 2021. Some events will be held at other venues across Japan.
- **Pivot:** Paralimpikler 24 Ağustos ile 5 Eylül 2021 tarihleri arasında düzenlenecek. Bazı etkinlikler Japonya'nın diğer yerlerinde de gerçekleştirilecek.
- **Referans:** Engelli Olimpiyatları 24 Ağustos ile 5 Eylül 2021 tarihleri ​​arasında yapılacak. Etkinliklerin bazıları Japonya genelindeki diğer konumlarda düzenlenecek.

### flores-devtest-0817  (chrF++ direct 46.5 · pivot 29.4) — pivot sayı kaybı: 7000 — adım 2 (İngilizce→hedef)

- **Kaynak:** Man geht davon aus, dass die meisten Tickets für die Veranstaltung zwischen 2.500¥ und 130.000¥ kosten werden, ein durchschnittliches Ticket ungefähr 7.000¥.
- **Direct:** İbadet için en çok biletlerin fiyatının 2.500 ¥ ile 130.000 ¥ arasında olacağı tahmin ediliyor, ortalama bir bilet yaklaşık 7.000 ¥.
- **İngilizce ara:** It is estimated that most tickets for the event will cost between ¥2,500 and ¥130,000, an average ticket of about ¥7,000.
- **Pivot:** Bu etkinliğe yapılan biletlerin çoğunun fiyatının ¥2,500 ile ¥130,000 arasında olacağı tahmin ediliyor.
- **Referans:** Etkinlik biletlerinin büyük çoğunluğunun fiyatının 2.500 ila 130.000 ¥ arasında olması ve ortalama fiyatlarının yaklaşık 7.000 ¥ olması bekleniyor.

### flores-devtest-0887  (chrF++ direct 44.8 · pivot 55.1) — pivot sayı kaybı: 2001 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Die Durchsuchungen an Sicherheitskontrollen sind in der Zeit nach dem 11. September 2001 zudem weitaus aufdringlicher geworden.
- **Direct:** Ayrıca 11 Eylül 2001'den sonraki dönemlerde güvenlik kontrolleri aramaları çok daha kapsamlı hale geldi.
- **İngilizce ara:** Searches for security checks have also become much more intrusive in the post-9/11 period.
- **Pivot:** Güvenlik kontrolleri için aramalar da 11 Eylül sonrası dönemde çok daha yoğun hale geldi.
- **Referans:** Güvenlik kontrol noktalarında yapılan aramalar da 11 Eylül 2001 sonrası olan dönemde çok daha müdahaleci bir hale geldi.

### flores-devtest-0904  (chrF++ direct 34.9 · pivot 36.3) — direct sayı kaybı: 2020; pivot sayı kaybı: 2020 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Die Südlichen Shetlandinseln, die 1819 entdeckt wurden, werden von mehreren Ländern beansprucht und haben die meisten Stationen. 2020 waren sechzehn aktiv.
- **Direct:** 1819'da keşfedilen Güney Shetland Adaları, birçok ülke tarafından ele alınır ve en çok istasyonlara sahiptir.
- **İngilizce ara:** The South Shetland Islands, discovered in 1819, are claimed by several countries and have the most stations.
- **Pivot:** 1819'da keşfedilen Güney Shetland Adaları, birçok ülke tarafından talep edilmektedir ve en çok istasyonlara sahiptir.
- **Referans:** Farklı ülkeler, 1819'da keşfedilen Güney Shetland Adaları üzerinde hak iddia edilmiştir ve 2020'deki aktif üs sayısı on altı olan adalar en fazla üsse sahip olan yerdir.

### flores-devtest-0124  (chrF++ direct 85.4 · pivot 53.4)

- **Kaynak:** Der LKW-Fahrer, der 64 Jahre alt ist, wurde bei dem Unfall nicht verletzt.
- **Direct:** 64 yaşındaki kamyon sürücüsü kazada yaralanmadı.
- **İngilizce ara:** The driver of the truck, who is 64 years old, was not injured in the accident.
- **Pivot:** Kamyonun 64 yaşındaki şoförü kazada yaralanmadı.
- **Referans:** 64 yaşındaki kamyon sürücüsü kazada yaralanmamıştı.

### flores-devtest-0554  (chrF++ direct 96.8 · pivot 66.5)

- **Kaynak:** Wären die Alliierten gescheitert, so hätte Deutschland Großbritannien wahrscheinlich genau wie den Rest Europas erobern können.
- **Direct:** Eğer müttefikler başarısız olsaydı, Almanya büyük olasılıkla Avrupa'nın geri kalanı gibi İngiltere'yi de ele geçirebilirdi.
- **İngilizce ara:** If the Allies had failed, Germany would probably have conquered Britain just like the rest of Europe.
- **Pivot:** Eğer müttefikler başarısız olsaydı, Almanya muhtemelen Avrupa'nın geri kalanı gibi İngiltere'yi de fethetmiş olurdu.
- **Referans:** Müttefikler başarısız olsaydı, Almanya büyük olasılıkla Avrupa'nın geri kalanı gibi İngiltere'yi de ele geçirebilirdi.

### flores-devtest-0032  (chrF++ direct 50.8 · pivot 20.8)

- **Kaynak:** Die Struktur der Federn lässt vermuten, dass sie nicht zum Fliegen,, sondern eher zur Temperaturregulierung oder zum Herzeigen verwendet wurden. Die Forscher vermuteten, dass die Probe, obwohl es sich um den Schwanz eines jungen Dinosauriers handelt, das Gefieder eines Ausgewachsenen zeigt und nicht die Daunen eines Kükens.
- **Direct:** Tüylerin yapısı, uçmak için değil, daha çok sıcaklığı düzenlemek veya kalp göstermek için kullanıldıklarını gösteriyor. Araştırmacılar, örneğin genç bir dinozor kuyruğu olmasına rağmen, bir tavşanın dalgalarını değil, yetişkinlerin tüylerini gösterdiğini düşünüyorlar.
- **İngilizce ara:** The structure of the feathers suggests that they were not used for flying, but rather for temperature control or heartbeat. The researchers suspected that the sample, although it was the tail of a young dinosaur, showed the feathers of an adult and not the downs of a chicken.
- **Pivot:** Tüylerin yapısı, uçmak için değil, sıcaklığı kontrol etmek veya kalp atışını kontrol etmek için kullanıldığını gösteriyor.
- **Referans:** Tüylerin yapısı, uçuş amaçlı kullanılmadıklarını, daha ziyade sıcaklık düzenleme ve görüntü amaçlı kullanıldıklarını öne sürüyor. Araştırmacılar, bunun genç bir dinozorun kuyruğu olmasına rağmen numunenin yavru tüyü değil yetişkin tüyü gösterdiğini söylüyor.

### flores-devtest-0901  (chrF++ direct 69.6 · pivot 41.2)

- **Kaynak:** Normalerweise hört man immerzu die Geräusche von Touristen und Verkäufern. Die Geschichte der Geräusche und des Lichtes ist genau wie ein Geschichtenbuch.
- **Direct:** Genelde turistlerin ve satıcıların seslerini dinliyoruz. Seslerin ve ışığın hikayesi bir hikaye kitabı gibidir.
- **İngilizce ara:** Usually you hear the sounds of tourists and vendors all the time. The story of the sounds and the light is just like a storybook.
- **Pivot:** Genellikle her zaman turistlerin ve satıcıların seslerini duyuyorsunuz.
- **Referans:** Genellikle turistlerin ve satıcıların sesini her zaman duyarsınız. Sesin ve ışığın hikayesi bir hikaye kitabı gibidir.

### flores-devtest-0395  (chrF++ direct 81.6 · pivot 54.2)

- **Kaynak:** Im warmen Klima des Mittleren Ostens kamen Häusern keine so große bedeutung zu.
- **Direct:** Orta Doğu'nun sıcak ikliminde evler o kadar önemli değildi.
- **İngilizce ara:** In the warm climate of the Middle East, houses did not become so important.
- **Pivot:** Ortadoğu'nun sıcak ikliminde, evler o kadar önemli olmadı.
- **Referans:** Orta Doğu'nun sıcak ikliminde ev o kadar da önemli değildi.

### flores-devtest-0353  (chrF++ direct 51.7 · pivot 25.0)

- **Kaynak:** Auch im alten Ägypten, Persien und China gab es Toiletten. In der römischen Kultur waren Toiletten manchmal Teil von öffentlichen Badehäusern, die Männer und Frauen in gemischter Gesellschaft besuchten.
- **Direct:** Eski Mısır'da, Pers'de ve Çin'de de tuvaletler vardı. Roma kültüründe bazen tuvaletler karışık bir toplumda erkek ve kadınların ziyaret ettiği kamu banyolarının bir parçasıydı.
- **İngilizce ara:** In ancient Egypt, Persia, and China, toilets were also used. In Roman culture, toilets were sometimes part of public bathhouses visited by men and women in mixed society.
- **Pivot:** Eski Mısır, Pers ve Çin'de de tuvaletler kullanılıyordu.
- **Referans:** Eski Mısır, İran ve Çin'de de tuvaletler vardı. Roma medeniyetinde tuvaletler bazen kadın ve erkeklerin karma bir şirkette bir arada olduğu hamamların bir parçasıydı.

### flores-devtest-0592  (chrF++ direct 58.3 · pivot 31.8)

- **Kaynak:** Das Hauptziel der Wissenschaft ist es, mit Hilfe der wissenschaftlichen Methode herauszufinden, wie die Welt funktioniert. Diese Methode ist in der Tat die Basis der meisten wissenschaftlichen Untersuchungen.
- **Direct:** Bilimin başlıca amacı, dünyanın nasıl çalıştığını bilimsel yöntemle öğrenmektir. Bu yöntem aslında çoğu bilimsel araştırmanın temelidir.
- **İngilizce ara:** The main goal of science is to use the scientific method to find out how the world works. This method is, in fact, the basis of most scientific research.
- **Pivot:** Bilimin başlıca amacı, dünyanın nasıl çalıştığını öğrenmek için bilimsel yöntemi kullanmaktır.
- **Referans:** Bilimin temel amacı, bilimsel yöntemle dünyanın nasıl işlemekte olduğunu ortaya çıkarmaktır. Bu yöntem aslında çoğu bilimsel araştırmaya yön gösterir.

### flores-devtest-0985  (chrF++ direct 68.5 · pivot 42.1)

- **Kaynak:** Die meisten modernen Forschungsteleskope sind gewaltige Einrichtungen in entlegenen Gebieten mit günstigen atmosphärischen Bedingungen.
- **Direct:** Çoğu modern araştırma teleskopu, uygun atmosfer koşulları olan uzaktaki devasa tesislerdir.
- **İngilizce ara:** Most modern research telescopes are massive installations in remote areas with favorable atmospheric conditions.
- **Pivot:** Modern araştırma teleskoplarının çoğu, olumlu atmosfer koşulları olan uzak bölgelerde büyük kurulumlardır.
- **Referans:** Çoğu modern araştırma teleskobu, uygun atmosfer koşullarına sahip ücra bölgelerdeki devasa tesislerdir.

### flores-devtest-0663  (chrF++ direct 38.4 · pivot 71.1)

- **Kaynak:** Dieses Verhalten führt oft zu Zerwürfnissen zwischen den Führern und dem Rest des Teams.
- **Direct:** Bu davranışlar genellikle liderler ve diğer takımlar arasındaki çatışmalara yol açar.
- **İngilizce ara:** This behavior often leads to disagreements between the leaders and the rest of the team.
- **Pivot:** Bu davranış genellikle liderler ve takımın geri kalanı arasında anlaşmazlıklara yol açar.
- **Referans:** Bu davranış genellikle lider ve ekibin geri kalanı arasında anlaşmazlıklara sebep olur.

### flores-devtest-0856  (chrF++ direct 35.1 · pivot 67.4)

- **Kaynak:** Betrachten Sie die Skiroute wie eine vergleichbare Wanderroute.
- **Direct:** İskout'u benzer bir yol olarak düşünün.
- **İngilizce ara:** Consider the ski route a similar hiking route.
- **Pivot:** Kayak rotasını da benzer bir yürüyüş rotası olarak düşünün.
- **Referans:** Kayak rotasını, yürüyüş rotasının bir benzeri olarak düşünün.

### flores-devtest-0485  (chrF++ direct 19.3 · pivot 50.6)

- **Kaynak:** Allerdings ist ein landesweites Straßennetz für nur eine kleine Anzahl an Autos wirtschaftlich nicht überlebensfähig. Daher werden neue Produktionsmethoden entwickelt, um die Kosten des Autobesitzes zu reduzieren.
- **Direct:** Bununla birlikte, ülkedeki bir yol ağı sadece küçük sayıda otomobil için ekonomik olarak hayatta kalmak için yetersiz.
- **İngilizce ara:** However, a national road network is not economically viable for only a small number of cars, so new production methods are being developed to reduce the cost of car ownership.
- **Pivot:** Bununla birlikte, ulusal bir yol ağı sadece az sayıda otomobil için ekonomik olarak uygulanabilir değildir, bu nedenle otomobil sahibi olma maliyetini azaltmak için yeni üretim yöntemleri geliştirilmektedir.
- **Referans:** Ancak ülke çapında bir karayolu altyapısına sahip olmak araç sayısı azsa ekonomik olarak uygulanabilir değildir. Bu nedenle araç sahibi olma maliyetini düşürmek adına yeni üretim yöntemleri geliştiriliyor.

### flores-devtest-0286  (chrF++ direct 50.1 · pivot 80.9)

- **Kaynak:** Er wurde infolgedessen in das Addenbrooke’s Hospital in Cambridge verlegt.
- **Direct:** Bunun sonucunda Cambridge'deki Addenbrooke's Hastanesine yerleştirildi.
- **İngilizce ara:** As a result, he was transferred to Addenbrooke's Hospital in Cambridge.
- **Pivot:** Sonuç olarak Cambridge'deki Addenbrooke Hastanesi'ne nakledildi.
- **Referans:** Daha sonra Cambridge'deki Addenbrooke Hastanesi'ne nakledildi.

### flores-devtest-0668  (chrF++ direct 44.3 · pivot 74.6)

- **Kaynak:** "Das ""unsichtbare Team"" ist das Führungsteam, dem jedes der Mitglieder Bericht erstattet. Das unsichtbare Team setzt die Maßstäbe für jedes Mitglied.x"
- **Direct:** "Görünmez Takım" her üye tarafından raporlanan yönetim takımıdır.Görünmez Takım her üye için standartlar belirler.x"
- **İngilizce ara:** "The 'invisible team' is the management team to which each member reports. The invisible team sets the standards for each member.x"
- **Pivot:** "Görünmez ekip, her üyenin rapor verdiği yönetim ekibidir.Görünmez ekip her üyenin standartlarını belirler.x"
- **Referans:** Görünmez ekip, her bir üyenin rapor verdiği yönetim ekibidir. Görünmez ekip, her üye için standartları belirler.

### flores-devtest-0254  (chrF++ direct 51.6 · pivot 81.1)

- **Kaynak:** Eine Bombe explodierte vor dem Bürogebäude des Generalgouverneurs.
- **Direct:** Genel Vali'nin ofis binası önünde bir bomba patladı.
- **İngilizce ara:** A bomb exploded outside the Governor General's office building.
- **Pivot:** Genel Vali'nin ofis binasının dışında bir bomba patladı.
- **Referans:** Valilik binasının dışında bir bomba patladı.

## flores · tur_Latn-deu_Latn

### flores-devtest-0001  (chrF++ direct 57.4 · pivot 46.9) — direct sayı kaybı: 4; pivot sayı kaybı: 4 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Daha önce diyabetik olup şimdi diyabetik olmayan 4 aylık farelerimiz var, diye ekledi.
- **Direct:** Er fügte hinzu: "Wir haben vier Monate alte Mäuse, die vorher Diabetes hatten und jetzt nicht Diabetes haben".
- **İngilizce ara:** He added, "We have four-month-old mice that were previously diabetic and are now non-diabetic.
- **Pivot:** Er fügte hinzu: "Wir haben vier Monate alte Mäuse, die zuvor Diabetiker waren und jetzt nicht Diabetiker sind.
- **Referans:** „Wir haben jetzt 4 Monate alte Mäuse, die Diabetes hatten und jetzt keinen mehr haben“, fügte er hinzu.

### flores-devtest-0024  (chrF++ direct 39.7 · pivot 60.7) — direct sayı kaybı: 26

- **Kaynak:** Filmden iki şarkı, Audition (The Fools Who Dream) ve City of Stars, en iyi orijinal şarkı için aday gösterildi. Lionsgate stüdyosu 26 adaylık aldı - ve bu diğer tüm stüdyolardan daha fazla.
- **Direct:** Zwei Songs aus dem Film, Audition (The Fools Who Dream) und City of Stars, wurden für Best Original Song nominiert.
- **İngilizce ara:** Two songs from the film, Audition (The Fools Who Dream) and City of Stars, were nominated for best original song. Lionsgate received 26 nominations - more than any other studio.
- **Pivot:** Zwei Songs aus dem Film, Audition (The Fools Who Dream) und City of Stars, wurden für den besten Original Song nominiert. Lionsgate erhielt 26 Nominierungen - mehr als jedes andere Studio.
- **Referans:** Zwei Lieder aus dem Kinofilm, Audition (The Fools Who Dream) und City of Stars, bekamen Nominierungen für das beste eigenständige Lied. Lionsgate Studio bekam 26 Nominierungen – mehr als jedes andere Filmstudio.

### flores-devtest-0051  (chrF++ direct 36.0 · pivot 56.1) — pivot sayı kaybı: 1200 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Irak Çalışma Grubu bildirisni bugün 12.00 GMT'de takdim etti.
- **Direct:** Die Irak-Arbeitsgruppe hat heute um 12.00 Uhr GMT die Mitteilung vorgelegt.
- **İngilizce ara:** The Iraqi Task Force submitted its report today at 12:00 GMT.
- **Pivot:** Die irakische Task Force hat heute um 12:00 Uhr GMT ihren Bericht vorgelegt.
- **Referans:** Die Studiengruppe zum Irak stellte heute um 12:00 Uhr GMT ihren Bericht vor.

### flores-devtest-0056  (chrF++ direct 70.4 · pivot 74.9) — pivot sayı kaybı: 31 — adım 2 (İngilizce→hedef)

- **Kaynak:** Mevcut dönem Senatörü ve aynı zamanda Arjantin'in First Lady'si olan Cristina Fernandez de Kirchner dün akşam Buenos Aires'e 50 kilometre (31 mil) uzaklıktaki bir şehir olan La Plata'da başkanlığa aday olduğunu duyurdu.
- **Direct:** Cristina Fernandez de Kirchner, die derzeitige Senatorin und auch First Lady Argentiniens, kündigte gestern Abend an, dass sie für die Präsidentschaft in La Plata, einer Stadt, die 50 Kilometer (31 Meilen) von Buenos Aires entfernt ist, kandidiert.
- **İngilizce ara:** Cristina Fernandez de Kirchner, the current Senator and also First Lady of Argentina, announced her candidacy for president in La Plata, a city 50 kilometers (31 miles) from Buenos Aires, last night.
- **Pivot:** Cristina Fernandez de Kirchner, die derzeitige Senatorin und auch First Lady Argentiniens, kündigte gestern Abend ihre Kandidatur für den Präsidenten in La Plata, einer Stadt 50 Kilometer von Buenos Aires entfernt.
- **Referans:** Die derzeitige Senatorin und argentinische First Lady Cristina Fernandez de Kirchner gab gestern Abend in La Plata, einer Stadt 50 Kilometer von Buenos Aires entfernt, ihre Präsidentschaftskandidatur bekannt.

### flores-devtest-0068  (chrF++ direct 43.2 · pivot 42.7) — direct sayı kaybı: 7; pivot sayı kaybı: 7 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Fakat kaptanın kalesini kaybetmesinin ardından Hindistan sadece 36 puan alarak vuruş sırasını bitirebilmek için 7 kale kaybetti.
- **Direct:** Aber nach dem Verlust des Kapitäns Schloss verlor Indien nur 36 Punkte, um die Schlagzeile zu beenden, sieben Schlösser.
- **İngilizce ara:** But after losing the captain's fort, India lost seven to finish the batting order with just 36 points.
- **Pivot:** Aber nach dem Verlust des Kapitäns Fort verlor Indien sieben, um die Schlägerordnung mit nur 36 Punkten zu beenden.
- **Referans:** Doch nach dem Verlust des Tors des Kapitäns erzielte Indien nur 36 Runden und verlor 7 Tore, womit die Innings beendet waren.

### flores-devtest-0085  (chrF++ direct 34.8 · pivot 22.3) — pivot sayı kaybı: 100 — adım 2 (İngilizce→hedef)

- **Kaynak:** Su 100 fit genişlikteki bir kesitten setin üzerine dökülüyor.
- **Direct:** Das Wasser fließt aus einem 100 Fuß breiten Schnitt auf das Set.
- **İngilizce ara:** Water is pouring out of a 100-foot-wide incision onto the set.
- **Pivot:** Wasser strömt aus einem 200 Meter breiten Schnitt auf das Set.
- **Referans:** Auf einem 100 Fuß langen Teilabschnitt läuft Wasser über den Damm.

### flores-devtest-0101  (chrF++ direct 46.1 · pivot 45.2) — direct sayı kaybı: 1; pivot sayı kaybı: 1 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Enfekte bir kişi 1 yıl içerisinde 10 ila 15 yakın temasa hastalık bulaştırabilir.
- **Direct:** Eine infizierte Person kann in einem Jahr 10 bis 15 Kontaktkrankheiten anstecken.
- **İngilizce ara:** An infected person can get 10 to 15 near-contact diseases in a year.
- **Pivot:** Eine infizierte Person kann in einem Jahr 10 bis 15 nahe-kontaktbedingte Krankheiten bekommen.
- **Referans:** Innerhalb eines Jahres kann eine infizierte Person 10 bis 15 enge Kontakte infizieren.

### flores-devtest-0125  (chrF++ direct 46.8 · pivot 56.6) — pivot sayı kaybı: 1200 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Araç aynı gün takriben 12.00 GMT'de kaza yerinden kaldırıldı.
- **Direct:** Das Fahrzeug wurde am selben Tag gegen 12.00 GMT vom Unfallort entfernt.
- **İngilizce ara:** The vehicle was removed from the crash site at approximately 12:00 GMT on the same day.
- **Pivot:** Das Fahrzeug wurde am selben Tag um etwa 12:00 Uhr GMT vom Unfallort entfernt.
- **Referans:** Das Fahrzeug selbst wurde vom Unfallort ungefähr um 12:00 Uhr GMT am selben Tag weggebracht.

### flores-devtest-0135  (chrF++ direct 43.8 · pivot 49.2) — pivot sayı kaybı: 2200, 2300 — adım 1 (kaynak→İngilizce)

- **Kaynak:** 22.00-23.00 MDT saatleri arasında, avludaki mahkumlar tarafından yangın çıkarıldı.
- **Direct:** Zwischen 22.00 und 23.00 Uhr GMT wurde ein Feuer von Häftlingen im Hof ausgelöst.
- **İngilizce ara:** Between 22:00 and 23:00 GMT, a fire was started by prisoners in the courtyard.
- **Pivot:** Zwischen 22:00 und 23:00 GMT wurde ein Feuer von Gefangenen im Hof ausgelöst.
- **Referans:** Zwischen 22:00 und 11:00 Uhr MDT wurde von den Insassen im Hof ein Feuer gelegt.

### flores-devtest-0153  (chrF++ direct 39.0 · pivot 32.7) — pivot sayı kaybı: 00 — adım 2 (İngilizce→hedef)

- **Kaynak:** Oyunlar gündüz saat 10:00'da başladı, hava harikaydı ve erken saatlerde hafifçe çiseleyen yağmurun dışında gün 7's ragbi için harikulade bir gündü.
- **Direct:** Die Spiele begannen um 10:00 Uhr tagsüber, das Wetter war großartig und es war außer dem leicht rutschenden Regen in den frühen Stunden ein großartiger Tag für das 7's Rugby.
- **İngilizce ara:** The games started at 10:00 in the daytime, the weather was great, and it was a great day for 7's rugby, except for the light rain in the early hours.
- **Pivot:** Die Spiele begannen um 10 Uhr tagsüber, das Wetter war toll, und es war ein toller Tag für 7's Rugby, außer dem leichten Regen in den frühen Stunden.
- **Referans:** Die Spiele starteten um 10:00 Uhr bei großartigem Wetter und außer etwas Nieselregen am Vormittag, der sich schnell verzog, war es ein idealer Tag für 7er-Rugby.

### flores-devtest-0154  (chrF++ direct 33.7 · pivot 32.8) — direct sayı kaybı: 5; pivot sayı kaybı: 5 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Turnuvanın en iyilerinden Güney Afrika, 5. sıradaki Zambiya karşısında 26-0’lık kolay bir galibiyet elde ederek iyi bir puanla başladı.
- **Direct:** Zu den Besten des Turniers ging Südafrika mit einem guten Start mit einem leichten Sieg von 26-0 gegen das fünfte Zambia.
- **İngilizce ara:** South Africa, among the best in the tournament, started with a good score with an easy 26-0 victory over fifth-placed Zambia.
- **Pivot:** Südafrika, einer der besten der Turniere, startete mit einem guten Ergebnis mit einem einfachen 26-0 Sieg über das fünfte Platz Zambia.
- **Referans:** Südafrika, der Top-Platzierte des Turniers, begann mit einem komfortablen 26 : 00-Sieg gegen Sambia, den fünftplatzierten.

### flores-devtest-0197  (chrF++ direct 38.1 · pivot 38.8) — direct sayı kaybı: 20; pivot sayı kaybı: 20 — adım 1 (kaynak→İngilizce)

- **Kaynak:** 20li yaşlarda olduğu bildirildi. Bieber yaptığı açıklamada, "Bu trajik kazada bulunmamış veya kazaya direkt olarak karışmamış olsam da kurbanın ailesine sabırlar diliyorum." dedi.
- **Direct:** Bieber erklärte: "Obwohl ich nicht bei diesem tragischen Unfall war oder mich nicht direkt an diesem Unfall beteiligt habe, wünsche ich der Familie des Opfers Geduld".
- **İngilizce ara:** "Although I was not involved in this tragic accident or directly involved in it", Bieber said, "I wish the victim's family patience".
- **Pivot:** "Obwohl ich nicht an diesem tragischen Unfall beteiligt war oder direkt daran beteiligt war", sagte Bieber, " wünsche ich der Familie des Opfers Geduld".
- **Referans:** Berichten zufolge war er in seinen 20er Jahren. In einer Stellungnahme sagte Bieber: „Obwohl ich bei diesem tragischen Unfall weder anwesend noch direkt an ihm beteiligt war, sind meine Gedanken und Gebete bei der Familie des Opfers“.

### flores-devtest-0203  (chrF++ direct 26.8 · pivot 33.7) — pivot sayı kaybı: 9 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Meksika'dan Arly Velasquez, erkekler oturuşlu Super-G'yi 15. sırada bitirdi. Yeni Zelandalı Adam Hall ise erkekler ayakta Super-G'yi 9. sırada bitirdi.
- **Direct:** Arly Velasquez aus Mexiko beendete den Männer-Sitz-Super-G auf Platz 15. Adam Hall aus Neuseeland beendete den Männer-Stand-Super-G auf Platz 9.
- **İngilizce ara:** Mexico's Arly Velasquez finished 15th in the men's sitting Super-G, while New Zealand's Adam Hall finished ninth in the men's standing Super-G.
- **Pivot:** Der mexikanische Arly Velasquez belegte den 15. Platz im Herren-Sitz-Super-G, während der neuseeländische Adam Hall den neunten Platz im Herren-Sitz-Super-G belegte.
- **Referans:** Der Mexikaner Arly Velasquez kam beim Super-G der Herren (sitzend) als fünfzehnter ins Ziel. Der Neuseeländer Adam Hall kam beim Super-G der Herren (stehend) als neunter ins Ziel.

### flores-devtest-0207  (chrF++ direct 44.0 · pivot 45.1) — pivot sayı kaybı: 1800 — adım 2 (İngilizce→hedef)

- **Kaynak:** Askerlerin gelmesinden önce Haiti 1800'lerden beri hastalıkla ilgili sorunlarla karşılaşmamıştı.
- **Direct:** Bevor die Truppen ankamen, hatte Haiti seit den 1800er Jahren keine Krankheitsprobleme.
- **İngilizce ara:** Before the arrival of the troops, Haiti had not had any disease problems since the 1800s.
- **Pivot:** Vor der Ankunft der Truppen hatte Haiti seit dem 19. Jahrhundert keine Krankheitsprobleme.
- **Referans:** Vor der Ankunft der Truppen waren in Haiti seit den 1800er Jahren keine Probleme im Zusammenhang mit der Krankheit aufgetreten.

### flores-devtest-0245  (chrF++ direct 46.8 · pivot 37.6) — direct sayı kaybı: 3; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Mekik üzerindeki kameralardan biri kalkıştan yaklaşık 3 dakika sonra, yalıtım için kullanılan köpüğün birçok parçasının yakıt deposundan koptuğunu gösterdi.
- **Direct:** Etwa drei Minuten nach dem Start zeigte eine Kamera auf dem Shuttle, dass viele Teile des Insulationsschaums aus dem Treibstofflager herausgegangen waren.
- **İngilizce ara:** One of the cameras on the shuttle showed that about three minutes after takeoff, many parts of the foam used for insulation were leaking from the fuel tank.
- **Pivot:** Eine der Kameras des Shuttles zeigte, dass ungefähr drei Minuten nach dem Start viele Teile des für die Isolierung verwendeten Schaums aus dem Brennstoffbehälter leckten.
- **Referans:** Etwa 3 Minuten nach dem Start zeigte eine Bordkamera, wie sich zahllose Teile aus Isolierschaum vom Treibstofftank lösten.

### flores-devtest-0277  (chrF++ direct 44.3 · pivot 52.6) — direct sayı kaybı: 4

- **Kaynak:** Kadınların oturma grubundaki 4 kayakçı koşularını tamamlayamadı ve Dev Slalom'daki toplam 117 kayakçının 45'i yarışta yer alamadı.
- **Direct:** Er konnte die vier Skifahrrennen in der Sitzgruppe der Frauen nicht abschließen und 45 der insgesamt 117 Skifahrer im Großen Slalom konnten nicht teilnehmen.
- **İngilizce ara:** She failed to complete the 4 skiers in the women's sitting group and 45 of the total 117 skiers in the Giant Slalom failed to qualify.
- **Pivot:** Sie konnte die 4 Skifahrer in der Sitzgruppe der Frauen nicht abschließen und 45 der insgesamt 117 Skifahrer im Riesenslalom konnten sich nicht qualifizieren.
- **Referans:** Vier Skifahrerinnen des Krückenskifahrens kamen nicht ins Ziel, und 45 der insgesamt 117 Skifahrerinnen im Riesenslalom konnten sich im Rennen nicht platzieren.

### flores-devtest-0279  (chrF++ direct 71.6 · pivot 76.2) — direct sayı kaybı: 5; pivot sayı kaybı: 5 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Müfettiş Yardımcısı General D K Arya, "İsviçreli kadına tecavüz eden 5 kişiyi tutukladık, cep telefonunu ve dizüstü bilgisayarını da kurtardık" dedi.
- **Direct:** Der stellvertretende Inspektor General D. K. Arya sagte: "Wir haben fünf Personen festgenommen, die eine schweizerische Frau vergewaltigt haben, und wir haben ihr Handy und ihren Laptop gerettet".
- **İngilizce ara:** Deputy Inspector General D K Arya said, "We arrested five people who raped a Swiss woman, we also rescued her cell phone and laptop".
- **Pivot:** Der stellvertretende Generalinspektor D. K. Arya sagte: "Wir haben fünf Personen festgenommen, die eine Schweizerin vergewaltigt haben, wir haben auch ihr Handy und ihren Laptop gerettet".
- **Referans:** Der stellvertretende Generalinspekteur D. K. Arya sagte: „Wir haben fünf Personen festgenommen, die die Schweizerin vergewaltigt haben, und ihr Handy und Laptop sichergestellt.“

### flores-devtest-0323  (chrF++ direct 51.3 · pivot 49.4) — direct sayı kaybı: 8

- **Kaynak:** 2010 federal seçimlerinden önce 1.400 kişiyle yapılan ankete göre Avustralya'nın cumhuriyet olmasına karşı çıkanların sayısı 2008'den bu yana yüzde 8 oranında arttı.
- **Direct:** Laut einer Umfrage vor den 2010er Bundestagswahlen, bei der 1.400 Personen befragt wurden, ist die Zahl derjenigen, die gegen eine Republik Australiens sind, seit 2008 um acht Prozent gestiegen.
- **İngilizce ara:** According to a poll of 1,400 people before the 2010 federal election, the number of people opposed to Australia becoming a republic has increased 8 percent since 2008.
- **Pivot:** Laut einer Umfrage von 1.400 Personen vor den Bundestagswahlen 2010 ist die Zahl der Menschen, die sich gegen die Republik Australiens widersetzen, seit 2008 um 8 Prozent gestiegen.
- **Referans:** Von den 1.400 Personen, die vor den Bundeswahlen 2010 befragt wurden, hat der Anteil derjenigen, die sich dagegen aussprechen, dass Australien zur Republik wird, seit 2008 um 8 Prozent zugenommen.

### flores-devtest-0324  (chrF++ direct 61.1 · pivot 48.9) — direct sayı kaybı: 2; pivot sayı kaybı: 2 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Geçici Başbakan Julia Gillard, 2010 federal seçim kampanyası sırasında Kraliçe 2. Elizabeth'in döneminin bitiminde Avustralya'nın bir cumhuriyet haine gelmesi gerektiğine inandığını söyledi.
- **Direct:** Die vorläufige Premierministerin Julia Gillard erklärte während des Wahlkampfes für die 2010er Bundestag, dass sie glaubte, dass Australien gegen die endgültige Amtszeit von Königin Elizabeth II. eine Republik verraten sollte.
- **İngilizce ara:** Interim Prime Minister Julia Gillard said during the 2010 federal election campaign that she believed Australia should be a traitor to a republic at the end of Queen Elizabeth II's term.
- **Pivot:** Interim-Premierministerin Julia Gillard sagte während der Bundestagswahlkampagne 2010 dass sie glaubte, dass Australien am Ende der Amtszeit von Königin Elisabeth II. ein Verräter einer Republik sein sollte.
- **Referans:** Die vorübergehend amtierende Premierministerin Julia Gillard erklärte während des Wahlkampfes für die Bundeswahl 2010, dass ihrer Meinung nach Australien am Ende der Herrschaft von Königin Elizabeth II eine Republik werden sollte.

### flores-devtest-0325  (chrF++ direct 49.7 · pivot 56.1) — pivot sayı kaybı: 34 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Ankete katılanların yüzde 34'ü bu görüşü paylaşarak, Kraliçe II. Elizabeth'in Avustralya'nın son kraliçesi olmasını istiyor.
- **Direct:** 34 Prozent der Befragten möchten, dass Königin Elizabeth II. die letzte Königin von Australien wird.
- **İngilizce ara:** Thirty-four percent of those surveyed share this view, saying they want Queen Elizabeth II to be Australia's last queen.
- **Pivot:** Vierunddreißig Prozent der Befragten teilen diese Meinung und sagen, sie möchten, daß Königin Elisabeth II. die letzte Königin Australiens sei.
- **Referans:** 34 Prozent der Befragten teilen diese Ansicht und wollen, dass Elisabeth II. die letzte australische Monarchin ist.

### flores-devtest-0405  (chrF++ direct 45.2 · pivot 43.7) — direct sayı kaybı: 24, 29; pivot sayı kaybı: 24, 29 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Bunu yazanın kim olduğunu hiçkimsenin tam olarak bilmemesine karşın, yaşamının başlangıcında, büyük parşömen dökümanın (29¾ inçe 24½ inç ölçülerinde) saklanmak amacıyla sarıldığı biliniyor.
- **Direct:** Obwohl niemand genau weiß, wer es geschrieben hat, ist bekannt, dass das große Parchümenschreifen zu Beginn seines Lebens zum Verborgenen geworfen wurde.
- **İngilizce ara:** Although no one knows exactly who wrote it, it is known that at the beginning of its life, the large parchment paper was wrapped for concealment.
- **Pivot:** Obwohl niemand genau weiß, wer es geschrieben hat, ist bekannt, daß das große Pergamentpapier zu Beginn seines Lebens verborgen gehalten wurde.
- **Referans:** Zwar weiß niemand mit Sicherheit, wer es geschrieben hat, es ist allerdings bekannt, dass das große Pergamentdokument (welches 29¾ Zoll x 24½ Zoll misst) zu Beginn seines Lebens zur Aufbewahrung zusammengerollt wurde.

### flores-devtest-0422  (chrF++ direct 46.4 · pivot 45.7) — direct sayı kaybı: 7; pivot sayı kaybı: 7 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Japonlar en büyüğü Honshu olan 7.000 civarında adaya sahiptir ki bu durum, Japonya'yı yeryüzünün en büyük 7. adası yapıyor!
- **Direct:** Die Japaner besitzen etwa 7.000 Inseln, die größte ist Honshu, was Japan zur siebten größten Insel der Welt macht!
- **İngilizce ara:** The Japanese have about 7,000 islands, the largest of which is Honshu, making Japan the seventh largest island on earth!
- **Pivot:** Die Japaner besitzen etwa 7.000 Inseln, von denen die größte Honshu ist, was Japan zur siebten größten Insel der Erde macht!
- **Referans:** Japan besitzt annähernd 7.000 Inseln (von denen Honshu die größte ist), womit Japan die siebtgrößte Insel der Welt ist.

### flores-devtest-0448  (chrF++ direct 41.3 · pivot 43.2) — direct sayı kaybı: 1; pivot sayı kaybı: 1 — adım 1 (kaynak→İngilizce)

- **Kaynak:** 1. Dünya Savaşı’nda savaşın getirdiği dehşet ve zulme tanık olan milletler gelecekte tekrar böyle bir durumla karşı karşıya kalmaktan kaçınmak istediler.
- **Direct:** Die Völker, die die Schrecken und Verfolgung des Krieges im Ersten Weltkrieg erlebt haben, wollten in Zukunft nicht wieder in eine solche Lage geraten.
- **İngilizce ara:** Nations who witnessed the horror and persecution of war in World War I wanted to avoid facing such a situation again in the future.
- **Pivot:** Völker, die im Ersten Weltkrieg den Schrecken und die Verfolgung des Krieges erlebt hatten, wollten sich in Zukunft nicht wieder einer solchen Situation stellen.
- **Referans:** Nach dem Erlebnis der Schrecken und Gräueltaten im Ersten Weltkrieg wollten die Nationen eine weitere solche Situation in der Zukunft vermeiden.

### flores-devtest-0472  (chrF++ direct 52.3 · pivot 51.7) — pivot sayı kaybı: 11 — adım 2 (İngilizce→hedef)

- **Kaynak:** Dehşete düşen Kral On Altıncı Louis, iki küçük çocuğu, (11 yaşındaki Marie Therese ve dört yaşındaki Louis-Charles) Kraliçe Marie Antoinette ve Kralın kız kardeşi Madam Elizabeth kalabalık bir kadın grubu tarafından 6 Ekim 1789 tarihinde zorla Versay'dan Paris'e sürüldü.
- **Direct:** Der entsetzte König Louis XVI., seine zwei kleinen Kinder, die 11-jährige Marie Therese und die vierjährige Louis-Charles), die Königin Marie Antoinette und die Schwester des Königs, Madam Elizabeth, wurden am 6. Oktober 1789 von einer großen Gruppe von Frauen aus Versailles nach Paris gezwungen.
- **İngilizce ara:** Terrified King Louis XVI, his two young children, 11-year-old Marie Therese and 4-year-old Louis-Charles, Queen Marie Antoinette and the King's sister Madam Elizabeth were forcibly driven from Versailles to Paris by a large group of women on 6 October 1789.
- **Pivot:** Schreckter König Ludwig XVI., seine beiden kleinen Kinder, die elfjährige Marie Therese und der vierjährige Louis-Charles, Königin Marie Antoinette und die Königsschwester Madame Elizabeth wurden am 6. Oktober 1789 von einer großen Gruppe von Frauen gezwungen, von Versailles nach Paris zu fahren.
- **Referans:** Der in Panik versetzte König Ludwig der XIV., Königin Marie-Antoinette, ihre beiden kleinen Kinder (die 11 Jahre alte Marie-Therese und der 4 Jahre alte Louis-Charles) sowie die Schwester des Königs, Madame Elisabeth wurden am 6. Oktober 1789 in Versailles von einem Mob aus Marktfrauen zur Rückkehr nach Paris gezwungen.

### flores-devtest-0545  (chrF++ direct 38.4 · pivot 42.6) — direct sayı kaybı: 2; pivot sayı kaybı: 2 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Almanya, 2. Dünya Savaşı'nda ortak düşmandı ve bu da SSCB ile ABD arasında işbirliğine sebep oldu. Savaşın sonunda sistem, süreç ve kültür çatışmaları ülkelerin aralarını açtı.
- **Direct:** Deutschland war im Zweiten Weltkrieg ein gemeinsamer Feind, was zur Kooperation zwischen der Sowjetunion und den USA führte.
- **İngilizce ara:** Germany was a common enemy in World War II, which led to cooperation between the Soviet Union and the United States.
- **Pivot:** Deutschland war im Zweiten Weltkrieg ein gemeinsamer Feind, was zur Zusammenarbeit zwischen der Sowjetunion und den Vereinigten Staaten führte.
- **Referans:** Deutschland war ein gemeinsamer Feind im Zweiten Weltkrieg, was zu einer Zusammenarbeit zwischen der UdSSR und den USA führte. Nach Kriegsende führten der Zusammenprall der Systeme, der Verlauf und die Kultur dazu, dass sich die Länder verfeindeten.

### flores-devtest-0572  (chrF++ direct 55.3 · pivot 69.4) — direct sayı kaybı: 6

- **Kaynak:** Bu belgelereden bir tanesi 9 Temmuz tarihinde New York'ta emrinde bulunan askerlerine okuması için 6 Temmuz'da George Washington'a yollandı. Bir kopya ise 10 Ağustos tarihinde Londra'ya ulaştı.
- **Direct:** Einer dieser Dokumente wurde am 9. Juli in New York an George Washington geschickt, um ihn für seine Soldaten zu lesen, und eine Kopie kam am 10. August in London.
- **İngilizce ara:** One of these documents was sent to George Washington on July 6 to be read by his troops in New York on July 9, and a copy arrived in London on August 10.
- **Pivot:** Einer dieser Dokumente wurde am 6. Juli an George Washington geschickt, um am 9. Juli von seinen Truppen in New York gelesen zu werden, und eine Kopie kam am 10. August in London an.
- **Referans:** Eine wurde am 6. Juli an George Washington geschickt, der es seinen Truppen in New York am 9. Juli vorlesen ließ. Eine Kopie erreichte London am 10. August.

### flores-devtest-0602  (chrF++ direct 46.1 · pivot 49.6) — direct sayı kaybı: 2; pivot sayı kaybı: 2 — adım 1 (kaynak→İngilizce)

- **Kaynak:** DNA'yı ya radyoaktif fosforlu fajda ya da radyoaktif sülfürlü portein fajında işaretleyerek 2 deney yaptılar.
- **Direct:** Zwei Experimente wurden durchgeführt, in denen die DNA entweder in einem radioaktiven Phosphor-Faj oder einem radioaktiven Schwefel-Portein-Faj markiert wurde.
- **İngilizce ara:** They did two experiments marking the DNA in either a radioactive phosphorus faece or a radioactive sulfur portein faece.
- **Pivot:** Sie haben zwei Experimente durchgeführt, in denen die DNA entweder in einem radioaktiven Phosphor-Fäss oder einem radioaktiven Schwefel-Portein-Fäss markiert wurde.
- **Referans:** Sie nahmen zwei Experimente vor, bei denen sie entweder die DNA des Phagen mit radioaktiven Phosphor oder ein Protein im Phagen mit radioaktiven Schwefel markierten.

### flores-devtest-0626  (chrF++ direct 53.6 · pivot 51.8) — direct sayı kaybı: 8; pivot sayı kaybı: 8 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Amazon Nehri yeryüzündeki en uzun ikinci ve en büyük nehirdir. En büyük ikinci nehrin 8 mislinden daha fazla su taşımaktadır.
- **Direct:** Der Amazonas ist der zweitlängste und größte Fluss der Welt. Der zweitgrößte Fluss trägt mehr als acht Millimeter Wasser.
- **İngilizce ara:** The Amazon River is the second longest and largest river on Earth, carrying more than eight million miles of water.
- **Pivot:** Der Amazonas ist der zweitlängste und größte Fluss der Erde und trägt mehr als acht Millionen Meilen Wasser.
- **Referans:** Der Amazonas ist der zweitlängste und der wasserreichste Fluss der Erde. Er führt mehr als achtmal so wie Wasser wie der zweitgrößte Strom.

### flores-devtest-0629  (chrF++ direct 36.3 · pivot 28.0) — pivot sayı kaybı: 3980 — adım 2 (İngilizce→hedef)

- **Kaynak:** Amazon Nehri'nin ana kolu 6,387 km'dir (3,980 mil). Binlerce küçük nehirden su toplar.
- **Direct:** Der Hauptfluss des Amazonas beträgt 6.387 Kilometer (3.980 Meilen) und fließt aus Tausenden von kleinen Flüssen.
- **İngilizce ara:** The main tributary of the Amazon River is 6,387 km (3,980 mi) long, draining thousands of smaller rivers.
- **Pivot:** Der wichtigste Nebenfluss des Amazonasflusses ist 6.387 km lang und fließt Tausende kleinerer Flüsse ab.
- **Referans:** Der Amazonas-Hauptstrom ist 6387 km (3980 Meilen) lang. Es nimmt Wasser von tausenden kleineren Flüssen in sich auf.

### flores-devtest-0761  (chrF++ direct 20.7 · pivot 21.2) — direct sayı kaybı: 30; pivot sayı kaybı: 30 — adım 2 (İngilizce→hedef)

- **Kaynak:** Montevideo, subtropikal iklim bölgesindedir. Yaz aylarında 30°C'nin üzerinde sıcaklıklar yaygın görülür.
- **Direct:** Montevideo befindet sich in einem subtropischen Klima.
- **İngilizce ara:** Montevideo is in a subtropical climate zone. Temperatures of over 30°C are common in summer.
- **Pivot:** Montevideo befindet sich in einer subtropischen Klimazone.
- **Referans:** Montevideo liegt in den Subtropen. In den Sommermonaten sind Temperaturen über +30 °C üblich.

### flores-devtest-0814  (chrF++ direct 39.5 · pivot 50.9) — direct sayı kaybı: 1964

- **Kaynak:** 1964'te oyunlara ev sahipliği yapmış olan Tokyo iki kez yaz olimpiyatlarına ev sahipliği yapan tek Asya kenti olacak.
- **Direct:** Tokyo wird die einzige asiatische Stadt, die die Olympischen Spiele zweimal veranstaltet hat.
- **İngilizce ara:** Tokyo, which hosted the 1964 Games, will be the only Asian city to host the Summer Olympics twice.
- **Pivot:** Tokio, das die Spiele 1964 veranstaltete, wird die einzige asiatische Stadt sein, die die Olympischen Sommerspiele zweimal veranstaltet.
- **Referans:** Tokio wird die einzige asiatische Stadt sein, die zwei olympische Sommerspiele ausgerichtet hat, nachdem sie bereits 1964 Austragungsort der Spiele war.

### flores-devtest-0840  (chrF++ direct 40.8 · pivot 60.4) — direct sayı kaybı: 17000

- **Kaynak:** İçinden seçilebilecek 17.000 adası olan Endonezya'dan bahsedildiğinde Endonezya yemekleri, ülke genelinde bulunan çeşitli bölgesel mutfakları kapsayan genel bir terimdir.
- **Direct:** Indonesische Gerichte sind ein allgemeiner Begriff, der verschiedene regionale Küche umfasst, die sich im ganzen Land befinden.
- **İngilizce ara:** When it comes to Indonesia, which has 17,000 islands to choose from, Indonesian cuisine is a general term that encompasses a variety of regional cuisines found throughout the country.
- **Pivot:** Wenn es um Indonesien geht, die 17.000 Inseln hat, aus denen man wählen kann, ist die indonesische Küche ein allgemeiner Begriff, der eine Vielzahl von regionalen Küchen umfasst, die im ganzen Land zu finden sind.
- **Referans:** Mit einer Auswahl von 17.000 Inseln ist indonesisches Essen ein Überbegriff, der eine große Vielfalt regionaler Küchen umfasst, die im ganzen Land zu finden sind.

### flores-devtest-0915  (chrF++ direct 44.5 · pivot 48.5) — direct sayı kaybı: 1; pivot sayı kaybı: 1 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Bu özellikle okuldan ayrılanlar arasında popülerdir ve eğitimlerinden ödün vermeden üniversiteden önce 1 yıl izin almalarını sağlar.
- **Direct:** Dies ist besonders beliebt für die, die die Schule verlassen, und ermöglicht es ihnen, ein Jahr Urlaub vor dem Studium zu nehmen, ohne ihr Studium aufzugeben.
- **İngilizce ara:** This is especially popular among those who drop out of school and allows them to take a year off before college without giving up their education.
- **Pivot:** Dies ist besonders beliebt bei jenen, die die Schule verlassen und es ihnen ermöglicht, sich ein Jahr frei vor dem College zu nehmen, ohne ihre Ausbildung aufzugeben.
- **Referans:** Das ist besonders bei Schulabsolventen sehr beliebt, da es ihnen ermöglicht, sich vor der Universität ein Jahr frei zu nehmen, ohne dass dabei ihr Studium beeinträchtigt wird.

### flores-devtest-0611  (chrF++ direct 51.0 · pivot 18.0)

- **Kaynak:** Herkes toplumun bir parçası ve ulaşım sistemlerini kullanıyor. Neredeyse herkes ulaşım sistemlerinden şikayet ediyor.
- **Direct:** Jeder ist ein Teil der Gesellschaft und nutzt die Verkehrssysteme. Fast jeder beschwert sich über die Verkehrssysteme.
- **İngilizce ara:** Everybody's part of the community and they're using the transportation system.
- **Pivot:** Alle sind Teil der Gemeinschaft und nutzen das Verkehrssystem.
- **Referans:** Jeder nimmt an der Gesellschaft teil und benutzt Transportsysteme. Fast jeder beklagt sich über die Transportsysteme.x

### flores-devtest-0469  (chrF++ direct 51.4 · pivot 24.2)

- **Kaynak:** Yukarı uçta başlayıp yayı ittirmeniz gerektiği, aşağı ise sap (elinizin yayı tuttuğu yer) kısmından başlayıp yayı çekmeniz gerektiği anlamına gelir.
- **Direct:** Das bedeutet, dass Sie am oberen Ende anfangen und den Bogen schieben, und unten an der Spitze anfangen und den Bogen ziehen.
- **İngilizce ara:** It means you have to start at the upper end and push the arrow, and down you have to start at the edge and pull the arrow.
- **Pivot:** Es bedeutet, Sie müssen am oberen Ende beginnen und den Pfeil drücken, und unten müssen Sie am Rand beginnen und den Pfeil ziehen.
- **Referans:** Aufwärts bedeutet, dass Sie an der Spitze anfangen und den Bogen schieben sollten. Abwärts bedeutet, dass Sie beim Frosch (das ist dort, wo Ihre Hand den Bogen hält) anfangen und den Bogen ziehen.

### flores-devtest-0143  (chrF++ direct 69.1 · pivot 43.1)

- **Kaynak:** Tsunami tehlikesi olmamasına rağmen, bölgede yaşayanlar paniğe kapıldı ve işyerlerini ve evlerini terk etmeye başladı.
- **Direct:** Obwohl es keine Tsunami-Gefahr gab, wurden die Bewohner in der Gegend in Panik geraten und begannen, ihre Arbeitsplätze und Häuser zu verlassen.
- **İngilizce ara:** Although there was no tsunami threat, residents panicked and began to leave their jobs and homes.
- **Pivot:** Obwohl es keine Tsunami-Bedrohung gab, panifizierten die Bewohner und verließen ihre Arbeitsplätze und Häuser.
- **Referans:** Obwohl es keine Tsunami-Gefahr gab, gerieten die Einwohner in Panik und begannen ihre Unternehmen und Häuser zu verlassen.

### flores-devtest-0394  (chrF++ direct 58.0 · pivot 33.1)

- **Kaynak:** Kulenin tepesi tanrı için özel bir tapınaktı.
- **Direct:** Die Spitze des Turms war ein besonderer Tempel für den Gott.
- **İngilizce ara:** The top of the tower was a temple dedicated to the god.
- **Pivot:** Auf der Spitze des Turms befand sich ein Tempel, der dem Gott gewidmet war.
- **Referans:** Die Spitze des Turmes war ein spezielles Heiligtum für den Gott.

### flores-devtest-0731  (chrF++ direct 56.3 · pivot 31.8)

- **Kaynak:** Hong Kong Adası'nın kentsel gelişiminin büyük kısmı, yoğun bir şekilde kuzey kıyısı boyunca geri kazanılan arazilerden edinilmiştir.
- **Direct:** Der Großteil der urbanen Entwicklung von Hong Kong Island stammt aus landwirtschaftlich gewonnenem Land entlang der nördlichen Küste.
- **İngilizce ara:** Much of Hong Kong Island's urban development has been concentrated on reclaimed land along the northern coast.
- **Pivot:** Ein großer Teil der Stadtentwicklung der Insel Hongkong konzentriert sich auf zurückgewinntes Land entlang der nördlichen Küste.
- **Referans:** Der Großteil der Städtebildung von Hong Kong Island ist dicht gedrängt auf neugewonnenem Land entlang der Nordküste.

### flores-devtest-0575  (chrF++ direct 74.1 · pivot 50.3)

- **Kaynak:** İnsanların büyük bir kısmı, tüylerinin bulunması ve uçabilmeleri nedeniyle, onları dinozor olarak görmez.
- **Direct:** Die meisten Menschen sehen sie nicht als Dinosaurier, weil sie ihre Felsen haben und fliegen können.
- **İngilizce ara:** Most people don't see them as dinosaurs because of their feathers and their ability to fly.
- **Pivot:** Die meisten Menschen sehen sie nicht als Dinosaurier wegen ihrer Federn und ihrer Fähigkeit zu fliegen.
- **Referans:** Viele sehen sie nicht als Dinosaurier an, weil sie Federn haben und fliegen können.

### flores-devtest-0778  (chrF++ direct 53.3 · pivot 29.8)

- **Kaynak:** Bunlar, kıyıda sıralanan çok çeşitli dükkanların bulunduğu, bazen kalabalık olan aile plajlarıdır. Yüzmek güvenlidir.
- **Direct:** Dies sind Familienstrände mit einer Vielzahl von Geschäften an der Küste, die manchmal überfüllt sind. Das Schwimmen ist sicher.
- **İngilizce ara:** These are family-owned beaches with a variety of shops on the beach, sometimes crowded. Swimming is safe.
- **Pivot:** Dies sind Familienstrände mit einer Vielzahl von Geschäften am Strand, manchmal überfüllt.
- **Referans:** Es gibt Familienstrände, die manchmal überlaufen sind, mit einer schönen Einkaufspromenade entlang der Küste. Das Schwimmen ist hier sicher.

### flores-devtest-0903  (chrF++ direct 71.9 · pivot 51.1)

- **Kaynak:** Sahneler piramitlerin üzerine yansıtılır ve farklı piramitler aydınlatılır.
- **Direct:** Die Szenen werden auf den Pyramiden reflektiert und die verschiedenen Pyramiden beleuchtet.
- **İngilizce ara:** The scenes are reflected on top of the pyramids and the different pyramids are illuminated.
- **Pivot:** Die Szenen spiegeln sich an der Spitze der Pyramiden wider und die verschiedenen Pyramiden sind beleuchtet.
- **Referans:** Die Szenen werden auf den Pyramiden dargestellt, wobei die verschiedenen Pyramiden beleuchtet werden.

### flores-devtest-0507  (chrF++ direct 32.5 · pivot 87.7)

- **Kaynak:** Diğerlerinin hayvanlar tarafından yetiştirildiği iddia ediliyor. Bazılarının vahşi doğada kendi başlarına yaşadığı söyleniyor.
- **Direct:** Manche wurden von Tieren gezüchtet, andere von selbst in der Wildnis.
- **İngilizce ara:** Others are said to have been raised by animals, and some are said to have lived alone in the wild.
- **Pivot:** Andere sollen von Tieren aufgezogen worden sein, und manche sollen allein in der Wildnis gelebt haben.
- **Referans:** Andere sollen von Tieren aufgezogen worden sein; einige sollen allein in der Wildnis gelebt haben.

### flores-devtest-0813  (chrF++ direct 49.1 · pivot 82.5)

- **Kaynak:** Engelli Olimpiyatları 24 Ağustos ile 5 Eylül 2021 tarihleri ​​arasında yapılacak. Etkinliklerin bazıları Japonya genelindeki diğer konumlarda düzenlenecek.
- **Direct:** Die Paralympischen Spiele werden vom 24. August bis zum 5. September 2021 stattfinden.
- **İngilizce ara:** The Paralympic Games will be held from August 24 to September 5, 2021. Some of the events will be held at other locations across Japan.
- **Pivot:** Die Paralympischen Spiele werden vom 24. August bis zum 5. September 2021 stattfinden. Einige der Veranstaltungen werden an anderen Orten in ganz Japan stattfinden.
- **Referans:** Die Paralympics werden vom 24. August bis 5. September 2021 stattfinden. Einige Veranstaltungen werden an anderen Orten in ganz Japan abgehalten.

### flores-devtest-0443  (chrF++ direct 27.0 · pivot 60.3)

- **Kaynak:** Savaşın başlamasından hemen sonra İngiltere, Almanya'ya deniz ablukası uygulamıştır.
- **Direct:** Kurz nach Beginn des Krieges führte Großbritannien die deutsche Marine ein.
- **İngilizce ara:** Shortly after the outbreak of the war, Britain imposed a naval blockade on Germany.
- **Pivot:** Kurz nach dem Ausbruch des Krieges verhängte Großbritannien eine Schiffsblockade gegen Deutschland.
- **Referans:** Bald nach dem Ausbruch von Kampfhandlungen initiierte Großbritannien eine Seeblockade gegen Deutschland.

### flores-devtest-0308  (chrF++ direct 38.5 · pivot 70.4)

- **Kaynak:** Kuzey Marianalar acil durum yönetimi bürosu, ülkede bildirilen herhangi bir hasar olmadığını söyledi.
- **Direct:** Das Northern Mariana Emergency Management Bureau sagte, dass kein Schaden im Land gemeldet wurde.
- **İngilizce ara:** The Northern Mariana Islands Office of Emergency Management said no damage was reported in the country.
- **Pivot:** Das Büro für Notfallmanagement der nördlichen Marianainseln sagte, dass im Land keine Schäden gemeldet wurden.
- **Referans:** Das Amt für Katastrophenschutz der nördlichen Marianen sagte, dass im Land keine Schäden gemeldet wurden.

### flores-devtest-0226  (chrF++ direct 51.1 · pivot 81.3)

- **Kaynak:** Rock grubu 16 Eylül tarihine kadar Amerika Birleşik Devletleri ve Kanada'da turneye çıkacaktı.
- **Direct:** Die Rockgruppe sollte bis zum 16. September in den USA und Kanada auf Tour gehen.
- **İngilizce ara:** The rock band was scheduled to tour the United States and Canada by September 16.
- **Pivot:** Die Rockband sollte bis zum 16. September in die Vereinigten Staaten und Kanada auf Tournee gehen.
- **Referans:** Die Rockband sollte bis zum 16. September durch die Vereinigten Staaten und Kanada touren.

### flores-devtest-0061  (chrF++ direct 18.0 · pivot 47.5)

- **Kaynak:** Orada bulunan insan sayısı o kadar fazlaydı ki herkesin St. Peter Meydanındaki cenazeye erişmesi mümkün değildi.
- **Direct:** Es gab so viele Menschen, dass nicht jeder die Beerdigung in St. Peter's Square besuchen konnte.
- **İngilizce ara:** There were so many people there that it was not possible for everyone to attend the funeral in St. Peter's Square.
- **Pivot:** Es waren so viele Leute da, dass es nicht für alle möglich war, die Beerdigung auf dem Petersplatz zu besuchen.
- **Referans:** Die Teilnehmerzahl war so groß, dass es nicht allen möglich war, Zugang zur Bestattung auf dem Petersplatz zu erhalten.

### flores-devtest-0269  (chrF++ direct 54.4 · pivot 83.9)

- **Kaynak:** Huhne ve Pryce 16 Şubat'ta Westminster Sulh Ceza Mahkemesi'ne çıkacak.
- **Direct:** Huhne und Pryce gehen am 16. Februar vor das Strafgerichtshof von Westminster.
- **İngilizce ara:** Huhne and Pryce are due to appear at Westminster Conciliation Court on 16 February.
- **Pivot:** Huhne und Pryce sollen am 16. Februar vor dem Westminster Conciliation Court erscheinen.
- **Referans:** Huhne und Pryce sollen am 16. Februar vor dem Westminster Magistrates Court erscheinen.

### flores-devtest-0566  (chrF++ direct 37.1 · pivot 66.2)

- **Kaynak:** Çevreye karşı daha duyarlı yaşamaya başlayabilir, çevrecilik hareketlerine katılabilir, hatta geleceğin sorunlarını biraz olsun azaltabilmek için aktivist bile olabiliriz.
- **Direct:** Wir können anfangen, umweltbewusster zu sein, an Umweltbewegungen teilnehmen oder sogar aktivistisch sein, um die Probleme der Zukunft ein wenig zu reduzieren.
- **İngilizce ara:** We can start to be more environmentally sensitive, we can join environmental movements, we can even become activists to reduce the problems of the future a little bit.
- **Pivot:** Wir können anfangen, umweltfreundlicher zu sein, wir können sich Umweltbewegungen anschließen, wir können sogar Aktivisten werden, um die Probleme der Zukunft ein wenig zu reduzieren.
- **Referans:** Wir können umweltfreundlicher leben, wir können uns der Umweltbewegung anschließen, und wir können sogar Aktivisten werden, um zukünftiges Leid ein wenig zu lindern.

## custom · deu_Latn-tur_Latn

### custom-0039  (chrF++ direct 10.7 · pivot 9.4) — direct sayı kaybı: 6; pivot sayı kaybı: 6 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Der Zuschuss wird für 6 Monate bewilligt.
- **Direct:** Ödül altı aylık bir süre için kabul edilir.
- **İngilizce ara:** The grant is granted for a period of six months.
- **Pivot:** Ödül altı aylık bir süre için verilir.
- **Referans:** Maddi yardım 6 ay boyunca ödenecektir.

### custom-0043  (chrF++ direct 35.6 · pivot 38.7) — direct sayı kaybı: 2; pivot sayı kaybı: 2 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Dann habe ich im 2. Monat die Mindesteinkommensgrenze von 3.600 € erreicht.
- **Direct:** Sonra ikinci ayda en az 3.600 Euro'ya ulaştım.
- **İngilizce ara:** Then, in the second month, I reached the minimum income threshold of €3,600.
- **Pivot:** Sonra, ikinci ayda, 3.600 Euro'luk en düşük gelir eşiğine ulaştım.
- **Referans:** Sonrasında 2. ayda 3.600 Euro’luk en alt gelir sınıra ulaştım.

### custom-0045  (chrF++ direct 25.4 · pivot 33.1) — direct sayı kaybı: 3, 5400; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Dann haben wir im 3. Monat die Mindesteinkommens grenze von 5.400 € erreicht.
- **Direct:** Üçüncü ayda en az 5 bin 400 Euro'ya ulaştık.
- **İngilizce ara:** Then in the third month we reached the minimum income threshold of €5,400.
- **Pivot:** Sonra üçüncü ayda 5.400 €'lık en az gelir eşiğine ulaştık.
- **Referans:** Sonrasında 3. Ayda 5.400 Euro’luk en alt gelir sınırına ulaştık.

### custom-0046  (chrF++ direct 31.5 · pivot 25.3) — direct sayı kaybı: 3; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Also können wir bereits im 3. Monat Kinderzuschlag beantragen.
- **Direct:** Yani üçüncü ayda çocuk yardımına başvurabiliriz.
- **İngilizce ara:** So we can apply for child support as early as the third month.
- **Pivot:** Bu yüzden üçüncü ayın başlarında çocuk desteği için başvuru yapabiliriz.
- **Referans:** Dolayısıyla 3. ayda ek çocuk ödemesine başvurabilirim.

### custom-0098  (chrF++ direct 69.8 · pivot 67.9) — pivot sayı kaybı: 6 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Nachdem ich alle Unterlagen eingereicht habe, kann es noch 6 Wochen dauern, bis der Antrag bearbeitet ist.
- **Direct:** Tüm belgeleri teslim ettikten sonra, başvuru işlenmesi 6 hafta sürebilir.
- **İngilizce ara:** After I have submitted all the documents, it may take another six weeks for the application to be processed.
- **Pivot:** Tüm belgeleri teslim ettikten sonra başvurunun işlenmesi altı hafta sürebilir.
- **Referans:** Tüm belgeleri teslim ettikten sonra, başvurunun işleme alınması 6 hafta daha sürebilir.

### custom-0149  (chrF++ direct 35.3 · pivot 50.4) — pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Für den Anspruch auf Mindestlohn gilt die regelmäßige Verjährungsfrist von 3 Jahren.
- **Direct:** Asgari maaş hakkı için düzenli 3 yıllık süre geçerlidir.
- **İngilizce ara:** The period of limitation of three years shall apply to entitlement to a minimum wage.
- **Pivot:** Asgari ücret hakkı için üç yıllık sınırlama süresi geçerlidir.
- **Referans:** Asgari ücret hakkı için genel zaman aşımı süresi 3 yıldır.

### custom-0150  (chrF++ direct 28.7 · pivot 22.4) — direct sayı kaybı: 3; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Das heißt, innerhalb von 3 Jahren kann ich meinen Anspruch geltend machen und gegebenenfalls Klage einreichen.
- **Direct:** Yani üç yıl içinde hakkımı savunabilirim ve dava açarım.
- **İngilizce ara:** That means within three years, I can assert my claim and, if necessary, file a complaint.
- **Pivot:** Bu, üç yıl içinde iddiamı doğrulayabileceğim ve gerekirse şikayet edebileceğim anlamına gelir.
- **Referans:** Diğer bir deyişle 3 yıl içerisinde hakkımı talep edebilir, gerektiğinde dava açabilirim.

### custom-0224  (chrF++ direct 15.7 · pivot 13.7) — direct üretim sınırı

- **Kaynak:** Vielleicht bekommen Sie vom Arzt/von der Ärztin » ein Rezept für Medikamente oder für Heil- und Hilfsmittel » eine Einweisung ins Krankenhaus DAS REZEPT Wenn Sie Medikamente brauchen, bekommen Sie vom Arzt ein rosafarbenes Rezept, auf dem die Handelsnamen der Medikamente aufgeführt sind.
- **Direct:** Doktorunuzdan  bir ilaç reçetesini veya ilaç ya da yardımcı ilaç reçetesini  bir hastaneye yatırmanızı isteyebilirsiniz  İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK İSAK
- **İngilizce ara:** You may receive a prescription from your doctor  for medicines or for medical supplies  an admission to the hospital  The prescription If you need medicines, you will receive a pink prescription with the trade names of the medicines on it.
- **Pivot:** Doktorunuzdan ilaçlar veya tıbbi malzemeler için reçete alabilirsiniz.
- **Referans:** » Size ilaç veya kürler ve yardımcı gereçler için bir reçete verebilir » Sizi hastaneye sevk edebilir REÇETE İlaca ihtiyacınız olduğunda doktor size üzerinde ilaçların ticari adlarının bulunduğu pembe renkli bir reçete verir.

### custom-0012  (chrF++ direct 69.9 · pivot 24.2)

- **Kaynak:** Wie viel Geld bekomme ich?
- **Direct:** Ne kadar para kazanacağım?
- **İngilizce ara:** How much money do I get?
- **Pivot:** Kaç para alıyorum?
- **Referans:** Ne kadar para alacağım?

### custom-0137  (chrF++ direct 41.8 · pivot 6.3)

- **Kaynak:** Für wen gilt der Mindestlohn nicht?
- **Direct:** Kimler için minimum maaş geçerli değil?
- **İngilizce ara:** Who doesn't get the minimum wage?
- **Pivot:** Kim minimum maaş almıyor?
- **Referans:** Asgari ücret kimler için geçerli değildir?

### custom-0021  (chrF++ direct 83.7 · pivot 53.2)

- **Kaynak:** Es ist wichtig, den Antrag rechtzeitig zu stellen.
- **Direct:** Başvuru zamanında yapılması önemlidir.
- **İngilizce ara:** It is important to submit the application in good time.
- **Pivot:** Başvuruyu zamanında sunmak önemlidir.
- **Referans:** Başvurunun zamanında yapılması önemlidir.

### custom-0163  (chrF++ direct 82.2 · pivot 53.4)

- **Kaynak:** Wo können sich Arbeitgeber informieren?
- **Direct:** İşverenler nerede bilgi alabilir?
- **İngilizce ara:** Where can employers find information?
- **Pivot:** İşverenler bilgiyi nerede bulabilir?
- **Referans:** İşverenler nereden bilgi alabilir?

### custom-0019  (chrF++ direct 54.6 · pivot 27.6)

- **Kaynak:** So früh wie möglich, direkt nach der Geburt des Kindes.
- **Direct:** Çocuk doğduktan hemen sonra mümkün olduğunca erken.
- **İngilizce ara:** As early as possible, right after the baby is born.
- **Pivot:** Olabildiğince erken, bebek doğduktan hemen sonra.
- **Referans:** Bu, çocuğun doğumundan hemen sonra mümkün olduğunca erken yapılmalıdır.

### custom-0145  (chrF++ direct 67.5 · pivot 41.3)

- **Kaynak:** Diese Klage kann ich auch ohne einen Anwalt einreichen.
- **Direct:** Bu davayı avukatım olmadan da verebilirim.
- **İngilizce ara:** I can file this lawsuit without a lawyer.
- **Pivot:** Avukat olmadan dava açarım.
- **Referans:** Bu davayı avukat olmadan da açabilirim.

### custom-0161  (chrF++ direct 85.1 · pivot 60.1)

- **Kaynak:** Das kann mit einer Freiheitsstrafe bis zu fünf Jahren oder mit Geldstrafe bestraft werden.
- **Direct:** Bu, beş yıl kadar hapis cezasına veya para cezasına çarptırılabilir.
- **İngilizce ara:** This is punishable by imprisonment of up to five years or a fine.
- **Pivot:** Bu, beş yıla kadar hapis cezası veya para cezası ile cezalandırılır.
- **Referans:** Bu suç, beş yıla kadar hapis cezasına veya para cezasına çarptırılabilir.

### custom-0115  (chrF++ direct 47.3 · pivot 23.2)

- **Kaynak:** Der Mindestlohn ist also eine Lohn-Untergrenze.
- **Direct:** Yani en az maaş bir maaş sınırıdır.
- **İngilizce ara:** So the minimum wage is a wage threshold.
- **Pivot:** Yani minimum maaş bir maaş eşiğidir.
- **Referans:** Dolayısıyla asgari maaş bir alt maaş sınırıdır.

### custom-0128  (chrF++ direct 60.6 · pivot 93.0)

- **Kaynak:** » Ich habe eine abgeschlossene Berufsausbildung.
- **Direct:** Eğitimimi tamamladım.
- **İngilizce ara:** I have completed vocational training.
- **Pivot:** Mesleki eğitimimi tamamladım.
- **Referans:** » Mesleki eğitimimi tamamladım.

### custom-0044  (chrF++ direct 41.1 · pivot 73.3)

- **Kaynak:** » Als Paar verdienen wir 1.800 € brutto / Monat.
- **Direct:** Bir çift olarak, ayda 1.800 Euro'yu kazandık.
- **İngilizce ara:** As a couple, we earn €1,800 gross per month.
- **Pivot:** Çift olarak ayda 1800 Euro kazanıyoruz.
- **Referans:** » Çift olarak ayda brüt 1.800 Euro kazanıyoruz.

### custom-0162  (chrF++ direct 24.4 · pivot 55.6)

- **Kaynak:** Ich kann mit dem Mindestlohn-Rechner des BMAS ausrechnen, wie hoch mein Stundenlohn ist.
- **Direct:** BMAS'ın minimum maaş hesaplayıcısı ile saatlik maaşımın miktarını hesaplayabilirim.
- **İngilizce ara:** I can use the BMAS minimum wage calculator to calculate my hourly wage.
- **Pivot:** Saatlik maaşımı hesaplamak için BMAS asgari ücret hesaplayıcısını kullanabilirim.
- **Referans:** Saatlik ücretimi öğrenmek için BMAS’nin asgari ücret hesaplama aracını kullanabilirim.

### custom-0225  (chrF++ direct 69.6 · pivot 100.0)

- **Kaynak:** Mit diesem Rezept können Sie die Medikamente in einer Apotheke abholen.
- **Direct:** Bu reçete ile ilaçları bir eczaneye alabilirsiniz.
- **İngilizce ara:** With this prescription, you can pick up your medication at a pharmacy.
- **Pivot:** Bu reçete ile ilaçlarınızı eczaneden alabilirsiniz.
- **Referans:** Bu reçete ile ilaçlarınızı eczaneden alabilirsiniz.

### custom-0242  (chrF++ direct 36.9 · pivot 66.5)

- **Kaynak:** Am Abend, in der Nacht und am Wochenende sind Arztpraxen geschlossen.
- **Direct:** Akşam, gece ve hafta sonları tıbbi ofisler kapalı.
- **İngilizce ara:** In the evening, at night and on weekends, doctors' offices are closed.
- **Pivot:** Akşamları, geceleri ve hafta sonları doktor ofisleri kapalıdır.
- **Referans:** Doktor muayenehaneleri akşamları, geceleri ve hafta sonları kapalıdır.

### custom-0119  (chrF++ direct 42.0 · pivot 71.0)

- **Kaynak:** Wie hoch ist der allgemeine Mindestlohn?
- **Direct:** Genel minimum maaş ne kadar?
- **İngilizce ara:** What is the general minimum wage?
- **Pivot:** Genel asgari ücret nedir?
- **Referans:** Genel asgari ücret ne kadar?

### custom-0084  (chrF++ direct 34.4 · pivot 62.2)

- **Kaynak:** Das Wohngeld ist eine finanzielle Unterstützung für Menschen mit geringem Einkommen.
- **Direct:** Ev parası, düşük gelirli insanlara finansal yardımdır.
- **İngilizce ara:** The housing allowance is a financial support for low-income people.
- **Pivot:** Konut yardımı, düşük gelirli insanlar için finansal bir destektir.
- **Referans:** Kira yardımı, düşük gelirli kişiler için mali bir destektir.

### custom-0171  (chrF++ direct 39.5 · pivot 67.0)

- **Kaynak:** Ausführliche Informationen finde ich auf der Internetseite vom Zoll (Deutsch, English).
- **Direct:** Ayrıntılı bilgiler Gümrük'ten (Almanca, İngilizce) internet sayfasında bulunur.
- **İngilizce ara:** Detailed information can be found on the Customs website (German, English).
- **Pivot:** Detaylı bilgiler Gümrük web sitesinde bulunur (Almanca, İngilizce).
- **Referans:** Detaylı bilgileri gümrüğün web sitesinde bulabilirim (Almanca, İngilizce).

## custom · tur_Latn-deu_Latn

### custom-0022  (chrF++ direct 49.0 · pivot 48.4) — direct sayı kaybı: 6; pivot sayı kaybı: 6 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Çocuk parası geriye dönük olarak 6 aya kadar ödenebilir.
- **Direct:** Das Kindesgeld kann bis zu sechs Monate zurückgezahlt werden.
- **İngilizce ara:** The child fee can be paid back up to six months.
- **Pivot:** Die Kindergebühr kann bis zu sechs Monate zurückgezahlt werden.
- **Referans:** Kindergeld kann für bis zu 6 Monate rückwirkend gezahlt werden.

### custom-0039  (chrF++ direct 31.1 · pivot 32.3) — direct sayı kaybı: 6; pivot sayı kaybı: 6 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Maddi yardım 6 ay boyunca ödenecektir.
- **Direct:** Die finanzielle Unterstützung wird für sechs Monate gezahlt.
- **İngilizce ara:** The financial assistance will be paid for six months.
- **Pivot:** Die Finanzhilfe wird für sechs Monate gezahlt.
- **Referans:** Der Zuschuss wird für 6 Monate bewilligt.

### custom-0043  (chrF++ direct 43.5 · pivot 58.8) — direct sayı kaybı: 2; pivot sayı kaybı: 2 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Sonrasında 2. ayda 3.600 Euro’luk en alt gelir sınıra ulaştım.
- **Direct:** Im zweiten Monat erreichte ich das Mindesteinkommen von 3.600 Euro.
- **İngilizce ara:** Then in the second month, I reached the minimum income threshold of 3,600 euros.
- **Pivot:** Dann erreichte ich im zweiten Monat die Mindesteinkommensschwelle von 3.600 Euro.
- **Referans:** Dann habe ich im 2. Monat die Mindesteinkommensgrenze von 3.600 € erreicht.

### custom-0045  (chrF++ direct 39.3 · pivot 66.8) — direct sayı kaybı: 3; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Sonrasında 3. Ayda 5.400 Euro’luk en alt gelir sınırına ulaştık.
- **Direct:** Im dritten Monat erreichten wir das Mindestinkommen von 5.400 Euro.
- **İngilizce ara:** Then in the third month, we reached the minimum income limit of 5,400 euros.
- **Pivot:** Dann erreichten wir im dritten Monat die Mindesteinkommensgrenze von 5.400 Euro.
- **Referans:** Dann haben wir im 3. Monat die Mindesteinkommens grenze von 5.400 € erreicht.

### custom-0046  (chrF++ direct 39.8 · pivot 37.3) — direct sayı kaybı: 3; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Dolayısıyla 3. ayda ek çocuk ödemesine başvurabilirim.
- **Direct:** Also kann ich im dritten Monat eine zusätzliche Kinderzahlung beantragen.
- **İngilizce ara:** So I can apply for extra child support at the third month.
- **Pivot:** Also kann ich im dritten Monat um zusätzliche Kindergeld beantragen.
- **Referans:** Also können wir bereits im 3. Monat Kinderzuschlag beantragen.

### custom-0098  (chrF++ direct 51.0 · pivot 36.4) — direct sayı kaybı: 6; pivot sayı kaybı: 6 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Tüm belgeleri teslim ettikten sonra, başvurunun işleme alınması 6 hafta daha sürebilir.
- **Direct:** Nachdem alle Dokumente eingereicht wurden, kann es noch sechs Wochen dauern, um Ihren Antrag zu bearbeiten.
- **İngilizce ara:** Once all documents have been submitted, it may take another six weeks for your application to be processed.
- **Pivot:** Nach Vorlage aller Unterlagen kann die Bearbeitung Ihres Antrags noch sechs Wochen dauern.
- **Referans:** Nachdem ich alle Unterlagen eingereicht habe, kann es noch 6 Wochen dauern, bis der Antrag bearbeitet ist.

### custom-0149  (chrF++ direct 25.3 · pivot 24.9) — pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Asgari ücret hakkı için genel zaman aşımı süresi 3 yıldır.
- **Direct:** Die allgemeine Frist für die Mindestlohnung beträgt 3 Jahre.
- **İngilizce ara:** The general time limit for the minimum wage is three years.
- **Pivot:** Die allgemeine Frist für den Mindestlohn beträgt drei Jahre.
- **Referans:** Für den Anspruch auf Mindestlohn gilt die regelmäßige Verjährungsfrist von 3 Jahren.

### custom-0150  (chrF++ direct 37.2 · pivot 33.3) — direct sayı kaybı: 3; pivot sayı kaybı: 3 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Diğer bir deyişle 3 yıl içerisinde hakkımı talep edebilir, gerektiğinde dava açabilirim.
- **Direct:** Mit anderen Worten, ich kann innerhalb von drei Jahren meine Rechte geltend machen, wenn nötig.
- **İngilizce ara:** In other words, he can claim my rights within three years, and I can sue if necessary.
- **Pivot:** Mit anderen Worten, er kann meine Rechte innerhalb von drei Jahren beanspruchen, und ich kann, wenn nötig, verklagen.
- **Referans:** Das heißt, innerhalb von 3 Jahren kann ich meinen Anspruch geltend machen und gegebenenfalls Klage einreichen.

### custom-0159  (chrF++ direct 40.0 · pivot 37.0) — pivot sayı kaybı: 5000 — adım 2 (İngilizce→hedef)

- **Kaynak:** Bu durum oluşursa 5.000 Euro’ya kadar para cezası ödenmelidir.
- **Direct:** Wenn dies der Fall ist, ist eine Geldstrafe von bis zu 5.000 Euro zu zahlen.
- **İngilizce ara:** If this occurs, a fine of up to €5,000 shall be paid.
- **Pivot:** Wenn dies geschieht, wird eine Geldstrafe von bis zu 5 000 € gezahlt.
- **Referans:** Dies kann eine Geldbuße von bis zu 5.000 € nach sich ziehen.

### custom-0257  (chrF++ direct 61.8 · pivot 46.0) — pivot sayı kaybı: 5, 6 — adım 1 (kaynak→İngilizce)

- **Kaynak:** Muayeneler ve aşılar ücretsiz olup bir yaşına kadar daha sık (U1-U5) sonrasında ise her doğum gününde (U6-U9) yapılır.
- **Direct:** Die Untersuchungen und Impfungen sind kostenlos und werden häufiger an jedem Geburtstag (U6-U9) nach einem Alter (U1-U5) durchgeführt.
- **İngilizce ara:** Tests and vaccinations are free and are done more often every birthday (U1-U9) after one year of age.
- **Pivot:** Tests und Impfungen sind kostenlos und werden nach einem Jahr häufiger jeden Geburtstag (U1-U9) durchgeführt.
- **Referans:** Die Untersuchungen und Impfungen sind kostenlos und werden im ersten Lebensjahr häufiger angeboten (U1-U5) und dann immer zum Geburtstag (U6-U9).

### custom-0024  (chrF++ direct 62.0 · pivot 23.6)

- **Kaynak:** Örnek olarak, eğer bir başvuru yapmamış olsaydım durum bu şekilde olacaktı.
- **Direct:** Zum Beispiel, wenn ich keinen Antrag gestellt hätte, wäre es so.
- **İngilizce ara:** For example, if I hadn't filed an application, it would have been like this.
- **Pivot:** Wenn ich beispielsweise keine Bewerbung eingereicht hätte, wäre es so gewesen.
- **Referans:** Das ist zum Beispiel der Fall, wenn ich keinen Antrag gestellt hatte.

### custom-0097  (chrF++ direct 59.6 · pivot 26.4)

- **Kaynak:** Destek, genellikle 12 ay için onaylanmaktadır.
- **Direct:** Die Unterstützung wird in der Regel für 12 Monate genehmigt.
- **İngilizce ara:** Support is generally approved for 12 months.
- **Pivot:** Die Unterstützung wird im Allgemeinen für eine Dauer von 12 Monaten genehmigt.
- **Referans:** Der Zuschuss wird in der Regel für 12 Monate bewilligt.

### custom-0006  (chrF++ direct 83.9 · pivot 51.3)

- **Kaynak:** » Çocuğum 18 yaşından küçük ve Almanya’da yaşıyor.
- **Direct:** Mein Kind ist jünger als 18 Jahre und lebt in Deutschland.
- **İngilizce ara:** My child is under 18 and lives in Germany.
- **Pivot:** Mein Kind ist unter 18 und lebt in Deutschland.
- **Referans:** » Mein Kind ist jünger als 18 Jahre und wohnt in Deutschland.

### custom-0238  (chrF++ direct 64.2 · pivot 32.2)

- **Kaynak:** » İlaçları çocukların ulaşamayacağı şekilde saklayın.
- **Direct:** Speichern Sie die Medikamente so, dass Kinder sie nicht bekommen können.
- **İngilizce ara:** Keep medicines out of the reach of children.
- **Pivot:** Halten Sie Medikamente außer Reichweite von Kindern.
- **Referans:** » Bewahren Sie Medikamente so auf, dass Kinder sie nicht erreichen können.

### custom-0194  (chrF++ direct 75.0 · pivot 44.8)

- **Kaynak:** Bu broşür Almanca, Arapça, İngilizce, Fransızca, Kürtçe, Farsça, Rusça ve Türkçe dillerinde mevcuttur.
- **Direct:** Diese Broschüre ist in Deutsch, Arabisch, Englisch, Französisch, Kurdisch, Persisch, Russisch und Türkisch verfügbar.
- **İngilizce ara:** This brochure is available in German, Arabic, English, French, Kurdish, Persian, Russian, and Turkish.
- **Pivot:** Diese Broschüre ist in deutscher, arabischer, englischer, französischer, kurdischer, persischer, russischer und türkischer Sprache erhältlich.
- **Referans:** Diese Broschüre gibt es in den Sprachen Deutsch, Arabisch, Englisch, Französisch, Kurdisch, Persisch (Farsi), Russisch und Türkisch.

### custom-0254  (chrF++ direct 86.3 · pivot 57.0)

- **Kaynak:** Danışmanlık hizmeti ücretsizdir ve isteğe göre anonim olarak da gerçekleşebilir.
- **Direct:** Der Beratungsdienst ist kostenlos und kann auf Wunsch anonym erfolgen.
- **İngilizce ara:** The consultation service is free of charge and can also take place anonymously if desired.
- **Pivot:** Der Beratungsdienst ist kostenlos und kann bei Wunsch auch anonym durchgeführt werden.
- **Referans:** Die Beratung ist kostenlos und kann auf Wunsch anonym erfolgen.

### custom-0018  (chrF++ direct 47.7 · pivot 20.1)

- **Kaynak:** Ne zaman başvuru yapabilirim?
- **Direct:** Wann kann ich einen Antrag stellen?
- **İngilizce ara:** When can I apply?
- **Pivot:** Wann kann ich mich bewerben?
- **Referans:** Wann stelle ich den Antrag?

### custom-0002  (chrF++ direct 78.2 · pivot 50.8)

- **Kaynak:** Familienkasse der Bundesagentur für Arbeit (Federal İş Ajansı Aile Kasası) bu konuda yetkili kurumdur.
- **Direct:** Die Familienkasse der Bundesagentur für Arbeit ist das zuständige Organ.
- **İngilizce ara:** The Bundesagentur für Arbeit (Federal Employment Agency Family Fund) is the competent body for this purpose.
- **Pivot:** Die Bundesagentur für Arbeit (Federal Employment Agency Family Fund) ist hierfür zuständig.
- **Referans:** Zuständig ist die Familienkasse der Bundesagentur für Arbeit.

### custom-0188  (chrF++ direct 27.7 · pivot 76.1)

- **Kaynak:** Kaçak çalışma sigortalı değildir.
- **Direct:** Es gibt keine Arbeitsversicherung für Flüchtlinge.
- **İngilizce ara:** Escape work is uninsured.
- **Pivot:** Die Fluchtarbeit ist nicht versichert.
- **Referans:** Schwarzarbeit ist nicht versichert.

### custom-0113  (chrF++ direct 70.1 · pivot 100.0)

- **Kaynak:** Asgari maaş yasal olarak düzenlenmiştir.
- **Direct:** Das Mindestgehalt ist gesetzlich geregelt.
- **İngilizce ara:** The minimum wage is legally regulated.
- **Pivot:** Der Mindestlohn ist gesetzlich geregelt.
- **Referans:** Der Mindestlohn ist gesetzlich geregelt.

### custom-0112  (chrF++ direct 26.0 · pivot 53.5)

- **Kaynak:** Asgari maaş, iş için kazanılması geçen en düşük maaştır.
- **Direct:** Das Mindestgehalt ist das Mindestgehalt, das man für eine Arbeit verdient hat.
- **İngilizce ara:** The minimum wage is the minimum wage earned for work.
- **Pivot:** Der Mindestlohn ist der für die Arbeit verdiente Mindestlohn.
- **Referans:** Der Mindestlohn ist der niedrigste Lohn, der für die Arbeit bezahlt werden muss.

### custom-0115  (chrF++ direct 33.5 · pivot 59.2)

- **Kaynak:** Dolayısıyla asgari maaş bir alt maaş sınırıdır.
- **Direct:** Das Mindestgehalt ist also ein Mindestgehalt.
- **İngilizce ara:** So the minimum wage is a minimum wage limit.
- **Pivot:** Der Mindestlohn ist also ein Mindestlohnlimit.
- **Referans:** Der Mindestlohn ist also eine Lohn-Untergrenze.

### custom-0186  (chrF++ direct 30.2 · pivot 52.8)

- **Kaynak:** » İşveren sömürücü koşullar altında işçi çalıştırıyor.
- **Direct:** Der Arbeitgeber stellt Arbeitskräfte unter ausnutzenden Bedingungen zur Arbeit.
- **İngilizce ara:** The employer employs the worker in exploitative conditions.
- **Pivot:** Der Arbeitgeber beschäftigt den Arbeitnehmer unter ausbeuterischen Bedingungen.
- **Referans:** » Der Auftraggeber beschäftigt Personen zu ausbeuterischen Arbeitsbedingungen.

### custom-0082  (chrF++ direct 39.7 · pivot 62.2)

- **Kaynak:** Adres, banka bilgileri, dernek üyeliği vb.
- **Direct:** Adresse, Bankinformationen, Vereinsmitgliedschaft usw.
- **İngilizce ara:** Address, bank details, membership of the association, etc.
- **Pivot:** Adresse, Bankdaten, Mitgliedschaft im Verein usw.
- **Referans:** Anschrift, Bankverbindung, Mitgliedschaft im Verein usw.

### custom-0011  (chrF++ direct 53.4 · pivot 75.5)

- **Kaynak:** Eğer yukarıdaki şartları karşılıyorsam, evet başvurabilirim.
- **Direct:** Wenn ich die vorstehenden Voraussetzungen erfüllen kann, ja, ich kann mich bewerben.
- **İngilizce ara:** If I meet the above conditions, yes, I can apply.
- **Pivot:** Wenn ich die oben genannten Voraussetzungen erfüllen kann, kann ich mich bewerben.
- **Referans:** Ja, wenn ich die oben genannten Voraussetzungen erfülle.
