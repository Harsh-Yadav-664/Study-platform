import type { DictKey } from "./en";

/**
 * Hindi for the shell, written the way students actually talk: everyday Hindi in Devanagari,
 * with words like roadmap, quiz, topic and interview kept as people say them.
 * The Record type makes a missing key a compile error.
 */
export const hi: Record<DictKey, string> = {
  /* ---------- language ---------- */
  "lang.label": "भाषा",
  "lang.note": "Lessons English में हैं। मेन्यू, बटन और पेज की गाइड हिंदी में हैं, और किसी भी टॉपिक का AI से हिंदी अनुवाद ले सकते हैं।",
  "lang.toEnglish": "English में बदलें",
  "lang.toHindi": "हिंदी में बदलें",

  /* ---------- app navigation ---------- */
  "nav.main": "मुख्य",
  "nav.today": "आज",
  "nav.roadmap": "रोडमैप",
  "nav.practice": "प्रैक्टिस",
  "nav.quiz": "क्विज़",
  "nav.plan": "प्लान",
  "nav.progress": "प्रोग्रेस",

  /* ---------- app header ---------- */
  "header.search": "टॉपिक सर्च करें",
  "header.profile": "प्रोफ़ाइल",
  "header.settings": "सेटिंग्स",
  "header.saveProgress": "प्रोग्रेस सेव करें",
  "header.solvedAlone": "खुद से हल",
  "header.solvedAloneTitle": "सोलो सवालों पर पहली कोशिश, बिना hint के",
  "header.focusTitle": "आपका फोकस ट्रैक। यहाँ से बदलें।",

  /* ---------- public site header and footer ---------- */
  "site.nav": "साइट",
  "site.roadmap": "रोडमैप",
  "site.plans": "प्लान",
  "site.howYouLearn": "कैसे सीखेंगे",
  "site.syllabus": "सिलेबस",
  "site.questions": "सवाल-जवाब",
  "site.signIn": "साइन इन",
  "site.openMyDay": "आज का प्लान खोलें",
  "site.startFree": "फ्री में शुरू करें",
  "site.pythonSyllabus": "Python सिलेबस",
  "site.aimlSyllabus": "AI और ML सिलेबस",
  "site.startCheck": "चेक शुरू करें",

  /* ---------- page intro box ---------- */
  "intro.kicker": "इस पेज पर",
  "intro.hide": "समझ गया, छुपा दो",
  "intro.show": "इस पेज पर क्या है?",

  "intro.today.title": "आज का पूरा प्लान, तैयार",
  "intro.today.body":
    "आज का सब कुछ एक जगह: भूलने से पहले रिव्यू, जो skills आती हैं उन्हें prove करके skip करें, और एक नई चीज़ सीखें। ऊपर से शुरू करें और नीचे चलते जाएँ।",
  "intro.today.start": "बस रोडमैप देखना है? यहाँ खोलें",

  "intro.roadmap.title": "हर टॉपिक, zero से interview-ready तक",
  "intro.roadmap.body":
    "Zero से interview-ready तक हर टॉपिक, सही क्रम में। कोई भी टॉपिक खोलें और पढ़ना शुरू करें, कोई टेस्ट ज़रूरी नहीं। सिर्फ़ बाकी चीज़ें देखनी हैं तो “my path” पर जाएँ, या deadline के हिसाब से दिनों का प्लान बनाएँ।",
  "intro.roadmap.start": "पहला टॉपिक शुरू करें",

  "intro.practice.title": "चुनें, कैसे प्रैक्टिस करनी है",
  "intro.practice.body":
    "हर room अलग चीज़ की प्रैक्टिस कराता है, नीचे हर कार्ड पर लिखा है क्या। समझ नहीं आ रहा कहाँ से शुरू करें? कुछ due है तो Review करें, नहीं तो Interview questions से शुरू करें।",
  "intro.practice.startReview": "Review से शुरू करें",
  "intro.practice.startQuestions": "Interview questions से शुरू करें",

  "intro.plan.title": "रोडमैप को दिन-ब-दिन के प्लान में बदलें",
  "intro.plan.body":
    "Goal चुनें, कितने दिन हैं और रोज़ कितने मिनट, फिर सेव करें। फिर आपके Today पेज पर हर दिन के टॉपिक दिखेंगे। टाइम कम है तो टॉपिक छोटे होंगे, छूटेंगे नहीं।",

  "intro.planJob.title": "असली job ad से प्लान बनाएँ",
  "intro.planJob.body":
    "नीचे job ad पेस्ट करें। आपको दिखेगा कौन सी skills आपके पास पहले से हैं, कौन सी हम सिखाते हैं जो अभी सीखनी हैं, और ad में क्या माँगा है जो हम अभी नहीं सिखाते। फिर उस gap के लिए प्लान बनाएँ।",

  "intro.progress.title": "आप कहाँ तक पहुँचे",
  "intro.progress.body":
    "आपका skill map, आपका proof (खुद से हल किए सवाल), बार-बार होने वाली गलतियाँ और हर ट्रैक पर कितना हुआ। डिटेल के लिए कोई भी कार्ड खोलें।",

  "intro.review.title": "छोटे रिव्यू, सही टाइम पर",
  "intro.review.body":
    "जो skills आप prove कर चुके हैं, उन पर छोटे सवाल, ठीक भूलने से पहले। बिना hint के जवाब दें; रोज़ के कुछ मिनट से सब याद रहता है।",

  "intro.questions.title": "Interview की तरह जवाब देने की प्रैक्टिस",
  "intro.questions.body":
    "आपके खोले हुए टॉपिक्स से सवाल। पहले बोलकर जवाब दें, फिर answer देखें और बताएँ कैसा गया; उसी से तय होता है सवाल कब वापस आएगा, कभी-कभी दूसरे शब्दों में।",

  "intro.aiCode.title": "AI के छोड़े bug ढूँढें",
  "intro.aiCode.body":
    "हर code ठीक दिखता है और चलता भी है, पर उसमें वैसी गलती है जो coding assistants सच में करते हैं। पढ़ें, गलती चुनें, फिर देखें क्यों।",

  "intro.interview.title": "असली interview की रिहर्सल",
  "intro.interview.body":
    "30 मिनट का timed round, तीन सवाल, कोई मदद नहीं। पहले warm up करना है? नीचे interview questions या AI code review ट्राई करें।",

  "intro.mistakes.title": "बार-बार की गलतियाँ, एक-एक करके ठीक",
  "intro.mistakes.body":
    "हर गलत जवाब के पीछे की आदत पहचानी जाती है। जो गलती सबसे ज़्यादा होती है वो सबसे ऊपर है। उस आदत पर छोटी exercise के लिए “Fix it” दबाएँ।",

  "intro.mistakeTag.title": "एक आदत, एक exercise",
  "intro.mistakeTag.body":
    "ये exercise सिर्फ़ इसी गलती के लिए है। इसे हल करें, फिर अगली ट्राई करें, जब तक ये आदत छूट न जाए।",

  "intro.map.title": "हर skill और आप कहाँ हैं",
  "intro.map.body":
    "आपके path की हर skill और उसका status (रंगों का मतलब ठीक नीचे है)। Hands-on lesson के लिए skill खोलें, या जो पहले से आता है उसे skip करने के लिए “Prove it” दबाएँ।",

  "intro.proof.title": "आप क्या कर सकते हैं, उसका सबूत",
  "intro.proof.body":
    "यहाँ सिर्फ़ वही गिना जाता है जो आपने खुद, पहली कोशिश में, बिना hint के हल किया। ये आपकी skill का सच्चा रिकॉर्ड है, कितने घंटे लगाए वो नहीं।",

  "intro.tracks.title": "अपना subject चुनें",
  "intro.tracks.body":
    "अभी जिस subject पर फोकस है उसे चुनें। रोडमैप और प्लान उसी पर खुलेंगे; बाकी ट्रैक्स की प्रोग्रेस बदलने पर भी सेव रहती है।",

  "intro.check.title": "5 मिनट का चेक, कोई टेंशन नहीं",
  "intro.check.body":
    "कुछ सवाल, ताकि पता चले आपको पहले से क्या आता है और आपका path उसे skip कर दे। “मुझे नहीं पता” भी सही जवाब है। टेस्ट नहीं देना? पूरा रोडमैप वैसे भी खुला है।",
  "intro.check.start": "चेक छोड़ें, रोडमैप खोलें",

  "intro.settings.title": "आपका प्लान और अकाउंट",
  "intro.settings.body":
    "रोज़ के मिनट, target date और path यहाँ बदलें। Guest session पर हैं? ईमेल जोड़ लें ताकि प्रोग्रेस न खोए।",

  "intro.prove.title": "Prove करें और lesson skip करें",
  "intro.prove.body":
    "इस skill पर सोलो सवाल, बिना hint के। सही किए तो lesson skip हो जाएगा; एक भी गलत हुआ तो skill आपके path में रहेगी।",

  /* ---------- topic translation ---------- */
  "translate.button": "हिंदी में पढ़ें",
  "translate.hide": "हिंदी छुपाएँ",
  "translate.loading": "अनुवाद हो रहा है…",
  "translate.label": "AI अनुवाद — गलतियाँ हो सकती हैं; code और technical terms English में ही रहेंगे",
  "translate.again": "फिर से ट्राई करें",

  /* ---------- search (header box and /search) ---------- */
  "search.label": "Topics search करें",
  "search.placeholder": "Topics search करें",
  "search.shortcut": "Search के लिए / या Ctrl K दबाएँ",
  "search.loading": "ढूँढ रहे हैं…",
  "search.none": "इससे मिलता कोई topic अभी नहीं है।",
  "search.error": "Search अभी नहीं चल रहा। थोड़ी देर में फिर ट्राई करें।",
  "search.seeAll": "सारे results देखें",
  "search.close": "Search बंद करें",
  "search.lesson": "Hands-on lesson",
  "search.page.kicker": "Search",
  "search.page.heading": "कोई भी topic ढूँढें।",
  "search.page.headingEm": "जहाँ अटके हैं, वो लिखें।",
  "search.page.placeholder": "जैसे: dictionaries, decorators, overfitting",
  "search.page.button": "Search",
  "search.page.count": "“{q}” के लिए {n} results",
  "search.page.countOne": "“{q}” के लिए 1 result",
  "search.page.none": "“{q}” से कुछ नहीं मिला।",
  "search.page.noneHint": "Spelling देख लें या छोटा शब्द ट्राई करें। या इनमें से किसी से शुरू करें:",
  "search.page.empty": "एक-दो शब्द लिखें, हम हर subject के हर topic और lesson में ढूँढ देंगे।",
  "search.page.popular": "Popular topics",
  "search.page.browse": "या पूरा roadmap देखें",
  "intro.search.title": "हर topic में search करें",
  "intro.search.body":
    "छोटी-मोटी typing गलती चलेगी, और dict, ml या oop जैसे छोटे शब्द भी काम करते हैं। Results subject के हिसाब से दिखते हैं। कोई भी खोलें, पढ़ें और उसका quick check दें।",

  /* ---------- random quiz ---------- */
  "quiz.kicker": "Quiz",
  "quiz.heading": "हर बार नया mix।",
  "quiz.headingEm": "देखें क्या याद रहा।",
  "quiz.track": "Subject",
  "quiz.scope": "सवाल कहाँ से",
  "quiz.scope.all": "सब कुछ",
  "quiz.scope.allNote": "Subject का कोई भी topic",
  "quiz.scope.stage": "एक stage",
  "quiz.scope.stageNote": "Roadmap का एक हिस्सा चुनें",
  "quiz.scope.studied": "जो मैंने पढ़ा है",
  "quiz.scope.studiedNote": "जो topics आपने पढ़े या check किए",
  "quiz.scope.weak": "मेरे weak spots",
  "quiz.scope.weakNote": "कम score वाले और recall के लिए due topics",
  "quiz.stage": "Stage",
  "quiz.count": "कितने सवाल",
  "quiz.countN": "{n} सवाल",
  "quiz.topicsN": "{n} topics",
  "quiz.start": "Quiz शुरू करें",
  "quiz.done": "मेरा score देखें",
  "quiz.mix": "{topics} topics से {n} सवाल। अलग-अलग तरह के, random order में।",
  "quiz.note.widenedToStudied": "अभी आपके ज़्यादा weak spots नहीं हैं, इसलिए आपके पढ़े हुए topics से भी सवाल जोड़े हैं।",
  "quiz.note.widenedToAll": "वहाँ अभी उतने सवाल नहीं थे, इसलिए बाकी पूरे subject से लिए हैं।",
  "quiz.note.short": "इस subject में इतने सवाल नहीं हैं, इसलिए जितने हैं सब यहाँ हैं।",
  "quiz.empty": "यहाँ अभी पूछने को सवाल नहीं हैं। कोई और subject या सब कुछ ट्राई करें।",
  "quiz.result": "{total} में से {right} सही",
  "quiz.result.great": "बढ़िया, सब अच्छे से याद है।",
  "quiz.result.ok": "अच्छी base है। कुछ चीज़ें एक बार और देख लें।",
  "quiz.result.low": "एक बार और पढ़ लें। ऐसे ही पक्का होता है।",
  "quiz.revisit": "इन्हें एक बार और देखें",
  "quiz.revisitNone": "कुछ नहीं छूटा। जो पूछा गया, सब सही रहा।",
  "quiz.again": "एक और quiz",
  "quiz.change": "Settings बदलें",
  "intro.quiz.title": "पूरे subject पर random quiz",
  "intro.quiz.body":
    "Subject चुनें और सवाल कहाँ से आएँ: सब कुछ, एक stage, जो आपने पढ़ा है, या आपके weak spots। हर quiz नया mix होता है, और आखिर में दिखता है कि कौन से topics दोबारा देखने लायक हैं।",

  /* ---------- profile ---------- */
  "intro.profile.title": "आपका पूरा रिकॉर्ड, एक जगह",
  "intro.profile.body":
    "आपने क्या पूरा किया, कहाँ गलती होती है, और आगे क्या practise या revise करना है। जैसे-जैसे आप सीखते हैं ये भरता जाता है, तो कुछ topics के बाद फिर देखें।",
  "profile.start": "रोडमैप खोलें",
  "profile.kicker": "प्रोफ़ाइल",
  "profile.heading": "आपने जो किया वो सब,",
  "profile.headingEm": "और आगे क्या।",
  "profile.panelError": "ये हिस्सा लोड नहीं हुआ। दोबारा ट्राई करने के लिए page refresh करें।",
  "profile.empty.first": "अपना पहला topic पूरा करें, फिर ये भरना शुरू होगा।",
  "profile.empty.cta": "रोडमैप खोलें",
  "profile.where.stage": "{track} · Stage {no}",
  "profile.ago.today": "आज",
  "profile.ago.yesterday": "कल",
  "profile.ago.days": "{n} दिन पहले",

  "profile.summary.title": "आपका रिकॉर्ड",
  "profile.summary.description": "अब तक आपने जो किया, नंबरों में।",
  "profile.summary.guest": "Guest",
  "profile.summary.guestName": "आप (guest)",
  "profile.summary.since": "{date} से सीख रहे हैं",
  "profile.summary.focus": "फोकस: {track}",
  "profile.summary.focusTag": "फोकस",
  "profile.summary.streak": "लगातार दिन",
  "profile.summary.best": "सबसे ज़्यादा {n}",
  "profile.summary.daysActive": "Active दिन",
  "profile.summary.answered": "जवाब दिए सवाल",
  "profile.summary.firstTry": "पहली बार में सही",
  "profile.summary.of": "{total} में से {right}",
  "profile.summary.tracks": "ट्रैक्स",
  "profile.summary.topicsDone": "{total} में से {done} topics पूरे",
  "profile.summary.skillsProven": "{total} में से {proven} skills prove कीं",
  "profile.summary.noRoadmap": "सिर्फ़ hands-on skills, रोडमैप अभी नहीं",
  "profile.summary.solo": "खुद से, पहली बार में, बिना hint के हल किए: {total} में से {alone}।",

  "profile.nextSteps.title": "आगे क्या करें",
  "profile.nextSteps.description": "अभी आपके समय के लिए सबसे काम की तीन चीज़ें।",
  "profile.next.quiz.title": "एक mixed quiz करें",
  "profile.next.quiz.why": "जो पढ़ा है उसके सवाल, मिला-जुलाकर, ताकि सही idea चुनने की practice हो।",
  "profile.next.check.title": "Skill check दें",
  "profile.next.check.why": "बस कुछ मिनट। जो पहले से आता है वो mark हो जाएगा, ताकि आप उसे skip कर सकें।",
  "profile.next.roadmap.title": "रोडमैप शुरू करें",
  "profile.next.roadmap.why": "छोटे topics, हर एक के आखिर में एक quick check।",
  "profile.next.plan.title": "Time plan बनाएँ",
  "profile.next.plan.why": "बताएँ कितने दिन हैं, प्लान topics को उन दिनों में बाँट देगा।",
  "profile.next.reviews.title.one": "अपने {n} due review करें",
  "profile.next.reviews.title.other": "अपने {n} due reviews करें",
  "profile.next.reviews.why": "भूलने से ठीक पहले याद करना ही चीज़ को पक्का करता है।",
  "profile.next.weak.title": "{title} revise करें",
  "profile.next.weak.why": "अब तक {total} में से {wrong} गलत",
  "profile.next.recall.title": "{title} याद करें",
  "profile.next.mistake.title": "“{label}” वाली आदत सुधारें",
  "profile.next.mistake.why": "ये {n} बार हुई है",
  "profile.next.stage.title": "{title} पूरा करें",
  "profile.next.stage.why.one": "{n} topic बाकी · अगला: {next}",
  "profile.next.stage.why.other": "{n} topics बाकी · अगला: {next}",
  "profile.next.cards.title.one": "{n} interview सवाल का जवाब दें",
  "profile.next.cards.title.other": "{n} interview सवालों के जवाब दें",
  "profile.next.cards.why": "ये due हैं, और नए तरीके से पूछे जाएँगे।",

  "profile.revise.title": "इन्हें revise करें",
  "profile.revise.description": "Recall due है, score कम था, या काफ़ी समय से नहीं देखा।",
  "profile.revise.skillsDue": "Skill reviews due",
  "profile.revise.cardsDue": "सवाल due",
  "profile.revise.reason.due": "Recall due",
  "profile.revise.reason.low": "Score कम",
  "profile.revise.reason.old": "काफ़ी समय हुआ",
  "profile.revise.lastSeen": "आखिरी बार {ago} देखा",
  "profile.revise.lowDetail": "पिछली बार {total} में से {wrong} गलत",
  "profile.revise.empty": "अभी revise करने को कुछ नहीं। जो topics आप पूरे करेंगे, recall का समय आने पर यहाँ दिखेंगे।",
  "profile.revise.allClear": "सब ताज़ा है। अभी कुछ due नहीं।",

  "profile.activity.title": "पिछले 14 दिन",
  "profile.activity.description": "हर दिन का एक bar। जितना लंबा, उतना ज़्यादा काम।",
  "profile.activity.day": "{date}: {n}",
  "profile.activity.topics": "Topics",
  "profile.activity.checks": "Checks",
  "profile.activity.reviews": "Reviews",
  "profile.activity.practice": "Exercises",
  "profile.activity.latest": "हाल में",
  "profile.activity.quiet": "पिछले 14 दिनों में कुछ नहीं। आज एक topic, और फिर से शुरुआत।",
  "profile.act.read": "पढ़ा",
  "profile.act.checks.one": "{n} में से {right} check सही",
  "profile.act.checks.other": "{n} में से {right} checks सही",
  "profile.act.practice.one": "{n} में से {right} exercise pass",
  "profile.act.practice.other": "{n} में से {right} exercises pass",
  "profile.act.reviews.one": "{n} review",
  "profile.act.reviews.other": "{n} reviews",
  "profile.act.cards.one": "{n} interview सवाल",
  "profile.act.cards.other": "{n} interview सवाल",
  "profile.act.placement": "Skill check",
  "profile.act.interview": "Interview room",

  "profile.strengths.title": "मज़बूत और कमज़ोर हिस्से",
  "profile.strengths.description": "कहाँ आपके जवाब टिकते हैं, और कहाँ फिसलते हैं।",
  "profile.strengths.strong": "मज़बूत",
  "profile.strengths.weak": "मेहनत चाहिए",
  "profile.strengths.noneStrong": "अभी कुछ पक्का नहीं। किसी topic के ज़्यादातर checks सही करें, वो यहाँ दिखेगा।",
  "profile.strengths.noneWeak": "अब तक कोई कमज़ोर हिस्सा नहीं।",
  "profile.strengths.scoreLabel": "{total} में से {right} सही",
  "profile.strengths.stages": "{track}, हर stage",
  "profile.strengths.stageNo": "Stage {no}",
  "profile.strengths.stageDone": "{total} में से {done} topics पूरे",
  "profile.strengths.stagesNote": "पूरे हुए topics, फिर उन topics पर आपका quick-check score।",

  "profile.mistakes.title": "सुधारने वाली आदतें",
  "profile.mistakes.description": "बार-बार होने वाली गलतियाँ, आपकी mistake notebook से।",
  "profile.mistakes.empty": "अभी कोई दोहराई गलती नहीं। जब एक जैसी गलती होगी, वो यहाँ आएगी, उसे सुधारने वाली exercise के साथ।",
  "profile.mistakes.lastSeen": "आखिरी बार {date}",
  "profile.mistakes.fix": "सुधारें",
  "profile.mistakes.total": "कुल गलतियाँ: {n}",
  "profile.mistakes.all": "Mistake notebook खोलें",

  "profile.account.title": "अकाउंट और प्लान",
  "profile.account.description": "आप किस नाम से sign in हैं, और आपके study plans।",
  "profile.account.guest": "आप guest session पर हैं। ईमेल जोड़ लें ताकि browser साफ़ होने पर भी प्रोग्रेस सेव रहे।",
  "profile.account.saveProgress": "प्रोग्रेस सेव करें",
  "profile.account.signedIn": "Sign in हैं:",
  "profile.account.plans": "Study plans",
  "profile.account.noPlans": "अभी कोई प्लान नहीं। एक बनाएँ, Today सही topics से भर जाएगा।",
  "profile.account.makePlan": "प्लान बनाएँ",
  "profile.account.daysLeft.one": "{n} दिन बाकी",
  "profile.account.daysLeft.other": "{n} दिन बाकी",
  "profile.account.jobPlan": "Job plan",
  "profile.account.settings": "Settings खोलें",

  /* ---------- read aloud ---------- */
  "speech.label": "सुनकर पढ़ें",
  "speech.listen": "सुनें",
  "speech.pause": "रोकें",
  "speech.resume": "आगे सुनें",
  "speech.stop": "पढ़ना बंद करें",
  "speech.speed": "पढ़ने की रफ़्तार",
  "speech.settings": "आवाज़ की सेटिंग",
  "speech.voice": "आवाज़",
  "speech.voiceAuto": "इस डिवाइस की सबसे अच्छी आवाज़",
  "speech.goodVoices": "नेचुरल आवाज़ें",
  "speech.otherVoices": "बाकी आवाज़ें",
  "speech.skipCode": "Code examples चुपचाप छोड़ दें",
  "speech.noVoice": "इस डिवाइस में इस भाषा की आवाज़ नहीं है, इसलिए उच्चारण अजीब लग सकता है। फ़ोन या कंप्यूटर की speech settings में आवाज़ जोड़ सकते हैं।",
  "speech.reading": "पढ़ रहे हैं",
  "speech.translateNeedsKey": "हिंदी अनुवाद के लिए server पर AI key सेट करनी होगी। सेट होते ही यह बटन काम करेगा।",
  "speech.translateFailed": "अनुवाद ठीक से नहीं बना, इसलिए नहीं दिखाया। थोड़ी देर में फिर से ट्राई करें।",
};
