/* AUTO-GENERATED from config/topic_sections.json.
 * Do not edit by hand. Regenerate with:
 *   python3 scripts/build_topic_contract_js.py
 */
(function (root, factory) {
  if (typeof module === 'object' && typeof module.exports === 'object') {
    module.exports = factory();
  } else {
    root.CosyTopicContract = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  return {
    "boilerplate_marker": "Voici un exemple clair",
    "densities": {
      "communication": {
        "modules": [
          "communication"
        ],
        "sections": [],
        "status": "manuals/en/communication/a1/COMMUNICATION_STANDARD.md; outside the 11-section grammar standard"
      },
      "grammar-compact": {
        "minimums": {
          "checklist": 2,
          "mistakes": 1,
          "quiz": 1
        },
        "modules": [
          "grammar"
        ],
        "sections": [
          "theme",
          "observe",
          "rule",
          "think-like",
          "mistakes",
          "checklist",
          "quiz"
        ],
        "status": "de, es, pt, tt, ba, cv, hy, ka, br A1"
      },
      "grammar-full": {
        "minimums": {
          "ccq": 2,
          "checklist": 2,
          "mistakes": 2,
          "optionsPerQuestion": 2,
          "quiz": 3
        },
        "modules": [
          "grammar"
        ],
        "sections": [
          "theme",
          "examples",
          "observe",
          "ccq",
          "rule",
          "think-like",
          "mistakes",
          "memory-trick",
          "connects",
          "checklist",
          "quiz"
        ],
        "status": "dominant in fr, ru, it, el and part of en"
      },
      "vocabulary": {
        "modules": [
          "vocabulary"
        ],
        "sections": [],
        "status": "separate vocabulary widgets (vocab-word / vocab-def / vocab-ex); outside the 11-section grammar standard"
      }
    },
    "extras": {
      "gv-open": [
        "gv-open"
      ],
      "outcome-banner": [
        "outcome-banner"
      ],
      "page-head": [
        "class=\"page-head\""
      ],
      "pager": [
        "class=\"pager\""
      ],
      "pron": [
        "pron-callout"
      ],
      "rule-box": [
        "class=\"box rule-box\""
      ],
      "second-examples": {
        "at_least": 2,
        "count_of": "class=\"examples\""
      }
    },
    "labels": {
      "default": "en",
      "packs": {
        "ba": {
          "backToIndex": "← {level} индексына ҡайтыу",
          "ccqTitle": "💡 Аңлауҙы тикшереү",
          "celebration": "🎉 Ҡотлайбыҙ: был теманы үттегеҙ!",
          "checklistTitle": "🎯 Үҙ-үҙеңде тикшереү",
          "connectsTitle": "🔗 Белгәндәрегеҙ менән бәйләнеш",
          "footerLine": "{language} · {module}, {level} кимәле · интерактив баҫма",
          "formulaTitle": "📌 Төп формула һәм миҫалдар",
          "languageName": "башҡорт теле",
          "memoryTitle": "💡 Хәтерҙә ҡалдырыу ысулы",
          "mistakeHint": "дөрөҫ форманы күреү өсөн баҫығыҙ",
          "mistakesTitle": "⚠️ Йыш ебәрелгән хаталар",
          "modules": {
            "communication": "аралашыу",
            "grammar": "грамматика",
            "vocabulary": "һүҙлек"
          },
          "moreExamples": "Өҫтәмә миҫалдар",
          "nativeTitle": "💡 Башҡортса нисек уйларға?",
          "next": "Алға →",
          "observeTitle": "👀 Иғтибар",
          "outcome": "🎯 Был биттән һуң нимә әйтә алаһығыҙ:",
          "platformLabel": "📖 Тулы интерактив дәрес:",
          "platformOpen": "COSYplatform-да дәресте асыу →",
          "platformPractice": "Был теманы COSYplatform-да күнегегеҙ:",
          "previous": "← Артҡа",
          "pronunciationTitle": "🗣️ Әйтелеш тураһында иҫкәрмә",
          "quizTitle": "Һорауҙар",
          "resetQuiz": "Яңынан башлау",
          "score": "Балл:",
          "whyTitle": "★ Был ни өсөн мөһим?"
        },
        "br": {
          "backToIndex": "← Distro d'an Endalc'had",
          "ccqTitle": "💡 Gwiriañ ar meizad",
          "celebration": "🎉 Bravo: echuet hoc'h eus an tem-mañ !",
          "checklistTitle": "✓ GOUSTONIEREZH YEZHADUREL",
          "connectsTitle": "🔗 Liammet gant ar pezh a ouzoc'h dija",
          "footerLine": "{language} · {module}, Live {level} · embannadur etreoberiat",
          "formulaTitle": "📌 Formulenn bennañ ha skouerioù",
          "languageName": "brezhoneg",
          "memoryTitle": "💡 Evit derc'hel soñj",
          "mistakeHint": "Toucheit evit gwelet ar reizhadur →",
          "mistakesTitle": "⚠️ Fazioù boutin",
          "modules": {
            "communication": "keweriañ",
            "grammar": "yezhadur",
            "vocabulary": "geriaoueg"
          },
          "moreExamples": "Muioc'h a skouerioù",
          "nativeTitle": "💡 Penaos e soñj un den a-vro",
          "next": "WAR-DU AN TEM DA-HEUL →",
          "observeTitle": "👀 Taol evezh",
          "outcome": "🎯 Ar pezh a c'hellit lavarout goude ar bajenn-mañ :",
          "platformLabel": "📖 Kentel etreoberiat klok :",
          "platformOpen": "Digeriñ ar gentel war COSYplatform →",
          "platformPractice": "Pleustrit an tem-mañ war COSYplatform :",
          "previous": "← A-raok",
          "pronunciationTitle": "🗣️ Notenn distagañ",
          "quizTitle": "Amprouadenn hag obererezh",
          "resetQuiz": "Adlañsañ",
          "score": "Disoc'h :",
          "whyTitle": "★ Prak e vez pouezus"
        },
        "cv": {
          "backToIndex": "← {level} индексне таврăн",
          "ccqTitle": "💡 Ăнланусене тĕрĕслени",
          "celebration": "🎉 Салатлатпăр: ку темăна вĕçлерĕр!",
          "checklistTitle": "🎯 Хăвăра тĕрĕслени",
          "connectsTitle": "🔗 Пĕлнисемпе çыхăну",
          "footerLine": "{language} · {module}, {level} шайĕ · интерактив кăларăм",
          "formulaTitle": "📌 Тĕп формула тата тĕслĕхсем",
          "languageName": "чăваш чĕлхи",
          "memoryTitle": "💡 Аста хурас мешĕ",
          "mistakeHint": "тĕрĕс калăпăша курма пусăр",
          "mistakesTitle": "⚠️ Еш пулакан йăнăшсем",
          "modules": {
            "communication": "çыхăну",
            "grammar": "грамматика",
            "vocabulary": "сăмах йышĕ"
          },
          "moreExamples": "Хушма тĕслĕхсем",
          "nativeTitle": "💡 Мĕнле шухăшлать чăваш келевĕ",
          "next": "Малла →",
          "observeTitle": "👀 Асăрхаттăр",
          "outcome": "🎯 Ку страницă хыççăн мĕн калама пултаратăр:",
          "platformLabel": "📖 Тулли интерактив урок:",
          "platformOpen": "COSYplatform-ра урока уç →",
          "platformPractice": "Ку темăна COSYplatform-ра хăнăхтăр:",
          "previous": "← Каялла",
          "pronunciationTitle": "🗣️ Калаçу çинчен асăрхаттарни",
          "quizTitle": "Ыйтусем",
          "resetQuiz": "Татах каялла",
          "score": "Балл:",
          "whyTitle": "★ Мĕншĕн ку пĕлтерĕшлĕ?"
        },
        "de": {
          "backToIndex": "← Zurück zum {level}-Index",
          "ccqTitle": "💡 Konzeptprüfung",
          "celebration": "🎉 Geschafft: Sie haben dieses Thema abgeschlossen!",
          "checklistTitle": "🎯 Selbsttest",
          "connectsTitle": "🔗 Verbindungen",
          "footerLine": "{language} · {module}, Niveau {level} · interaktive Webausgabe",
          "formulaTitle": "⚡ Formel und Schlüsselbeispiele",
          "languageName": "Deutsch",
          "memoryTitle": "💡 Eselsbrücke",
          "mistakeHint": "tippen Sie, um die richtige Form zu sehen",
          "mistakesTitle": "⚠️ Häufige Fehler",
          "modules": {
            "communication": "Kommunikation",
            "grammar": "Grammatik",
            "vocabulary": "Wortschatz"
          },
          "moreExamples": "Weitere Beispiele",
          "nativeTitle": "💭 Denken Sie wie ein Muttersprachler",
          "next": "Weiter →",
          "observeTitle": "👀 Hinweis",
          "outcome": "🎯 Das können Sie nach dieser Seite:",
          "platformLabel": "📖 Vollständige interaktive Lektion:",
          "platformOpen": "Lektion auf COSYplatform öffnen →",
          "platformPractice": "Üben Sie dieses Thema auf COSYplatform:",
          "previous": "← Zurück",
          "pronunciationTitle": "🗣️ Aussprachehinweis",
          "quizTitle": "Quiz",
          "resetQuiz": "Quiz zurücksetzen",
          "score": "Punkte:",
          "whyTitle": "★ Warum das wichtig ist"
        },
        "el": {
          "backToIndex": "← Επιστροφή στο ευρετήριο {level}",
          "ccqTitle": "💡 Έλεγχος κατανόησης",
          "celebration": "🎉 Συγχαρητήρια: ολοκληρώσατε αυτό το θέμα!",
          "checklistTitle": "🎯 Μπορείτε ήδη να το χρησιμοποιήσετε;",
          "connectsTitle": "🔗 Συνδέσεις",
          "footerLine": "{language} · {module}, επίπεδο {level} · διαδραστική έκδοση",
          "formulaTitle": "⚡ Τύπος και βασικά παραδείγματα",
          "languageName": "ελληνικά",
          "memoryTitle": "💡 Μνημονικός κανόνας",
          "mistakeHint": "πατήστε για να δείτε τον σωστό τύπο",
          "mistakesTitle": "⚠️ Συχνά λάθη",
          "modules": {
            "communication": "επικοινωνία",
            "grammar": "γραμματική",
            "vocabulary": "λεξιλόγιο"
          },
          "moreExamples": "Περισσότερα παραδείγματα",
          "nativeTitle": "💭 Σκεφτείτε σαν φυσικός ομιλητής",
          "next": "Επόμενο →",
          "observeTitle": "👀 Τι παρατηρείτε;",
          "outcome": "🎯 Τι μπορείτε να πείτε μετά από αυτή τη σελίδα:",
          "platformLabel": "📖 Πλήρες διαδραστικό μάθημα:",
          "platformOpen": "Άνοιγμα μαθήματος στο COSYplatform →",
          "platformPractice": "Εξασκηθείτε σε αυτό το θέμα στο COSYplatform:",
          "previous": "← Προηγούμενο",
          "pronunciationTitle": "🗣️ Σημείωση προφοράς",
          "quizTitle": "Ασκήσεις",
          "resetQuiz": "Επανεκκίνηση κουίζ",
          "score": "Βαθμοί:",
          "whyTitle": "★ Γιατί έχει σημασία"
        },
        "en": {
          "backToIndex": "← Back to the {level} index",
          "ccqTitle": "💡 Check your understanding",
          "celebration": "🎉 Progress Celebration: You have completed this topic!",
          "checklistTitle": "🎯 Can you already use this?",
          "connectsTitle": "🔗 Connects to what you already know",
          "footerLine": "{language} {module} Manual, Level {level} · interactive web edition",
          "formulaTitle": "⚡ Formula & Key Examples",
          "languageName": "English",
          "memoryTitle": "💡 Memory trick",
          "mistakeHint": "tap to see the correct form",
          "mistakesTitle": "⚠️ Common mistakes",
          "modules": {
            "communication": "Communication",
            "grammar": "Grammar",
            "vocabulary": "Vocabulary"
          },
          "moreExamples": "More examples",
          "nativeTitle": "🗣 Think like a native speaker",
          "next": "Next →",
          "observeTitle": "👀 What do you notice?",
          "outcome": "🎯 What you can communicate after this page:",
          "platformLabel": "📖 Full Interactive Lesson:",
          "platformOpen": "Open Lesson on COSYplatform →",
          "platformPractice": "Practice this topic on COSYplatform:",
          "previous": "← Previous",
          "pronunciationTitle": "🗣️ Pronunciation Note",
          "quizTitle": "Quick check",
          "resetQuiz": "Reset quiz",
          "score": "Score:",
          "whyTitle": "★ Why this matters"
        },
        "es": {
          "backToIndex": "← Volver al índice de {level}",
          "ccqTitle": "💡 Comprobación del concepto",
          "celebration": "🎉 ¡Enhorabuena! Has completado este tema.",
          "checklistTitle": "🎯 Autoevaluación",
          "connectsTitle": "🔗 Relacionado con lo que ya sabes",
          "footerLine": "Manual de {module} en {language}, nivel {level} · edición interactiva",
          "formulaTitle": "⚡ Fórmula y ejemplos clave",
          "languageName": "español",
          "memoryTitle": "💡 Regla mnemotécnica",
          "mistakeHint": "toca para ver la forma correcta",
          "mistakesTitle": "⚠️ Errores frecuentes",
          "modules": {
            "communication": "comunicación",
            "grammar": "gramática",
            "vocabulary": "vocabulario"
          },
          "moreExamples": "Más ejemplos",
          "nativeTitle": "💭 Piensa como un nativo",
          "next": "Siguiente →",
          "observeTitle": "👀 Atención",
          "outcome": "🎯 Lo que puedes comunicar después de esta página:",
          "platformLabel": "📖 Lección interactiva completa:",
          "platformOpen": "Abrir la lección en COSYplatform →",
          "platformPractice": "Practica este tema en COSYplatform:",
          "previous": "← Anterior",
          "pronunciationTitle": "🗣️ Nota de pronunciación",
          "quizTitle": "Cuestionario",
          "resetQuiz": "Reiniciar cuestionario",
          "score": "Puntuación:",
          "whyTitle": "★ ¿Por qué es importante?"
        },
        "fr": {
          "backToIndex": "← Retour à l'index {level}",
          "ccqTitle": "💡 Vérifiez votre compréhension (CCQ)",
          "celebration": "🎉 Bravo : vous avez terminé ce thème !",
          "checklistTitle": "🎯 Pouvez-vous déjà l'utiliser ?",
          "connectsTitle": "🔗 En lien avec ce que vous savez déjà",
          "footerLine": "Manuel de {module} {language}, niveau {level} · édition interactive",
          "formulaTitle": "⚡ Formule et exemples clés",
          "languageName": "français",
          "memoryTitle": "💡 Astuce mémoire",
          "mistakeHint": "touchez pour voir la forme correcte",
          "mistakesTitle": "⚠️ Erreurs fréquentes",
          "modules": {
            "communication": "communication",
            "grammar": "grammaire",
            "vocabulary": "vocabulaire"
          },
          "moreExamples": "Autres exemples",
          "nativeTitle": "💭 Pensez comme un francophone",
          "next": "Suivant →",
          "observeTitle": "👀 Qu'observez-vous ?",
          "outcome": "🎯 Ce que vous pouvez communiquer après cette page :",
          "platformLabel": "📖 Leçon interactive complète :",
          "platformOpen": "Ouvrir la leçon sur COSYplatform →",
          "platformPractice": "Entraînez-vous sur ce thème sur COSYplatform :",
          "previous": "← Précédent",
          "pronunciationTitle": "🗣️ Note de prononciation",
          "quizTitle": "Exercice de contrôle",
          "resetQuiz": "Recommencer le quiz",
          "score": "Score :",
          "whyTitle": "★ Pourquoi c'est important"
        },
        "hy": {
          "backToIndex": "← Վերադառնալ {level} ինդեքս",
          "ccqTitle": "💡 Հասկացության ստուգում",
          "celebration": "🎉 Շնորհավորում ենք՝ դուք ավարտեցիք այս թեման։",
          "checklistTitle": "🎯 Ինքնաստուգում",
          "connectsTitle": "🔗 Կապը ձեր արդեն իմացածի հետ",
          "footerLine": "{language} · {module}, {level} մակարդակ · ինտերակտիվ հրատարակություն",
          "formulaTitle": "📌 Հիմնական բանաձև և օրինակներ",
          "languageName": "հայերեն",
          "memoryTitle": "💡 Հիշելու եղանակ",
          "mistakeHint": "սեղմեք՝ ճիշտ ձևը տեսնելու համար",
          "mistakesTitle": "⚠️ Հաճախ հանդիպող սխալներ",
          "modules": {
            "communication": "հաղորդակցություն",
            "grammar": "քերականություն",
            "vocabulary": "բառարան"
          },
          "moreExamples": "Լրացուցիչ օրինակներ",
          "nativeTitle": "💡 Ինչպես է մտածում հայերեն խոսողը",
          "next": "Հաջորդ →",
          "observeTitle": "👀 Ուշադրություն",
          "outcome": "🎯 Ինչ կարող եք ասել այս էջից հետո՝",
          "platformLabel": "📖 Ամբողջական ինտերակտիվ դաս՝",
          "platformOpen": "Բացել դասը COSYplatform-ում →",
          "platformPractice": "Փորձեք այս թեման COSYplatform-ում՝",
          "previous": "← Նախորդ",
          "pronunciationTitle": "🗣️ Արտասանության նշում",
          "quizTitle": "Հարցաշար",
          "resetQuiz": "Վերասկսել",
          "score": "Միավոր:",
          "whyTitle": "★ Ինչու է սա կարևոր"
        },
        "it": {
          "backToIndex": "← Torna all'indice {level}",
          "ccqTitle": "💡 Verifica la comprensione",
          "celebration": "🎉 Complimenti: hai completato questo argomento!",
          "checklistTitle": "🎯 Sai già usare questa struttura?",
          "connectsTitle": "🔗 Collegamenti",
          "footerLine": "Manuale di {module} in {language}, livello {level} · edizione interattiva",
          "formulaTitle": "⚡ Formula ed esempi chiave",
          "languageName": "italiano",
          "memoryTitle": "💡 Trucco per ricordare",
          "mistakeHint": "tocca per vedere la forma corretta",
          "mistakesTitle": "⚠️ Errori frequenti",
          "modules": {
            "communication": "comunicazione",
            "grammar": "grammatica",
            "vocabulary": "vocabolario"
          },
          "moreExamples": "Altri esempi",
          "nativeTitle": "💭 Pensa come un madrelingua",
          "next": "Successivo →",
          "observeTitle": "👀 Cosa osservi?",
          "outcome": "🎯 Cosa puoi comunicare dopo questa pagina:",
          "platformLabel": "📖 Lezione interattiva completa:",
          "platformOpen": "Apri la lezione su COSYplatform →",
          "platformPractice": "Esercitati su questo argomento su COSYplatform:",
          "previous": "← Precedente",
          "pronunciationTitle": "🗣️ Nota di pronuncia",
          "quizTitle": "Esercizi",
          "resetQuiz": "Ricomincia il quiz",
          "score": "Punteggio:",
          "whyTitle": "★ Perché conta"
        },
        "ka": {
          "backToIndex": "← დაბრუნება {level} ინდექსზე",
          "ccqTitle": "💡 ცნების შემოწმება",
          "celebration": "🎉 გილოცავთ: თქვენ დაასრულეთ ეს თემა!",
          "checklistTitle": "🎯 თვითშემოწმება",
          "connectsTitle": "🔗 კავშირი უკვე ნაცნობთან",
          "footerLine": "{language} · {module}, დონე {level} · ინტერაქტიული გამოცემა",
          "formulaTitle": "📌 მთავარი ფორმულა და მაგალითები",
          "languageName": "ქართული",
          "memoryTitle": "💡 დამახსოვრების წესი",
          "mistakeHint": "დააჭირეთ სწორი ფორმის სანახავად",
          "mistakesTitle": "⚠️ ხშირი შეცდომები",
          "modules": {
            "communication": "კომუნიკაცია",
            "grammar": "გრამატიკა",
            "vocabulary": "ლექსიკა"
          },
          "moreExamples": "დამატებითი მაგალითები",
          "nativeTitle": "💡 როგორ ფიქრობს ქართულად მოლაპარაკე",
          "next": "შემდეგი →",
          "observeTitle": "👀 ყურადღება",
          "outcome": "🎯 რისი თქმაც შეგიძლიათ ამ გვერდის შემდეგ:",
          "platformLabel": "📖 სრული ინტერაქტიული გაკვეთილი:",
          "platformOpen": "გაკვეთილის გახსნა COSYplatform-ზე →",
          "platformPractice": "ივარჯიშეთ ამ თემაზე COSYplatform-ზე:",
          "previous": "← წინა",
          "pronunciationTitle": "🗣️ გამოთქმის შენიშვნა",
          "quizTitle": "ქვიზი",
          "resetQuiz": "გადატვირთვა",
          "score": "ქულა:",
          "whyTitle": "★ რატომ არის ეს მნიშვნელოვანი?"
        },
        "pt": {
          "backToIndex": "← Voltar ao índice {level}",
          "ccqTitle": "💡 Verificação do conceito",
          "celebration": "🎉 Parabéns: concluíste este tema!",
          "checklistTitle": "🎯 Autoavaliação",
          "connectsTitle": "🔗 Relacionado com o que já sabes",
          "footerLine": "Manual de {module} em {language}, nível {level} · edição interativa",
          "formulaTitle": "⚡ Fórmula e exemplos-chave",
          "languageName": "português",
          "memoryTitle": "💡 Dica mnemônica",
          "mistakeHint": "toca para ver a forma correta",
          "mistakesTitle": "⚠️ Erros frequentes",
          "modules": {
            "communication": "comunicação",
            "grammar": "gramática",
            "vocabulary": "vocabulário"
          },
          "moreExamples": "Mais exemplos",
          "nativeTitle": "💭 Pensa como um nativo",
          "next": "Seguinte →",
          "observeTitle": "👀 Atenção",
          "outcome": "🎯 O que podes comunicar depois desta página:",
          "platformLabel": "📖 Lição interativa completa:",
          "platformOpen": "Abrir a lição na COSYplatform →",
          "platformPractice": "Pratica este tema na COSYplatform:",
          "previous": "← Anterior",
          "pronunciationTitle": "🗣️ Nota de pronúncia",
          "quizTitle": "Questionário",
          "resetQuiz": "Reiniciar questionário",
          "score": "Pontuação:",
          "whyTitle": "★ Por que é importante?"
        },
        "ru": {
          "backToIndex": "← К индексу {level}",
          "ccqTitle": "💡 Проверка понимания",
          "celebration": "🎉 Поздравляем: вы прошли эту тему!",
          "checklistTitle": "🎯 Вы уже умеете это использовать?",
          "connectsTitle": "🔗 Связи с другими темами",
          "footerLine": "{language} · {module}, уровень {level} · интерактивное издание",
          "formulaTitle": "⚡ Формула и ключевые примеры",
          "languageName": "русский",
          "memoryTitle": "💡 Как запомнить",
          "mistakeHint": "нажмите, чтобы увидеть правильную форму",
          "mistakesTitle": "⚠️ Частые ошибки",
          "modules": {
            "communication": "коммуникация",
            "grammar": "грамматика",
            "vocabulary": "лексика"
          },
          "moreExamples": "Другие примеры",
          "nativeTitle": "💭 Думайте как носитель языка",
          "next": "Вперёд →",
          "observeTitle": "👀 Что вы замечаете?",
          "outcome": "🎯 Что вы сможете сказать после этой страницы:",
          "platformLabel": "📖 Полный интерактивный урок:",
          "platformOpen": "Открыть урок на COSYplatform →",
          "platformPractice": "Практикуйте эту тему на COSYplatform:",
          "previous": "← Назад",
          "pronunciationTitle": "🗣️ Замечание о произношении",
          "quizTitle": "Упражнения",
          "resetQuiz": "Пройти тест заново",
          "score": "Счёт:",
          "whyTitle": "★ Почему это важно"
        },
        "tt": {
          "backToIndex": "← {level} индексына кайту",
          "ccqTitle": "💡 Аңлауны тикшерү",
          "celebration": "🎉 Котлыйбыз: бу теманы үттегеҙ!",
          "checklistTitle": "🎯 Үз-үзеңне тикшерү",
          "connectsTitle": "🔗 Белгәннәрегеҙ белән бәйләнеш",
          "footerLine": "{language} · {module}, {level} дәрәҗәсе · интерактив басма",
          "formulaTitle": "📌 Төп формула һәм мисаллар",
          "languageName": "татар теле",
          "memoryTitle": "💡 Истә калдыру ысулы",
          "mistakeHint": "дөрес формасын күрү өчен басыгыз",
          "mistakesTitle": "⚠️ Еш җибәрелә торган хаталар",
          "modules": {
            "communication": "аралашу",
            "grammar": "грамматика",
            "vocabulary": "сүзлек"
          },
          "moreExamples": "Өстәмә мисаллар",
          "nativeTitle": "💡 Татарча ничек уйларга?",
          "next": "Алга →",
          "observeTitle": "👀 Игътибар",
          "outcome": "🎯 Бу биттән соң нәрсә әйтә аласыз:",
          "platformLabel": "📖 Тулы интерактив дәрес:",
          "platformOpen": "COSYplatform-да дәресне ачу →",
          "platformPractice": "Бу теманы COSYplatform-да күнектегез:",
          "previous": "← Артка",
          "pronunciationTitle": "🗣️ Әйтелеш турында искәрмә",
          "quizTitle": "Сораулар",
          "resetQuiz": "Яңадан башлау",
          "score": "Балл:",
          "whyTitle": "★ Бу ни өчен мөһим?"
        }
      }
    },
    "panels": {
      "ccq": {
        "attribute": "data-quiz",
        "class": "ccq-panel"
      },
      "quiz": {
        "attribute": "data-quiz",
        "class": "quiz-panel"
      }
    },
    "sections": [
      {
        "any_of": [
          "class=\"eyebrow\""
        ],
        "id": "theme",
        "name": "Thematic anchor",
        "order": 1
      },
      {
        "any_of": [
          "class=\"examples\"",
          "gv-open",
          "gv-lines"
        ],
        "id": "examples",
        "name": "Situational context examples",
        "order": 2
      },
      {
        "any_of": [
          "👀"
        ],
        "id": "observe",
        "name": "Guided observation",
        "order": 3
      },
      {
        "any_of": [
          "ccq-panel",
          "CCQ"
        ],
        "id": "ccq",
        "name": "Concept check (CCQs)",
        "order": 4
      },
      {
        "any_of": [
          "class=\"table-wrap\"",
          "<table"
        ],
        "id": "rule",
        "name": "Main rule and formula",
        "order": 5
      },
      {
        "any_of": [
          "class=\"box native\"",
          "class=\"box why\""
        ],
        "id": "think-like",
        "name": "Think like a native",
        "order": 6
      },
      {
        "any_of": [
          "class=\"mflip\""
        ],
        "id": "mistakes",
        "name": "Common mistakes",
        "order": 7
      },
      {
        "any_of": [
          "class=\"box memory\""
        ],
        "exclude_ancestors": [
          "ccq-panel",
          "quiz-panel"
        ],
        "heading_emoji": "💡",
        "id": "memory-trick",
        "name": "Memory trick",
        "order": 8
      },
      {
        "any_of": [
          "class=\"box connect\""
        ],
        "id": "connects",
        "name": "Connects to",
        "order": 9
      },
      {
        "any_of": [
          "class=\"check-item\""
        ],
        "id": "checklist",
        "name": "Self-assessment checklist",
        "order": 10
      },
      {
        "any_of": [
          "quiz-panel"
        ],
        "id": "quiz",
        "name": "Diagnostic quiz",
        "order": 11
      }
    ],
    "standard": "CONTENT_ARCHITECTURE.md §3 / manuals/en/grammar/a1/GRAMMAR_STANDARD.md",
    "studio_minimums": {
      "ccq": 2,
      "checklist": 2,
      "mistakes": 2,
      "optionsPerQuestion": 2,
      "quiz": 3
    },
    "version": 1
  };
});
