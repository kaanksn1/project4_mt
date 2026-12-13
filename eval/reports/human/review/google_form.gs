// Kişi 5 — kör A/B değerlendirme formu (otomatik üretildi: eval/gform.py build).
// Kullanım: script.google.com → Yeni proje → bu dosyanın tamamını yapıştır →
// createForm işlevini seç → Çalıştır → izin ver. Günlükte iki bağlantı çıkar:
// değerlendiriciye yalnızca DOLDURMA bağlantısını gönder.
const SPEC = {
 "title": "\u00c7eviri inceleme formu (ek, 40 soru)",
 "description": "Merhaba! Bu ikinci ve k\u0131sa form: 40 soru. Her soruda bir kaynak c\u00fcmle ve iki makine \u00e7evirisi (A ve B) var. Kaynak c\u00fcmlenin ANLAMINI hangi \u00e7evirinin daha do\u011fru aktard\u0131\u011f\u0131n\u0131 se\u00e7in.\n\n\u2022 A veya B: biri daha do\u011fruysa (fark k\u00fc\u00e7\u00fck olsa da)\n\u2022 Berabere: ikisi de ayn\u0131 derecede iyi ya da ayn\u0131 derecede k\u00f6t\u00fcyse\n\u2022 Emin de\u011filim: c\u00fcmleyi tam anlayamad\u0131ysan\u0131z ya da karar veremediyseniz\n\nAk\u0131c\u0131l\u0131ktan \u00f6nce anlama bak\u0131n: say\u0131lar, olumsuzluk, kimin kime ne yapt\u0131\u011f\u0131, isimler.\n\nKurallar: c\u00fcmleleri \u00e7eviri ara\u00e7lar\u0131na veya yapay zek\u00e2 sohbet botlar\u0131na vermeyin. Tek bir kelime i\u00e7in s\u00f6zl\u00fc\u011fe bakabilirsiniz. Formu tek ba\u015f\u0131n\u0131za doldurun.\n\nA ve B'nin hangi sistemden geldi\u011fi bilerek gizlenmi\u015ftir; s\u0131ra her soruda kar\u0131\u015f\u0131kt\u0131r.",
 "notes_title": "Notlar (iste\u011fe ba\u011fl\u0131)",
 "notes_help": "Bir gerek\u00e7e yazmak isterseniz soru koduyla yaz\u0131n, her not ayr\u0131 sat\u0131ra. \u00d6rnek:\n1-07: B'de olumsuzluk kaybolmu\u015f",
 "pages": [
  {
   "title": "B\u00f6l\u00fcm 1: Genel c\u00fcmleler, Almanca \u2192 T\u00fcrk\u00e7e",
   "help": "Kaynak c\u00fcmle soru ba\u015fl\u0131\u011f\u0131nda, iki \u00e7eviri alt\u0131nda (A ve B).",
   "items": [
    {
     "title": "1-01. Kaynak: Doch viele Dinge an V\u00f6geln sehen immer noch wie bei einem Dinosaurier aus.",
     "help": "A)  Ama ku\u015flar hakk\u0131nda bir\u00e7ok \u015fey hala bir dinozor gibi g\u00f6r\u00fcn\u00fcyor.\n\nB)  Ama ku\u015flar hakk\u0131nda bir\u00e7ok \u015fey hala dinozorlara benziyor.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-02. Kaynak: Es gibt nat\u00fcrlich christlich-theologische Erkl\u00e4rungen f\u00fcr diese Tradition, aber es k\u00f6nnte sich durchaus auch um ein vorchristliches Fr\u00fchlings- und Fruchtbarkeitsritual handeln.",
     "help": "A)  Elbette, bu gelenek i\u00e7in H\u0131ristiyan-teolojik a\u00e7\u0131klamalar vard\u0131r, ama bu H\u0131ristiyanl\u0131k \u00f6ncesi bir bahar ve do\u011furganl\u0131k t\u00f6reni olabilir.\n\nB)  Elbette, bu gelenek i\u00e7in H\u0131ristiyan teolojik a\u00e7\u0131klamalar vard\u0131r, ama bu H\u0131ristiyanl\u0131k \u00f6ncesi bir bahar ve do\u011furganl\u0131k rit\u00fceli olabilir.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-03. Kaynak: Die angegebenen Geschwindigkeitsbegrenzungen sind merklich niedriger als in den vorhergehenden und nachfolgenden Abschnitten - in der Regel 35-40 mph (56-64 km/h) - und ihre strikte Einhaltung ist noch wichtiger als sonst.",
     "help": "A)  Belirtilen h\u0131z s\u0131n\u0131rlar\u0131, \u00f6nceki ve sonraki b\u00f6l\u00fcmlere k\u0131yasla \u00f6nemli \u00f6l\u00e7\u00fcde daha d\u00fc\u015f\u00fckt\u00fcr - genellikle 35-40 mph (56-64 km/h) - ve onlar\u0131n s\u0131k\u0131 izlenimi normalden daha da \u00f6nemlidir.\n\nB)  G\u00f6sterilen h\u0131z s\u0131n\u0131rlar\u0131, \u00f6n\u00fcm\u00fczdeki ve sonraki b\u00f6l\u00fcmlerden olduk\u00e7a d\u00fc\u015f\u00fckt\u00fcr -genellikle 35-40 mph (56-64 km/h) - ve onlar\u0131n s\u0131k\u0131 takip edilmesi normalden daha \u00f6nemlidir.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-04. Kaynak: Die wichtigste Religion in Moldawien ist die christlich-orthodoxe.",
     "help": "A)  Moldova'da ana din H\u0131ristiyan Ortodoksluk.\n\nB)  Moldova'da en \u00f6nemli din Hristiyan Ortodoksluk.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-05. Kaynak: Viele \u00fcbliche Formate (die APS-Formatfamilie, zum Beispiel) haben genau dasselbe oder ein sehr \u00e4hnliches Seitenverh\u00e4ltnis.",
     "help": "A)  Bir\u00e7ok yayg\u0131n bi\u00e7im (\u00f6rne\u011fin APS bi\u00e7im ailesi) tam olarak ayn\u0131 veya \u00e7ok benzer bir sayfa oran\u0131na sahiptir.\n\nB)  Bir\u00e7ok yayg\u0131n format (\u00f6rne\u011fin APS bi\u00e7im ailesi) tam olarak ayn\u0131 veya \u00e7ok benzer yan oranlara sahiptir.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-06. Kaynak: Im Land Kanaan gab es keine gro\u00dfen W\u00e4lder, so dass Holz extrem teuer war.",
     "help": "A)  Kenan diyar\u0131nda b\u00fcy\u00fck ormanlar yoktu, bu nedenle odun \u00e7ok pahal\u0131yd\u0131.\n\nB)  Kenan diyar\u0131nda b\u00fcy\u00fck orman yoktu, bu y\u00fczden ah\u015fap \u00e7ok pahal\u0131yd\u0131.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-07. Kaynak: Jeder nimmt an der Gesellschaft teil und benutzt Transportsysteme. Fast jeder beklagt sich \u00fcber die Transportsysteme.x",
     "help": "A)  Herkes topluma kat\u0131l\u0131yor ve ula\u015f\u0131m sistemlerini kullan\u0131yor.\n\nB)  Herkes topluma kat\u0131l\u0131r ve ula\u015f\u0131m sistemlerini kullan\u0131r.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-08. Kaynak: Wenn f\u00fcr das Land, das Sie besuchen werden, ein Reisehinweis ausgegeben wird, kann Ihre Reisekrankenversicherung oder Reiser\u00fccktrittsversicherung betroffen sein.",
     "help": "A)  Ziyaret edece\u011finiz \u00fclke i\u00e7in bir seyahat kart\u0131 \u00e7\u0131kar\u0131l\u0131rsa, seyahat sa\u011fl\u0131k sigortan\u0131z veya seyahat geri d\u00f6n\u00fc\u015f sigortan\u0131z etkilenebilir.\n\nB)  Ziyaret edece\u011finiz \u00fclke i\u00e7in seyahat belgesi \u00e7\u0131kar\u0131l\u0131rsa, seyahat sa\u011fl\u0131k sigortan\u0131z veya seyahat \u00e7ekme sigortan\u0131z etkilenebilir.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-09. Kaynak: Das Betrachten der Kirschbl\u00fcten, bekannt als Hanami, ist seit dem 8. Jahrhundert Teil der japanischen Kultur.",
     "help": "A)  Hanami olarak bilinen kiraz \u00e7i\u00e7eklerini g\u00f6zlemlemek, 8. y\u00fczy\u0131ldan beri Japon k\u00fclt\u00fcr\u00fcn\u00fcn bir par\u00e7as\u0131 olmu\u015ftur.\n\nB)  Hanami olarak bilinen kiraz \u00e7i\u00e7eklerine bakmak 8. y\u00fczy\u0131ldan beri Japon k\u00fclt\u00fcr\u00fcn\u00fcn bir par\u00e7as\u0131d\u0131r.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "1-10. Kaynak: Der LKW-Fahrer, der 64 Jahre alt ist, wurde bei dem Unfall nicht verletzt.",
     "help": "A)  Kamyonun 64 ya\u015f\u0131ndaki \u015fof\u00f6r\u00fc kazada yaralanmad\u0131.\n\nB)  64 ya\u015f\u0131ndaki kamyon s\u00fcr\u00fcc\u00fcs\u00fc kazada yaralanmad\u0131.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    }
   ],
   "notes": true
  },
  {
   "title": "B\u00f6l\u00fcm 2: Genel c\u00fcmleler, T\u00fcrk\u00e7e \u2192 Almanca",
   "help": "Kaynak c\u00fcmle soru ba\u015fl\u0131\u011f\u0131nda, iki \u00e7eviri alt\u0131nda (A ve B).",
   "items": [
    {
     "title": "2-01. Kaynak: Gariptir, burada cep telefonu sinyalleri rotan\u0131n di\u011fer k\u0131s\u0131mlar\u0131ndan, mesela Pennyslvania Wilds'dan, daha g\u00fc\u00e7l\u00fcd\u00fcr.",
     "help": "A)  Seltsamerweise sind die Mobilfunksignale hier st\u00e4rker als andere Teile der Route, wie die Pennyslvania Wilds.\n\nB)  Es ist seltsam, dass die Mobilfunksignale hier st\u00e4rker sind als auf anderen Strecken, wie dem Pennyslvania Wilds.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-02. Kaynak: Acil kurtarma birimi, \u015fof\u00f6r\u00fc, k\u0131rm\u0131z\u0131 renkli Audi TT'den \u00e7\u0131kar\u0131rken, kazan\u0131n ger\u00e7ekle\u015fti\u011fi yol ge\u00e7ici olarak kapat\u0131ld\u0131.",
     "help": "A)  W\u00e4hrend der Rettungseinheit den Fahrer aus dem roten Audi TT entfernt, wurde die Stra\u00dfe, auf der der Unfall stattfand, vor\u00fcbergehend geschlossen.\n\nB)  Die Nothilfepersonal entfernte den Fahrer aus dem rotfarbigen Audi TT, w\u00e4hrend die Stra\u00dfe, auf der der Unfall stattfand, vor\u00fcbergehend geschlossen wurde.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-03. Kaynak: Mekik \u00fczerindeki kameralardan biri kalk\u0131\u015ftan yakla\u015f\u0131k 3 dakika sonra, yal\u0131t\u0131m i\u00e7in kullan\u0131lan k\u00f6p\u00fc\u011f\u00fcn bir\u00e7ok par\u00e7as\u0131n\u0131n yak\u0131t deposundan koptu\u011funu g\u00f6sterdi.",
     "help": "A)  Eine der Kameras des Shuttles zeigte, dass ungef\u00e4hr drei Minuten nach dem Start viele Teile des f\u00fcr die Isolierung verwendeten Schaums aus dem Brennstoffbeh\u00e4lter leckten.\n\nB)  Etwa drei Minuten nach dem Start zeigte eine Kamera auf dem Shuttle, dass viele Teile des Insulationsschaums aus dem Treibstofflager herausgegangen waren.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-04. Kaynak: \u0130nsanlara tek s\u00f6yledi\u011fim \u015fey \u015fu: \"bize bizim size davrand\u0131\u011f\u0131m\u0131z gibi davran\u0131n\".",
     "help": "A)  Ich sage den Leuten nur: \"Treibt uns so wie wir euch behandeln\".\n\nB)  Alles, was ich den Leuten sage, ist: \"Tut uns, wie wir euch tun\".",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-05. Kaynak: \u0130nternette yap\u0131lan 'D\u00fc\u015fman \u00e7evre rotas\u0131' aramas\u0131 muhtemelen yerel bir \u015firketin adresini sa\u011flayacakt\u0131r.",
     "help": "A)  Eine Online-Suche nach \"Feinds Umlaufbahn\" wird wahrscheinlich die Adresse eines lokalen Unternehmens liefern.\n\nB)  Eine Online-Suche nach den \"Feindstrecken\" wird wahrscheinlich die Adresse eines lokalen Unternehmens geben.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-06. Kaynak: Okul gezileri, t\u00fcm s\u0131n\u0131flar\u0131n \u00f6nemli bir par\u00e7as\u0131d\u0131r. \u00d6\u011fretmenler \u00e7o\u011fu zaman \u00f6\u011frencilerini otob\u00fcs yolculu\u011funun m\u00fcmk\u00fcn olmad\u0131\u011f\u0131 yerlere g\u00f6t\u00fcrmeye bay\u0131l\u0131r.",
     "help": "A)  Schulreisen sind ein wichtiger Bestandteil aller Klassen. Lehrer lieben es oft, ihre Sch\u00fcler dorthin zu bringen, wo die Busfahrt nicht m\u00f6glich ist.\n\nB)  Schulreisen sind ein wichtiger Bestandteil aller Klassen, und Lehrer nehmen ihre Sch\u00fcler oft gerne an Orte mit, wo es nicht m\u00f6glich ist, mit dem Bus zu reisen.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-07. Kaynak: \u00c7ok say\u0131da rehine kurtar\u0131l\u0131rken \u015fimdiye kadar en az alt\u0131 ki\u015finin hayat\u0131n\u0131 kaybetti\u011fi de do\u011fruland\u0131.",
     "help": "A)  Es wurde best\u00e4tigt, dass zumindest sechs Menschen das Leben verloren haben, w\u00e4hrend zahlreiche Gefangene gerettet wurden.\n\nB)  Mindestens sechs Menschen sind tot, w\u00e4hrend viele Geiseln gerettet wurden.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-08. Kaynak: Ara\u015ft\u0131rmas\u0131, hormon uygulan\u0131rsa bebe\u011fin fetal akci\u011fer olgunla\u015fmas\u0131n\u0131 h\u0131zland\u0131raca\u011f\u0131n\u0131 g\u00f6sterdi.",
     "help": "A)  Ihre Forschung zeigte, dass die Verwendung des Hormons die Reifung der Lunge des F\u00f6tus beschleunigen w\u00fcrde.\n\nB)  Seine Forschung hat gezeigt, dass ein Hormon die Reifung der fetalen Lunge beschleunigt.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-09. Kaynak: Ge\u00e7imlik tar\u0131m, en fazla verimi elde etmek i\u00e7in ekolojik b\u00f6lgeye mahsus korunmu\u015f tohumlar\u0131n ve mahsul rotasyonu veya di\u011fer g\u00f6rece basit y\u00f6ntemlerin kullan\u0131ld\u0131\u011f\u0131 basit ve \u00e7o\u011funlukla organik bir sistemdir.",
     "help": "A)  Nachhaltige Landwirtschaft ist ein einfaches und oft organisches System, in dem die Ernte umdrehen oder andere relativ einfache Methoden verwendet werden, um die maximale Ertragskraft von gesch\u00fctzten Samen und Pflanzen, die f\u00fcr die \u00f6kologische Region spezifisch sind, zu erreichen.\n\nB)  Nachhaltige Landwirtschaft ist ein einfaches und meist organisches System, bei dem \u00f6kologisch gesch\u00fctzte Samen und Ernte oder andere relativ einfache Methoden verwendet werden, um maximale Ertr\u00e4ge zu erzielen.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "2-10. Kaynak: Belgenin en eski kopyalar\u0131, hala var oldu\u011fu bilinen 25 Dunlap bro\u015f\u00fcrd\u00fcr. Geriye hi\u00e7 orijinal el yaz\u0131s\u0131 versiyonu kalmam\u0131\u015ft\u0131r.",
     "help": "A)  Die fr\u00fchesten Kopien des Dokuments sind 25 Dunlap Brosch\u00fcren, von denen bekannt ist, da\u00df sie noch existieren.\n\nB)  Die \u00e4ltesten Kopien des Dokuments sind die 25 Dunlap Brosch\u00fcren, von denen bekannt ist, dass sie noch existieren.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    }
   ],
   "notes": true
  },
  {
   "title": "B\u00f6l\u00fcm 3: Kamu hizmeti metinleri, Almanca \u2192 T\u00fcrk\u00e7e",
   "help": "Kaynak c\u00fcmle soru ba\u015fl\u0131\u011f\u0131nda, iki \u00e7eviri alt\u0131nda (A ve B).",
   "items": [
    {
     "title": "3-01. Kaynak: Zust\u00e4ndig ist die Wohngeldbeh\u00f6rde der Stadt oder Gemeinde, in der die Wohnung liegt.",
     "help": "A)  Evin bulundu\u011fu \u015fehrin veya belediyenin konut y\u00f6netimi yetkilidir.\n\nB)  Daire bulundu\u011fu \u015fehrin veya belediyenin konut makam\u0131 sorumludur.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-02. Kaynak: Es gibt Momente, da haben Eltern Zweifel, ob sich ihr Kind normal entwickelt \u2013 weil es zum Beispiel zu sp\u00e4t oder zu wenig spricht, sich anders als Gleichaltrige bewegt, nicht zuh\u00f6rt, unruhig ist, wenig spielt, kaum auf Ansprache oder Anl\u00e4cheln reagiert oder auch dem Lerntempo im Kindergarten oder in der Schule nicht gewachsen ist.",
     "help": "A)  Anne babalar\u0131n \u00e7ocuklar\u0131n\u0131n normal bir \u015fekilde geli\u015fip geli\u015fmeyece\u011finden \u015f\u00fcpheye d\u00fc\u015ft\u00fckleri zamanlar vard\u0131r. \u00d6rne\u011fin, \u00e7ocuk \u00e7ok ge\u00e7 konu\u015fuyor ya da \u00e7ok az konu\u015fuyor, ya\u015f\u0131tlar\u0131ndan farkl\u0131 hareket ediyor, dinlemiyor, huzursuz, \u00e7ok az oyun oynuyor, konu\u015fmaya ya da g\u00fcl\u00fcmsemeye pek yan\u0131t vermiyor ya da okulda ya da bak\u0131c\u0131l\u0131k okulunda \u00f6\u011frenme h\u0131z\u0131na ayak uyduramad\u0131.\n\nB)  Bazen ebeveynler \u00e7ocu\u011funun normal bir \u015fekilde geli\u015fip geli\u015fmeyece\u011finden \u015f\u00fcphe eder. \u00d6rne\u011fin \u00e7ok ge\u00e7 ya da \u00e7ok az konu\u015fur, ya\u015f\u0131tlar\u0131ndan farkl\u0131 hareket eder, dinlemez, huzursuz olur, \u00e7ok az oynar, konu\u015fmaya ya da g\u00fcl\u00fcmsemeye pek tepki vermez ya da okulda ya da bak\u0131c\u0131l\u0131k okulunda \u00f6\u011frenme h\u0131z\u0131na yeti\u015fmez.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-03. Kaynak: Wenn es medizinisch notwendig ist, werden Sie zu einem Spezialisten (= Facharzt/ Fach\u00e4rztin) weitergeschickt (\u201e\u00fcberwiesen\u201c).",
     "help": "A)  E\u011fer t\u0131bbi gerek\u00e7e varsa, bir uzman (= uzman hekim/ uzman hekim) taraf\u0131ndan y\u00f6nlendirilirsiniz ( y\u00f6nlendirilir).\n\nB)  E\u011fer t\u0131bbi a\u00e7\u0131dan gerekirse, bir uzman (= uzman / uzman) taraf\u0131ndan y\u00f6nlendirileceksiniz.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-04. Kaynak: Wenn ich die Vorrausetzungen f\u00fcr den Mindestlohn erf\u00fclle, aber mein Arbeitgeber mir weniger bezahlt, dann kann ich meinen Arbeitgeber darauf hinweisen, dass er den Mindestlohn bezahlen muss.",
     "help": "A)  E\u011fer minimum maa\u015f \u015fartlar\u0131n\u0131 yerine getirirsem ama i\u015fverenim bana daha az para \u00f6derse, i\u015fverenime en az maa\u015f\u0131n\u0131 \u00f6demesi gerekti\u011fini s\u00f6yleyebilirim.\n\nB)  E\u011fer minimum maa\u015f \u015fartlar\u0131na uymu\u015fsam ama i\u015fverenim bana daha az para veriyorsa, i\u015fverenime minimum maa\u015f\u0131n \u00f6denmesi gerekti\u011fini g\u00f6sterebilirim.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-05. Kaynak: Das kann mit einer Freiheitsstrafe bis zu f\u00fcnf Jahren oder mit Geldstrafe bestraft werden.",
     "help": "A)  Bu, be\u015f y\u0131la kadar hapis cezas\u0131 veya para cezas\u0131 ile cezaland\u0131r\u0131l\u0131r.\n\nB)  Bu, be\u015f y\u0131l kadar hapis cezas\u0131na veya para cezas\u0131na \u00e7arpt\u0131r\u0131labilir.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-06. Kaynak: Hinweis: Alle Rechnungen und Belege sollte ich aufbewahren, denn die Beh\u00f6rden d\u00fcrfen \u00fcberpr\u00fcfen, ob ich das Geld f\u00fcr mein Kind richtig verwendet habe.",
     "help": "A)  Not: T\u00fcm faturalar\u0131 ve belgeleri saklamam gerekiyor \u00e7\u00fcnk\u00fc yetkililer \u00e7ocu\u011fum i\u00e7in paran\u0131n do\u011fru \u015fekilde kullan\u0131ld\u0131\u011f\u0131n\u0131 kontrol edebilirler.\n\nB)  Not: T\u00fcm faturalar\u0131 ve belgeleri saklamal\u0131y\u0131m, \u00e7\u00fcnk\u00fc yetkililer paran\u0131n \u00e7ocu\u011fum i\u00e7in do\u011fru \u015fekilde kullan\u0131ld\u0131\u011f\u0131n\u0131 kontrol edebilirler.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-07. Kaynak: \u00bb Der Auftraggeber besch\u00e4ftigt unerlaubt eine*n Ausl\u00e4nder*in, zum Beispiel bei fehlender Aufenthaltserlaubnis.",
     "help": "A)  M\u00fc\u015fteri, \u00f6rne\u011fin oturma izninin olmamas\u0131 durumunda yetkisi olmadan bir yabanc\u0131y\u0131 istihdam eder.\n\nB)  \u0130\u015fveren bir yabanc\u0131y\u0131, \u00f6rne\u011fin bir konaklama izni eksikli\u011fi durumunda, izinsiz olarak i\u015fe al\u0131yor.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-08. Kaynak: Kinderzuschlag wird erst ab dem Monat der Antragstellung bewilligt, nicht r\u00fcckwirkend.",
     "help": "A)  \u00c7ocuk beklentisi, ba\u015fvuru ay\u0131ndan itibaren onaylan\u0131r ve geriye d\u00f6n\u00fck bir etkinlik g\u00f6stermez.\n\nB)  \u00c7ocuklar i\u00e7in \u00f6deme, ba\u015fvuruda bulundu\u011fu aydan itibaren kabul edilir ve geri al\u0131nmaz.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-09. Kaynak: Daf\u00fcr muss ich dann Nachweise (Rechnungen) vorlegen.",
     "help": "A)  Bunun i\u00e7in deliller (hesaplar) sunmak zorunday\u0131m.\n\nB)  Bunun i\u00e7in kan\u0131t (hesaplar) sunmak zorunday\u0131m.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "3-10. Kaynak: Sie k\u00f6nnen Ihre Arztpraxis frei w\u00e4hlen.",
     "help": "A)  T\u0131bbi uygulamay\u0131 se\u00e7ebilirsin.\n\nB)  T\u0131p i\u015finizi se\u00e7ebilirsiniz.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    }
   ],
   "notes": true
  },
  {
   "title": "B\u00f6l\u00fcm 4: Kamu hizmeti metinleri, T\u00fcrk\u00e7e \u2192 Almanca",
   "help": "Kaynak c\u00fcmle soru ba\u015fl\u0131\u011f\u0131nda, iki \u00e7eviri alt\u0131nda (A ve B).",
   "items": [
    {
     "title": "4-01. Kaynak: \u00bb Hen\u00fcz yeterli Almanca konu\u015fam\u0131yorsan\u0131z bir terc\u00fcman.",
     "help": "A)  Ein \u00dcbersetzer, wenn Sie noch nicht genug Deutsch sprechen.\n\nB)  Ein Dolmetscher, wenn du noch nicht genug Deutsch sprichst.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-02. Kaynak: Asgari \u00fccret alma hakk\u0131m yasalar \u00e7er\u00e7evesinde korunmaktad\u0131r.",
     "help": "A)  Mein Recht auf einen Mindestlohn ist gesetzlich gesch\u00fctzt.\n\nB)  Mein Recht auf Mindestlohn ist gesetzlich gesch\u00fctzt.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-03. Kaynak: Di\u011fer bir deyi\u015fle 3 y\u0131l i\u00e7erisinde hakk\u0131m\u0131 talep edebilir, gerekti\u011finde dava a\u00e7abilirim.",
     "help": "A)  Mit anderen Worten, ich kann innerhalb von drei Jahren meine Rechte geltend machen, wenn n\u00f6tig.\n\nB)  Mit anderen Worten, er kann meine Rechte innerhalb von drei Jahren beanspruchen, und ich kann, wenn n\u00f6tig, verklagen.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-04. Kaynak: \u00bb \u015eehrimde veya belediyemde e\u011fitim ve kat\u0131l\u0131m i\u00e7in yard\u0131m ba\u015fvurusunda bulunuyorum.",
     "help": "A)  Ich beantragte Hilfe f\u00fcr Bildung und Teilnahme in meiner Stadt oder Gemeinde.\n\nB)  Ich beantragte in meiner Stadt oder Gemeinde Hilfe f\u00fcr Bildung und Teilnahme.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-05. Kaynak: Almanya vatanda\u015f\u0131 de\u011filsem \u00e7ocuk paras\u0131 i\u00e7in ba\u015fvurabilir miyim?",
     "help": "A)  Wenn ich kein deutscher Staatsb\u00fcrger bin, kann ich mich um Kindergeld bewerben?\n\nB)  Wenn ich kein deutscher Staatsb\u00fcrger bin, kann ich mich f\u00fcr Kindergeld bewerben?",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-06. Kaynak: \u00bb \u00c7ift olarak ayda br\u00fct 1.800 Euro kazan\u0131yoruz.",
     "help": "A)  Als Paare verdienen wir 1.800 Euro Brutto pro Monat.\n\nB)  Als Paar verdienen wir monatlich 1.800 Euro.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-07. Kaynak: \u00bb \u0130\u015f bulma merkezimde \u00e7evrimi\u00e7i olarak bilgi ve form bulabilirim (Jobcenter).",
     "help": "A)  In meinem Jobcenter kann ich Informationen und Formulare online finden (Jobcenter).\n\nB)  Ich kann Informationen und Formulare online in meinem Jobcenter (Jobcenter) finden.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-08. Kaynak: \u00bb \u0130\u015fveren, \u00c7al\u0131\u015fma Yasas\u0131 ve Et End\u00fcstrisindeki \u00c7al\u0131\u015fan Haklar\u0131n\u0131n Korunmas\u0131 Yasas\u0131 uyar\u0131nca gerekli izinleri almadan i\u015f\u00e7i \u00e7al\u0131\u015ft\u0131r\u0131yor.",
     "help": "A)  Arbeitgeber besch\u00e4ftigen Arbeitnehmer ohne die erforderlichen Genehmigungen gem\u00e4\u00df dem Arbeitsgesetz und dem Gesetz \u00fcber den Schutz der Rechte der Arbeitnehmer in der Fleischindustrie.\n\nB)  Der Arbeitgeber besch\u00e4ftigt den Arbeitnehmer ohne die erforderlichen Genehmigungen nach dem Arbeitsgesetz und dem Gesetz \u00fcber den Schutz der Rechte der Arbeitnehmer in der Fleischindustrie zu erhalten.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-09. Kaynak: Ne zaman ba\u015fvuru yapabilirim?",
     "help": "A)  Wann kann ich mich bewerben?\n\nB)  Wann kann ich einen Antrag stellen?",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    },
    {
     "title": "4-10. Kaynak: \u00bb \u00c7al\u0131\u015fan ticari yasalar uyar\u0131nca gerekli beyan y\u00fck\u00fcml\u00fcl\u00fc\u011f\u00fcn\u00fc yerine getirmiyor veya gerekli seyyar ticaret kart\u0131n\u0131 almam\u0131\u015f.",
     "help": "A)  Der Arbeitnehmer erf\u00fcllt die nach dem Handelsrecht vorgeschriebene Berichtspflichten nicht oder hat die notwendige Reisekarte nicht erhalten.\n\nB)  Der Mitarbeiter erf\u00fcllt die notwendige Erkl\u00e4rungverpflichtung nach Handelsgesetzen nicht oder erh\u00e4lt die notwendige Handelskarte nicht.",
     "choices": [
      "A",
      "B",
      "Berabere",
      "Emin de\u011filim"
     ],
     "required": true
    }
   ],
   "notes": true
  }
 ]
};

function createForm() {
  const form = FormApp.create(SPEC.title);
  form.setDescription(SPEC.description)
      .setProgressBar(true)
      .setCollectEmail(false)
      .setAllowResponseEdits(true)
      .setShuffleQuestions(false)
      .setConfirmationMessage('Teşekkürler! Yanıtlarınız kaydedildi.');
  SPEC.pages.forEach(function (page, i) {
    if (i > 0) form.addPageBreakItem().setTitle(page.title).setHelpText(page.help);
    else form.addSectionHeaderItem().setTitle(page.title).setHelpText(page.help);
    page.items.forEach(function (q) {
      const item = form.addMultipleChoiceItem();
      item.setTitle(q.title).setHelpText(q.help).setRequired(q.required);
      item.setChoices(q.choices.map(function (c) { return item.createChoice(c); }));
    });
    if (page.notes) {
      form.addParagraphTextItem().setTitle(SPEC.notes_title + ' — ' + page.title)
          .setHelpText(SPEC.notes_help).setRequired(false);
    }
  });
  Logger.log('DOLDURMA bağlantısı (değerlendiriciye): ' + form.getPublishedUrl());
  Logger.log('Düzenleme bağlantısı (yalnızca sen): ' + form.getEditUrl());
}
