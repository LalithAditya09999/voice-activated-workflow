"use strict";

/* ---------------- words on screen, in three languages ---------------- */
const UI = {
  helloTitle: { en: "Vanakkam!", ta: "வணக்கம்!", hi: "नमस्ते!" },
  helloSub: { en: "What do you need today?", ta: "இன்று என்ன உதவி வேண்டும்?", hi: "आज क्या मदद चाहिए?" },
  tap: { en: "Tap to speak", ta: "தொட்டுப் பேசுங்கள்", hi: "दबाकर बोलिए" },
  listening: { en: "Listening…", ta: "கேட்கிறேன்…", hi: "सुन रहा हूँ…" },
  thinking: { en: "Working on it", ta: "பார்க்கிறேன்", hi: "देख रहा हूँ" },
  speaking: { en: "Speaking…", ta: "பேசுகிறேன்…", hi: "बोल रहा हूँ…" },
  noMic: { en: "Voice input isn't available in this browser. Please type instead.", ta: "இந்த உலாவியில் குரல் உள்ளீடு இல்லை. தட்டச்சு செய்யுங்கள்.", hi: "इस ब्राउज़र में आवाज़ इनपुट नहीं है। कृपया टाइप करें।" },
  heardNothing: { en: "Sorry, I didn't catch that. Please say it again.", ta: "மன்னிக்கவும், சரியாகக் கேட்கவில்லை. மீண்டும் சொல்லுங்கள்.", hi: "माफ़ कीजिए, ठीक से सुनाई नहीं दिया। फिर से बोलिए।" },
  typeHere: { en: "Type here…", ta: "இங்கே தட்டச்சு செய்யுங்கள்…", hi: "यहाँ लिखें…" },
  send: { en: "Send", ta: "அனுப்பு", hi: "भेजें" },
  history: { en: "Conversation", ta: "உரையாடல்", hi: "बातचीत" },
  historyShort: { en: "History", ta: "வரலாறு", hi: "इतिहास" },
  typeShort: { en: "Type", ta: "எழுது", hi: "लिखें" },
  speak: { en: "Speak", ta: "பேசு", hi: "बोलें" },
  replay: { en: "Play again", ta: "மீண்டும் கேள்", hi: "फिर सुनें" },
  newChat: { en: "Start again", ta: "புதிதாகத் தொடங்கு", hi: "फिर से शुरू करें" },
  youSaid: { en: "You said", ta: "நீங்கள் சொன்னது", hi: "आपने कहा" },
  details: { en: "Details", ta: "விவரம்", hi: "विवरण" },
  next: { en: "Next", ta: "அடுத்து", hi: "अगला" },
  docs: { en: "Keep these documents ready", ta: "இந்த ஆவணங்களைத் தயாராக வைத்திருங்கள்", hi: "ये दस्तावेज़ तैयार रखें" },
  correct: { en: "Yes, correct", ta: "ஆமாம், சரி", hi: "हाँ, सही है" },
  change: { en: "Change something", ta: "மாற்ற வேண்டும்", hi: "कुछ बदलना है" },
  yesWord: { en: "yes", ta: "ஆமாம்", hi: "हाँ" },
  noWord: { en: "no", ta: "இல்லை", hi: "नहीं" },
  prepared: { en: "Application ready", ta: "விண்ணப்பம் தயார்", hi: "आवेदन तैयार" },
  reference: { en: "Reference number", ta: "குறிப்பு எண்", hi: "संदर्भ नंबर" },
  takeTo: { en: "Take it to", ta: "கொண்டு செல்ல வேண்டிய இடம்", hi: "कहाँ ले जाएँ" },
  followUp: { en: "Follow-up on", ta: "நினைவூட்டல் தேதி", hi: "याद दिलाने की तारीख" },
  print: { en: "Open printable form", ta: "அச்சிடும் படிவம்", hi: "प्रिंट फ़ॉर्म खोलें" },
  schemes: { en: "Schemes for you", ta: "உங்களுக்கான திட்டங்கள்", hi: "आपके लिए योजनाएँ" },
  eligible: { en: "Eligible", ta: "தகுதி உண்டு", hi: "पात्र" },
  maybe: { en: "Need details", ta: "விவரம் தேவை", hi: "जानकारी चाहिए" },
  not_eligible: { en: "Not eligible", ta: "தகுதி இல்லை", hi: "पात्र नहीं" },
  apply: { en: "Apply", ta: "விண்ணப்பி", hi: "आवेदन करें" },
  applyFor: { en: "I want to apply for", ta: "நான் விண்ணப்பிக்க வேண்டும்:", hi: "मुझे आवेदन करना है:" },
  findSchemes: { en: "Which schemes can I get?", ta: "எனக்கு எந்தத் திட்டங்கள் கிடைக்கும்?", hi: "मुझे कौन सी योजनाएँ मिल सकती हैं?" },
  schemesChip: { en: "My schemes", ta: "எனக்கான திட்டங்கள்", hi: "मेरी योजनाएँ" },
  findSchemesSub: { en: "Find out in 9 questions", ta: "9 கேள்விகளில் தெரிந்துகொள்ளுங்கள்", hi: "9 सवालों में जानिए" },
  myApps: { en: "My applications", ta: "என் விண்ணப்பங்கள்", hi: "मेरे आवेदन" },
  sources: { en: "From", ta: "ஆதாரம்", hi: "स्रोत" },
  unverified: { en: "confirm at the office", ta: "அலுவலகத்தில் உறுதி செய்யவும்", hi: "कार्यालय में पुष्टि करें" },
  voiceOn: { en: "🔊 Voice on", ta: "🔊 குரல் ஆன்", hi: "🔊 आवाज़ चालू" },
  voiceOff: { en: "🔇 Voice off", ta: "🔇 குரல் ஆஃப்", hi: "🔇 आवाज़ बंद" },
  basicMode: { en: "Basic mode", ta: "அடிப்படை முறை", hi: "बेसिक मोड" },
  doneShort: { en: "Done! Your application is ready.", ta: "முடிந்தது! உங்கள் விண்ணப்பம் தயார்.", hi: "हो गया! आपका आवेदन तैयार है।" },
  checkDetails: { en: "Are these details correct?", ta: "இந்த விவரங்கள் சரியா?", hi: "क्या ये जानकारी सही है?" },
  schemesFound: { en: "Here are the schemes for you.", ta: "உங்களுக்கான திட்டங்கள் இதோ.", hi: "ये रहीं आपके लिए योजनाएँ।" },
  bring: { en: "Bring these", ta: "கொண்டு வர வேண்டியவை", hi: "ये साथ लाएँ" },
  more: { en: "Read more", ta: "மேலும் படிக்க", hi: "और पढ़ें" },
  less: { en: "Show less", ta: "குறைவாகக் காட்டு", hi: "कम दिखाएँ" },
  keyNotSet: { en: "AI key not set: the main services work fully; free-form questions are understood better with the key.", ta: "AI சாவி அமைக்கப்படவில்லை: முக்கிய சேவைகள் முழுமையாக வேலை செய்யும்; சாவியுடன் இயல்பான பேச்சை இன்னும் நன்றாகப் புரிந்துகொள்ளும்.", hi: "AI कुंजी सेट नहीं है: मुख्य सेवाएँ पूरी तरह काम करती हैं; कुंजी के साथ खुली बातचीत बेहतर समझी जाती है।" },
  speechKeyNotSet: { en: "Speech key not set: using this phone's own voice recognition.", ta: "பேச்சு சாவி அமைக்கப்படவில்லை: இந்த போனின் குரல் அறிதல் பயன்படுத்தப்படுகிறது.", hi: "स्पीच कुंजी सेट नहीं है: फ़ोन की अपनी आवाज़ पहचान इस्तेमाल हो रही है।" },
  wisprOn: { en: "Listening by Wispr Flow.", ta: "குரலைக் கேட்பது: Wispr Flow.", hi: "आवाज़ सुनना: Wispr Flow." },
  voiceBy: { en: "Voice by Wispr Flow", ta: "குரல்: Wispr Flow", hi: "आवाज़: Wispr Flow" },
  offline: { en: "No internet connection. Check your signal and try again.", ta: "இணைய இணைப்பு இல்லை. சிக்னலைப் பார்த்து மீண்டும் முயலுங்கள்.", hi: "इंटरनेट कनेक्शन नहीं है। सिग्नल देखकर फिर से कोशिश करें।" },
  serverError: { en: "Something went wrong on our side. Please try again.", ta: "எங்கள் பக்கம் ஏதோ தவறு நடந்தது. மீண்டும் முயலுங்கள்.", hi: "हमारी तरफ़ कुछ गड़बड़ हुई। कृपया फिर से कोशिश करें।" },
  whatToDo: { en: "What to do", ta: "என்ன செய்ய வேண்டும்", hi: "क्या करें" },
  talkingAbout: { en: "Talking about", ta: "பேசுவது", hi: "विषय" },
  newTopic: { en: "New topic", ta: "புதிய கேள்வி", hi: "नया विषय" },
  askNext: { en: "You can also ask", ta: "இதையும் கேட்கலாம்", hi: "यह भी पूछ सकते हैं" },
  myFarm: { en: "My farm", ta: "என் பண்ணை", hi: "मेरा खेत" },
  thisWeek: { en: "This week", ta: "இந்த வாரம்", hi: "इस हफ़्ते" },
  weekNote: { en: "Suggestions only. You know your field: mark, move or turn off anything.", ta: "இவை பரிந்துரைகள் மட்டுமே. உங்கள் வயல் உங்களுக்குத் தெரியும்: எதையும் குறிக்கலாம், தள்ளிவைக்கலாம், நிறுத்தலாம்.", hi: "ये बस सुझाव हैं। अपना खेत आप जानते हैं: कुछ भी चिह्नित करें, आगे करें या बंद करें।" },
  farmNote: { en: "Only what you save here is used. Velan never changes it on its own.", ta: "நீங்கள் இங்கே சேமிப்பது மட்டுமே பயன்படும். வேலன் தானாக எதையும் மாற்றாது.", hi: "सिर्फ़ वही इस्तेमाल होगा जो आप यहाँ सहेजें। वेलन खुद कुछ नहीं बदलता।" },
  suggestions: { en: "suggestions", ta: "பரிந்துரைகள்", hi: "सुझाव" },
  nothingYet: { en: "Add your crops", ta: "பயிர்களைச் சேர்க்கவும்", hi: "फसलें जोड़ें" },
  nothingDue: { en: "Nothing due", ta: "எதுவும் இல்லை", hi: "कुछ नहीं" },
  noPlan: { en: "Add your crops and their dates in My farm. I'll suggest what's coming up.", ta: "'என் பண்ணை'யில் பயிர்களையும் தேதிகளையும் சேர்த்தால் வரவிருப்பதைப் பரிந்துரைக்கிறேன்.", hi: "'मेरा खेत' में फसलें और तारीखें जोड़िए, मैं आने वाले काम सुझाऊँगा।" },
  yourCall: { en: "Your call", ta: "உங்கள் முடிவு", hi: "आपका फ़ैसला" },
  why: { en: "Why?", ta: "ஏன்?", hi: "क्यों?" },
  readArticle: { en: "Explain the options", ta: "வழிகளை விளக்கு", hi: "विकल्प समझाएँ" },
  doneBtn: { en: "Done", ta: "முடிந்தது", hi: "हो गया" },
  laterBtn: { en: "Later", ta: "பிறகு", hi: "बाद में" },
  notForMe: { en: "Not for me", ta: "எனக்கு வேண்டாம்", hi: "मेरे लिए नहीं" },
  moveTo: { en: "Move to", ta: "தேதி மாற்று", hi: "तारीख बदलें" },
  undo: { en: "Undo", ta: "மீண்டும் திற", hi: "वापस लें" },
  youChose: { en: "You chose", ta: "நீங்கள் தேர்ந்தது", hi: "आपने चुना" },
  marked: { en: "Marked by you", ta: "நீங்கள் குறித்தவை", hi: "आपने चिह्नित किए" },
  turnedOff: { en: "turned off", ta: "நிறுத்தியவை", hi: "बंद किए" },
  addOwn: { en: "+ Add my own reminder", ta: "+ என் சொந்த நினைவூட்டல்", hi: "+ अपना रिमाइंडर जोड़ें" },
  ownPh: { en: "What to remember", ta: "எதை நினைவூட்ட வேண்டும்", hi: "क्या याद रखना है" },
  add: { en: "Add", ta: "சேர்", hi: "जोड़ें" },
  save: { en: "Save", ta: "சேமி", hi: "सहेजें" },
  saved: { en: "Saved", ta: "சேமிக்கப்பட்டது", hi: "सहेजा गया" },
  remove: { en: "Remove", ta: "நீக்கு", hi: "हटाएँ" },
  mine: { en: "My reminder", ta: "என் நினைவூட்டல்", hi: "मेरा रिमाइंडर" },
  youSet: { en: "you set", ta: "நீங்கள் அமைத்தது", hi: "आपने रखा" },
  noticed: { en: "I noticed these. Save them to My farm?", ta: "இவற்றைக் கவனித்தேன். 'என் பண்ணை'யில் சேமிக்கவா?", hi: "मैंने ये देखा। 'मेरा खेत' में सहेजूँ?" },
  from: { en: "from", ta: "இதிலிருந்து", hi: "यहाँ से" },
  yesSave: { en: "Yes, save", ta: "ஆம், சேமி", hi: "हाँ, सहेजें" },
  noThanks: { en: "No", ta: "வேண்டாம்", hi: "नहीं" },
  crops: { en: "My crops", ta: "என் பயிர்கள்", hi: "मेरी फसलें" },
  addCrop: { en: "+ Add a crop", ta: "+ பயிர் சேர்", hi: "+ फसल जोड़ें" },
  acres: { en: "Acres", ta: "ஏக்கர்", hi: "एकड़" },
  everyYear: { en: "follows the months", ta: "மாதங்களின்படி", hi: "महीनों के अनुसार" },
  adviceStyle: { en: "How should I give farming advice?", ta: "விவசாய ஆலோசனையை எப்படிச் சொல்லட்டும்?", hi: "खेती की सलाह कैसे दूँ?" },
  styleOrganic: { en: "Organic first", ta: "இயற்கை முதலில்", hi: "जैविक पहले" },
  styleBoth: { en: "Both, side by side", ta: "இரண்டும் அருகருகே", hi: "दोनों साथ-साथ" },
  styleConventional: { en: "Conventional first", ta: "ரசாயனம் முதலில்", hi: "रासायनिक पहले" },
  styleNote: { en: "I always show both ways; this only changes which comes first.", ta: "இரண்டு வழிகளையும் எப்போதும் காட்டுவேன்; எது முதலில் என்பது மட்டும் மாறும்.", hi: "मैं हमेशा दोनों तरीके दिखाऊँगा; बस क्रम बदलेगा।" },
  openWeek: { en: "Open this week", ta: "இந்த வாரத்தைத் திற", hi: "इस हफ़्ते खोलें" },
  today: { en: "today", ta: "இன்று", hi: "आज" },
};

/* thin line icons (24px grid, 1.6 stroke), one visual language instead of emoji */
const ICONS = {
  sparkle: '<path d="M12 3l1.8 4.7 4.7 1.8-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M18.5 15l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z"/>',
  drop: '<path d="M12 3.5c3.6 4.6 6 7.8 6 10.8a6 6 0 0 1-12 0c0-3 2.4-6.2 6-10.8z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/>',
  wallet: '<path d="M3.5 7.5A2.5 2.5 0 0 1 6 5h13v14H6a2.5 2.5 0 0 1-2.5-2.5z"/><path d="M15 12.5h2.5"/>',
  idcard: '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M6.3 16.2c.6-1.3 1.6-1.9 2.7-1.9s2.1.6 2.7 1.9M14.5 10h3.5M14.5 13.5h2.5"/>',
  leaf: '<path d="M5 19c0-8.3 6.2-14 14-14 0 7.8-5.7 14-14 14z"/><path d="M5 19l7.5-7.5"/>',
  book: '<path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v15.5H5.5A1.5 1.5 0 0 0 4 21z"/><path d="M20 5.5A1.5 1.5 0 0 0 18.5 4H13v15.5h5.5A1.5 1.5 0 0 1 20 21z"/>',
  rain: '<path d="M7 14.5a4 4 0 0 1 .4-8 5 5 0 0 1 9.7 1.6A3.3 3.3 0 0 1 17 14.5z"/><path d="M8.5 17.5l-1 2.5M12.5 17.5l-1 2.5M16.5 17.5l-1 2.5"/>',
  person: '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c.8-3.5 3.6-5.5 7-5.5s6.2 2 7 5.5"/>',
  megaphone: '<path d="M4 10v4h3l6.5 4.5v-13L7 10z"/><path d="M16.5 9.5a3.5 3.5 0 0 1 0 5"/>',
  calendar: '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
  home: '<path d="M4 11l8-6.5 8 6.5v9H4z"/><path d="M10 20v-5h4v5"/>',
  list: '<path d="M9 6.5h11M9 12h11M9 17.5h11"/><circle cx="5" cy="6.5" r=".9"/><circle cx="5" cy="12" r=".9"/><circle cx="5" cy="17.5" r=".9"/>',
  doc: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  printer: '<path d="M7 9V4h10v5M6 18H4v-7h16v7h-2"/><path d="M7 14h10v6H7z"/>',
  folder: '<path d="M3 7h6l2 2h10v10H3z"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
};
function icon(name, cls = "ico") {
  const span = document.createElement("span");
  span.className = cls;
  span.setAttribute("aria-hidden", "true");
  span.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${ICONS[name] || ""}</svg>`;
  return span;
}
/* a card heading: line icon + short label */
const cardHead = (name, text) => el("h3", { class: "card-head" }, icon(name), el("span", {}, text));

/* the home tiles: a short label to read, and a sentence that starts the request */
const TILES = [
  { ico: "drop", label: { ta: "சொட்டு நீர்", en: "Drip irrigation", hi: "ड्रिप सिंचाई" }, say: { ta: "சொட்டு நீர் பாசனம் வேண்டும்", en: "I want drip irrigation", hi: "मुझे ड्रिप सिंचाई चाहिए" } },
  { ico: "sun", label: { ta: "சோலார் பம்ப்", en: "Solar pump", hi: "सोलर पंप" }, say: { ta: "சோலார் பம்ப் வேண்டும்", en: "I want a solar pump", hi: "मुझे सोलर पंप चाहिए" } },
  { ico: "wallet", label: { ta: "பிஎம்-கிசான்", en: "PM-KISAN", hi: "पीएम-किसान" }, say: { ta: "பிஎம் கிசான்", en: "PM Kisan", hi: "पीएम किसान" } },
  { ico: "idcard", label: { ta: "விவசாயி அடையாள எண்", en: "Farmer ID", hi: "फार्मर आईडी" }, say: { ta: "விவசாயி அடையாள எண் எப்படி பெறுவது", en: "How do I get a Farmer ID?", hi: "फार्मर आईडी कैसे बनवाएँ" } },
  { ico: "leaf", label: { ta: "இயற்கை / ரசாயனம்", en: "Organic or chemical", hi: "जैविक या रासायनिक" }, say: { ta: "ரசாயன உரமா இயற்கை உரமா, எது நல்லது?", en: "Chemical or organic fertiliser, which is better?", hi: "रासायनिक या जैविक खाद, कौन सा बेहतर है?" } },
  { ico: "book", label: { ta: "நம்மாழ்வார் முறை", en: "Nammalvar’s way", hi: "नम्मालवार विधि" }, say: { ta: "நம்மாழ்வார் இயற்கை வேளாண்மை", en: "Nammalvar natural farming", hi: "नम्मालवार प्राकृतिक खेती" } },
  { ico: "rain", label: { ta: "பயிர் சேதம்", en: "Crop damage", hi: "फसल नुकसान" }, say: { ta: "நேற்று மழையில் என் நெல் சேதமானது", en: "Rain destroyed my paddy yesterday", hi: "कल बारिश से मेरी फसल खराब हो गई" } },
  { ico: "person", label: { ta: "ஓய்வூதியம்", en: "Pension", hi: "पेंशन" }, say: { ta: "முதியோர் ஓய்வூதியம்", en: "Old age pension", hi: "वृद्धावस्था पेंशन" } },
  { ico: "megaphone", label: { ta: "புகார்", en: "Complaint", hi: "शिकायत" }, say: { ta: "புகார் கொடுக்க வேண்டும்", en: "I want to file a complaint", hi: "मुझे शिकायत करनी है" } },
];
const pick = (o) => o[state.lang] || o.en;

const state = {
  lang: localGet("velan.lang") || "ta",
  sessionId: null,
  config: null,
  services: [],
  speakReplies: localGet("velan.speak") !== "0",
  listening: false,
  busy: false,
  audio: null,
  lastReply: "",
  form: null,
  history: [],
};

const $ = (sel) => document.querySelector(sel);
const app = $(".app");
const micBtn = $("#mic");
const live = $("#live");

function localGet(k) { try { return localStorage.getItem(k); } catch { return null; } }
function localSet(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } }
function tr(key) { const v = UI[key]; return v ? (v[state.lang] || v.en) : key; }
function bcp47() { return state.config?.languages?.[state.lang]?.bcp47 || "ta-IN"; }
function setLive(key, raw) { live.textContent = key === "tap" ? "" : (raw ?? tr(key)); }
function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null) continue;
    if (k === "class") n.className = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else n.setAttribute(k, v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) n.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  return n;
}

async function api(path, body, method) {
  const res = await fetch(path, body || method ? { method: method || "POST", headers: { "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined } : {});
  if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
  return res.json();
}

/* ---------------- language ---------------- */
function applyLang() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === state.lang)));
  document.querySelectorAll("[data-i18n]").forEach((n) => { n.textContent = tr(n.dataset.i18n); });
  document.querySelectorAll("[data-i18n-ph]").forEach((n) => { n.placeholder = tr(n.dataset.i18nPh); });
  document.querySelectorAll("[data-i18n-aria]").forEach((n) => { n.setAttribute("aria-label", tr(n.dataset.i18nAria)); });
  renderSpeakToggle();
  renderModeChip();
  refreshFarmRow();
}

document.querySelectorAll("[data-lang]").forEach((b) => b.addEventListener("click", async () => {
  if (b.dataset.lang === state.lang) return;
  state.lang = b.dataset.lang;
  localSet("velan.lang", state.lang);
  applyLang();
  stopSpeaking();
  await loadServices();
  await newSession();
}));

/* ---------------- home ---------------- */
async function loadServices() {
  try { state.services = await api(`/api/services?lang=${state.lang}`); } catch { state.services = []; }
  renderTiles();
}

function renderTiles() {
  const box = $("#tiles");
  const tile = (ico, label, say, cls = "") => el("button", { class: `tile ${cls}`, onclick: () => sendText(say) },
    icon(ico), el("span", { class: "t-name" }, label), cls ? icon("arrow", "t-go") : null);
  box.replaceChildren(
    tile("sparkle", tr("schemesChip"), tr("findSchemes"), "wide"),
    ...TILES.slice(0, 6).map((t) => tile(t.ico, pick(t.label), pick(t.say))));
}

function showHome(on) {
  $("#home").hidden = !on;
  $("#talk").hidden = on;
}

/* ---------------- the stage ---------------- */
function sentences(text) {
  // a sentence ends at . ! ? । followed by a space, so "G.O." or "Rs.5" don't cut a sentence short
  const parts = text.split(/(?<=[.!?।]["”’)]?)\s+/).map((x) => x.trim()).filter(Boolean);
  return parts.length ? parts : [text];
}

function showReply(text, { thinking = false, full = null } = {}) {
  const reply = $(".reply");
  reply.classList.toggle("thinking", thinking);
  const box = $("#replyText");
  box.replaceChildren();
  const parts = sentences(text);
  if (parts.length <= 1 || thinking || text.length <= 160) {   // short answers show in full
    box.textContent = text;
  } else {
    // keep the screen light: one sentence, the rest behind "Read more" (all of it is spoken)
    const shortText = parts[0];
    const more = el("button", { class: "more" }, tr("more"));
    let open = false;
    more.onclick = () => { open = !open; box.firstChild.textContent = open ? text : shortText; more.textContent = open ? tr("less") : tr("more"); };
    box.append(document.createTextNode(shortText), more);
  }
  // restart the arrival animation
  reply.style.animation = "none"; void reply.offsetWidth; reply.style.animation = "";
}

function showSaid(text) {
  const said = $("#said");
  said.hidden = !text;
  said.textContent = text || "";
  said.dataset.label = tr("youSaid");
}

function renderSources(srcs) {
  const box = $("#sources");
  if (!box) return;
  if (!srcs?.length) { box.hidden = true; return; }
  box.hidden = false;
  box.textContent = `${tr("sources")}: ` + srcs.map((s) => s.title + (s.verified ? "" : ` (${tr("unverified")})`)).join(" · ");
}

function renderConfirm(form) {
  const box = $("#confirm");
  box.replaceChildren();
  box.hidden = !form?.awaiting_confirmation;
  if (box.hidden) return;
  box.append(
    el("button", { class: "btn", onclick: () => sendText(tr("yesWord")) }, "✓ " + tr("correct")),
    el("button", { class: "btn ghost", onclick: () => sendText(tr("noWord")) }, tr("change")));
}

function renderTask(form) {
  state.form = form;
  const bar = $("#task");
  if (!form) { bar.hidden = true; bar.replaceChildren(); return; }
  bar.hidden = false;
  const current = form.fields.find((f) => f.current);
  const total = form.progress.total || 1;
  const steps = el("div", { class: "steps", role: "progressbar", "aria-valuemin": 0, "aria-valuemax": total, "aria-valuenow": form.progress.done });
  for (let i = 0; i < Math.min(total, 16); i++) {
    const at = Math.floor((i * total) / Math.min(total, 16));
    steps.append(el("i", { class: at < form.progress.done ? "done" : (at === form.progress.done && !form.awaiting_confirmation ? "now" : "") }));
  }
  const parts = [
    steps,
    el("button", { class: "task-open", onclick: openFormSheet }, `${form.progress.done}/${form.progress.total}`),
  ];
  bar.replaceChildren(...parts);
  if (!$("#formSheet").hidden) renderFormSheet();
}

function renderFormSheet() {
  const form = state.form;
  if (!form) return;
  $("#formTitle").textContent = form.title;
  $("#fieldList").replaceChildren(...form.fields.map((f) =>
    el("li", { class: `${f.value == null ? "empty" : ""} ${f.current ? "current" : ""}` }, el("span", {}, f.label), el("span", { class: "v" }, f.value ?? "…"))));
  $("#docList").replaceChildren(...(form.documents || []).map((d) => el("li", {}, d)));
}
function openFormSheet() { renderFormSheet(); $("#formSheet").hidden = false; }

function applicationCard(a) {
  const extra = el("details", { class: "extra" },
    el("summary", {}, tr("more")),
    a.deadline_note ? el("p", { class: "deadline" }, "⏱ " + a.deadline_note) : null,
    el("p", {}, el("b", {}, tr("takeTo") + ": "), a.submit_to),
    a.next_step ? el("p", {}, a.next_step) : null);
  return el("div", { class: "card done-card" },
    el("p", { class: "ref-label" }, icon("check"), tr("prepared") + " · " + tr("reference")),
    el("p", { class: "ref" }, a.id),
    el("p", { class: "follow" }, `${tr("followUp")}: ${a.follow_up_on}`),
    el("a", { class: "btn wide", href: a.print_url, target: "_blank", rel: "noopener" }, icon("printer"), tr("print")),
    extra);
}

function stepsCard(items) {
  return el("div", { class: "card light steps-card" }, cardHead("list", tr("whatToDo")),
    el("ol", { class: "steps-list" }, items.map((x) => el("li", {}, x))));
}

function documentsCard(items) {
  return el("div", { class: "card light" }, cardHead("doc", tr("bring")),
    el("ul", { class: "checks" }, items.map((d) => el("li", {}, d))));
}

function reviewCard(form) {
  return el("div", { class: "card light" },
    el("ul", { class: "review" }, form.fields.filter((f) => f.value != null).map((f) =>
      el("li", {}, el("span", {}, f.label), el("b", {}, f.value)))));
}

function eligibilityCard(results) {
  return el("div", { class: "card" }, cardHead("sparkle", tr("schemes")),
    el("ul", { class: "elig" }, results.map((r) => el("li", {},
      el("div", {}, el("span", { class: `tag ${r.status}` }, tr(r.status)), el("b", {}, r.name)),
      r.status !== "not_eligible" ? el("div", { class: "why" }, r.benefit) : el("div", { class: "why" }, r.reasons[0] || ""),
      r.status === "eligible" && r.service ? el("button", { class: "btn ghost", style: "margin-top:8px;min-height:44px", onclick: () => sendText(`${tr("applyFor")} ${r.name}`) }, tr("apply")) : null))));
}

function applicationsCard(apps) {
  if (!apps.length) return null;
  return el("div", { class: "card" }, cardHead("folder", tr("myApps")),
    el("ul", { class: "mini-list" }, apps.map((a) => el("li", {},
      el("span", {}, a.title),
      el("a", { href: `/api/applications/${a.id}/print`, target: "_blank", rel: "noopener" }, `${a.id}${a.overdue ? " ⚠️" : ""}`)))));
}

/* ---------------- My farm and This week: the farmer decides, Velan suggests ---------------- */
// each browser gets its own private id, so visitors to a public demo never see each other's farm
const USER = localGet("velan.user") || (() => { const id = "u-" + Math.random().toString(36).slice(2, 12); localSet("velan.user", id); return id; })();
const q = () => `user_id=${USER}&lang=${state.lang}`;
const isoIn = (days) => { const d = new Date(); d.setDate(d.getDate() + days); return d.toLocaleDateString("en-CA"); };
function niceDate(iso) {
  if (iso === isoIn(0)) return tr("today");
  try { return new Date(iso + "T00:00").toLocaleDateString(bcp47(), { day: "numeric", month: "short" }); } catch { return iso; }
}

async function refreshFarmRow() {
  try {
    const [plan, farm] = await Promise.all([api(`/api/plan?${q()}`), api(`/api/farm?${q()}`)]);
    state.plan = plan; state.farm = farm;
  } catch { return; }
  const n = state.plan.items.length;
  $("#weekBtn").replaceChildren(icon("calendar"), el("span", { class: "fb-text" }, el("b", {}, tr("thisWeek")),
    el("small", {}, n ? `${n} ${tr("suggestions")}` : (state.plan.has_crops ? tr("nothingDue") : tr("nothingYet")))));
  const waiting = state.farm.suggestions.length;
  $("#farmBtn").replaceChildren(icon("home"), el("span", {}, tr("myFarm")), waiting ? el("span", { class: "dot-badge", "aria-label": String(waiting) }, String(waiting)) : "");
  if (!$("#weekSheet").hidden) renderWeek();
  if (!$("#farmSheet").hidden) renderFarm();
}

async function markItem(key, status, extra = {}) {
  state.plan = await api(`/api/plan/items/${encodeURIComponent(key)}?lang=${state.lang}`, { user_id: USER, status, ...extra });
  renderWeek(); refreshFarmRow();
}

function planItem(it, { compact = false } = {}) {
  const head = el("div", { class: "pi-head" },
    it.kind === "decision" ? el("span", { class: "tag call" }, tr("yourCall")) : null,
    it.kind === "own" ? el("span", { class: "tag own" }, tr("mine")) : null,
    it.crop ? el("span", { class: "pi-crop" }, it.crop) : null,
    el("span", { class: "pi-date" }, niceDate(it.due)));
  const body = [head, el("p", { class: "pi-text" }, it.text)];
  if (compact) return el("li", { class: "pi" }, ...body);
  if (it.why) body.push(el("details", { class: "pi-why" }, el("summary", {}, tr("why")), el("p", {}, it.why),
    it.doc ? el("button", { class: "linkish", onclick: () => { $("#weekSheet").hidden = true; sendText(it.text); } }, tr("readArticle")) : null));
  if (it.state && ["done", "chosen"].includes(it.state.status)) {
    const chosen = it.options.find((o) => o.id === it.state.choice);
    body.push(el("div", { class: "pi-acts" },
      el("span", { class: "pi-state" }, chosen ? `${tr("youChose")}: ${chosen.label}` : "✓ " + tr("doneBtn")),
      el("button", { class: "mini ghost", onclick: () => markItem(it.key, "open") }, tr("undo"))));
    return el("div", { class: "pi" }, ...body);
  }
  if (it.kind === "decision" && it.options.length) {
    // the farmer picks; nothing is pre-selected
    body.push(el("div", { class: "opt-row", role: "group", "aria-label": tr("yourCall") },
      it.options.map((o) => el("button", { class: "opt", onclick: () => markItem(it.key, "chosen", { choice: o.id }) }, o.label))));
  }
  const move = el("input", { type: "date", class: "pi-move", value: isoIn(3), "aria-label": tr("moveTo"), hidden: "" });
  move.onchange = () => move.value && markItem(it.key, "later", { moved_to: move.value });
  body.push(el("div", { class: "pi-acts" },
    it.kind !== "decision" ? el("button", { class: "mini", onclick: () => markItem(it.key, "done") }, "✓ " + tr("doneBtn")) : null,
    el("button", { class: "mini ghost", onclick: () => { move.hidden = false; move.showPicker?.(); } }, tr("laterBtn")),
    move,
    it.kind === "own"
      ? el("button", { class: "mini ghost", onclick: async () => { state.plan = await api(`/api/plan/own/${it.own_id}?${q()}`, null, "DELETE"); renderWeek(); refreshFarmRow(); } }, tr("remove"))
      : el("button", { class: "mini ghost", onclick: () => markItem(it.key, "not_for_me") }, tr("notForMe"))));
  return el("div", { class: "pi" }, ...body);
}

function renderWeek() {
  const plan = state.plan;
  if (!plan) return;
  const list = $("#weekList");
  list.replaceChildren(...(plan.items.length ? plan.items.map((it) => planItem(it))
    : [el("p", { class: "empty-note" }, plan.has_crops ? tr("nothingDue") : tr("noPlan"),
        plan.has_crops ? null : el("button", { class: "linkish", onclick: () => { $("#weekSheet").hidden = true; openFarm(); } }, " " + tr("myFarm") + " →"))]));
  const done = $("#weekDone");
  done.hidden = !plan.done.length && !plan.hidden;
  $("#weekDoneTitle").textContent = `${tr("marked")} (${plan.done.length})` + (plan.hidden ? ` · ${plan.hidden} ${tr("turnedOff")}` : "");
  $("#weekDoneList").replaceChildren(...plan.done.map((it) => planItem(it)));
}
async function openWeek() { await refreshFarmRow(); renderWeek(); $("#ownDate").value = isoIn(1); $("#weekSheet").hidden = false; }

$("#ownForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  state.plan = await api(`/api/plan/own?lang=${state.lang}`, { user_id: USER, text: $("#ownText").value, date: $("#ownDate").value });
  $("#ownText").value = "";
  renderWeek(); refreshFarmRow();
});

function planCard(plan) {
  const items = plan.items.slice(0, 3);
  return el("div", { class: "card light" }, cardHead("calendar", tr("thisWeek")),
    items.length ? el("ul", { class: "plan-mini" }, items.map((it) => planItem(it, { compact: true }))) : el("p", {}, plan.has_crops ? tr("nothingDue") : tr("noPlan")),
    el("button", { class: "btn ghost wide", onclick: plan.has_crops ? openWeek : openFarm }, plan.has_crops ? tr("openWeek") : tr("myFarm")));
}

function suggestionRow(sg) {
  const label = state.farm?.field_labels?.[sg.field] || sg.field;
  const answer = async (accept) => {
    state.farm = await api(`/api/farm/suggestions/${sg.id}?lang=${state.lang}`, { user_id: USER, accept });
    renderFarm(); refreshFarmRow();
    row.replaceChildren(el("span", { class: "pi-state" }, accept ? `✓ ${tr("saved")}: ${label}` : "—"));
  };
  const row = el("li", { class: "sg" },
    el("span", {}, el("b", {}, label + ": "), String(sg.value), sg.said ? el("small", {}, ` · ${tr("from")} ${sg.said}`) : null),
    el("span", { class: "sg-acts" },
      el("button", { class: "mini", onclick: () => answer(true) }, tr("yesSave")),
      el("button", { class: "mini ghost", onclick: () => answer(false) }, tr("noThanks"))));
  return row;
}
function suggestionCard(list) {
  if (!state.farm) state.farm = { field_labels: {} };
  return el("div", { class: "card light" }, cardHead("home", tr("noticed")), el("ul", { class: "sg-list" }, list.map(suggestionRow)));
}

function renderFarm() {
  const f = state.farm;
  if (!f) return;
  $("#farmSuggest").replaceChildren(...(f.suggestions.length
    ? [el("div", { class: "card light" }, el("h3", {}, tr("noticed")), el("ul", { class: "sg-list" }, f.suggestions.map(suggestionRow)))] : []));
  const form = $("#farmForm");
  form.replaceChildren(
    ...Object.entries(f.field_labels).map(([k, label]) => {
      const cur = f.fields[k];
      return el("label", { class: "ff" },
        el("span", {}, label, cur ? el("small", { class: "badge-set" }, " · " + tr("youSet")) : null),
        el("input", { name: k, value: cur?.value ?? "", inputmode: ["land_acres", "phone"].includes(k) ? "decimal" : null, autocomplete: "off" }));
    }),
    el("button", { class: "btn", type: "submit" }, tr("save")));
  $("#cropList").replaceChildren(...f.crops.map((c) => {
    const opt = f.crop_options.find((o) => o.id === c.crop);
    const start = el("input", { type: "date", value: c.start || "", "aria-label": opt?.start_label || "" });
    const acres = el("input", { type: "number", min: 0, step: 0.1, value: c.acres ?? "", placeholder: tr("acres"), class: "narrow" });
    const save = () => api(`/api/farm/crops/${c.id}?lang=${state.lang}`, { user_id: USER, crop: c.crop, label: c.label || "", start: start.value || null, acres: acres.value === "" ? null : Number(acres.value) }, "PUT")
      .then((r) => { state.farm = r; refreshFarmRow(); });
    start.onchange = save; acres.onchange = save;
    return el("div", { class: "pi crop" },
      el("div", { class: "pi-head" }, el("b", {}, c.label || opt?.name || c.crop)),
      el("div", { class: "pi-acts" },
        opt?.start_label ? el("label", { class: "mini-label" }, el("span", {}, opt.start_label), start) : el("span", { class: "pi-date" }, tr("everyYear")),
        acres,
        el("button", { class: "mini ghost", onclick: async () => { state.farm = await api(`/api/farm/crops/${c.id}?${q()}`, null, "DELETE"); renderFarm(); refreshFarmRow(); } }, tr("remove"))));
  }));
  const pick = $("#cropPick");
  if (!pick.options.length || pick.dataset.lang !== state.lang) {
    pick.replaceChildren(...f.crop_options.map((o) => el("option", { value: o.id }, o.name)));
    pick.dataset.lang = state.lang;
  }
  syncStartLabel();
  const styles = [["organic", "styleOrganic"], ["both", "styleBoth"], ["conventional", "styleConventional"]];
  $("#styleRow").replaceChildren(...styles.map(([id, key]) => el("button", { type: "button", "aria-pressed": String(f.prefs.style === id),
    onclick: async () => { state.farm = await api(`/api/farm?lang=${state.lang}`, { user_id: USER, prefs: { style: id } }, "PUT"); renderFarm(); } }, tr(key))),
    el("small", { class: "seg-note" }, tr("styleNote")));
}
function syncStartLabel() {
  const o = state.farm?.crop_options.find((x) => x.id === $("#cropPick").value);
  $("#cropStartLabel").textContent = o?.start_label || tr("everyYear");
  $("#cropStart").hidden = !o?.start_label;
}
$("#cropPick").addEventListener("change", syncStartLabel);
$("#cropForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const acres = $("#cropAcres").value;
  state.farm = await api(`/api/farm/crops?lang=${state.lang}`, { user_id: USER, crop: $("#cropPick").value, start: $("#cropStart").hidden ? null : ($("#cropStart").value || null), acres: acres === "" ? null : Number(acres) });
  $("#cropAcres").value = ""; $("#cropStart").value = "";
  e.target.closest("details").open = false;
  renderFarm(); refreshFarmRow();
});
$("#farmForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fields = Object.fromEntries(new FormData(e.target).entries());
  state.farm = await api(`/api/farm?lang=${state.lang}`, { user_id: USER, fields }, "PUT");
  renderFarm(); refreshFarmRow();
  const b = e.target.querySelector("button[type=submit]"); b.textContent = "✓ " + tr("saved"); setTimeout(() => { b.textContent = tr("save"); }, 1500);
});
async function openFarm() { await refreshFarmRow(); renderFarm(); $("#farmSheet").hidden = false; }
$("#weekBtn").addEventListener("click", openWeek);
$("#farmBtn").addEventListener("click", openFarm);

/* ---------------- the topic of the conversation (for follow-up questions) ---------------- */
function renderTopic(title) {
  const box = $("#topic");
  box.hidden = !title;
  if (!title) { box.replaceChildren(); return; }
  box.replaceChildren(
    el("span", {}, `${tr("talkingAbout")}: `, el("b", {}, title)),
    el("button", { class: "topic-x", "aria-label": tr("newTopic"), title: tr("newTopic"), onclick: async () => {
      try { await api(`/api/session/${state.sessionId}/forget-topic`, {}); } catch { /* the next question starts fresh anyway */ }
      renderTopic(null);
      $("#after").querySelectorAll(".follow-row").forEach((n) => n.remove());
    } }, "✕"));
}

function suggestionsRow(items) {
  return el("div", { class: "follow-row" },
    el("span", { class: "follow-label" }, tr("askNext")),
    items.map((it) => el("button", { class: "opt", onclick: () => sendText(it.say) }, it.label)));
}

/* ---------------- history ---------------- */
function remember(who, text) { state.history.push({ who, text }); }
function renderHistory() {
  $("#historyList").replaceChildren(...state.history.map((m) => el("div", { class: `h-msg ${m.who}` }, m.text)));
}

/* ---------------- conversation ---------------- */
async function newSession() {
  const res = await api("/api/session", { lang: state.lang, user_id: USER });
  state.sessionId = res.session_id;
  state.history = [{ who: "bot", text: res.greeting }];
  state.lastReply = res.greeting;
  renderTask(null);
  renderConfirm(null);
  $("#cards").replaceChildren();
  $("#after").replaceChildren();
  renderTopic(null);
  showSaid("");
  showReply(res.greeting);
  renderSources(null);
  showHome(true);
  setLive("tap");
  refreshFarmRow();
}

async function sendText(text) {
  text = (text || "").trim();
  if (!text || state.busy) return;
  stopSpeaking();
  showHome(false);
  showSaid(text);
  remember("user", text);
  $("#cards").replaceChildren();
  $("#after").replaceChildren();
  renderConfirm(null);
  renderSources(null);
  $(".reply").hidden = false;
  showReply(tr("thinking"), { thinking: true });
  state.busy = true;
  app.classList.add("busy");
  setLive("thinking");
  try {
    if (!state.sessionId) await newSession();
    const res = await api("/api/chat", { session_id: state.sessionId, text, lang: state.lang });
    if (!res.events.some((ev) => ev.type === "topic")) renderTopic(null);
    renderTask(res.form);
    const evs = (type) => res.events.filter((ev) => ev.type === type);
    let display = res.reply;
    for (const d of evs("documents")) display = display.replace(d.data.sentence, "").replace(/\s{2,}/g, " ").trim();
    for (const st of evs("steps")) display = display.replace(st.data.spoken, "").trim();   // the steps show as a checklist
    display = display.replace(/[:：]\s*$/, "");   // "About Drip subsidy:" + the checklist card below
    if (evs("application").length) display = tr("doneShort");
    else if (res.form?.awaiting_confirmation) display = tr("checkDetails");
    else if (evs("eligibility").length) display = tr("schemesFound");
    showReply(display);
    $(".reply").hidden = evs("application").length > 0;   // the receipt card says it all
    state.lastReply = res.reply;   // the full reply is what gets spoken
    remember("bot", res.reply);
    renderSources(res.events.filter((ev) => ev.type === "sources").pop()?.data);
    const cards = $("#cards");
    for (const ev of res.events) {
      let card = null;
      if (ev.type === "application") { card = applicationCard(ev.data); remember("bot", `✅ ${ev.data.id} · ${ev.data.title}`); }
      else if (ev.type === "eligibility") card = eligibilityCard(ev.data);
      else if (ev.type === "applications") card = applicationsCard(ev.data);
      else if (ev.type === "topic") { renderTopic(ev.data.title); continue; }
      else if (ev.type === "steps") { $("#after").append(stepsCard(ev.data.items)); continue; }
      else if (ev.type === "suggestions") { $("#after").append(suggestionsRow(ev.data)); continue; }
      else if (ev.type === "plan") { $("#after").append(planCard(ev.data)); continue; }
      else if (ev.type === "farm_suggestions") { $("#after").append(suggestionCard(ev.data)); continue; }
      else if (ev.type === "documents") { $("#after").append(documentsCard(ev.data.items)); continue; }
      if (card) cards.append(card);
    }
    if (res.form?.awaiting_confirmation) $("#after").append(reviewCard(res.form));
    renderConfirm(res.form);
    window.scrollTo({ top: 0, behavior: "smooth" });
    speak(res.reply);
  } catch (err) {
    if (String(err).startsWith("Error: 404")) { await newSession(); }
    else if (err instanceof TypeError || !navigator.onLine) { showReply(tr("offline")); setLive("tap"); }   // no signal
    else { showReply(tr("serverError")); setLive("tap"); }
  } finally {
    state.busy = false;
    app.classList.remove("busy");
  }
}

/* ---------------- speech out ---------------- */
function stopSpeaking() {
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  if (state.audio) { state.audio.pause(); state.audio = null; }
}

function pickVoice() {
  const voices = speechSynthesis.getVoices();
  const want = bcp47().toLowerCase();
  return voices.find((v) => v.lang.toLowerCase() === want) || voices.find((v) => v.lang.toLowerCase().startsWith(state.lang));
}

async function speak(text) {
  if (!state.speakReplies || !text) { setLive("tap"); return; }
  stopSpeaking();
  setLive("speaking");
  if (state.config?.server_tts) {
    try {
      const res = await fetch("/api/tts", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text, lang: state.lang }) });
      if (res.ok) {
        state.audio = new Audio(URL.createObjectURL(await res.blob()));
        state.audio.onended = () => setLive("tap");
        await state.audio.play();
        return;
      }
    } catch { /* fall back to the browser's voice */ }
  }
  if (!("speechSynthesis" in window)) { setLive("tap"); return; }
  const u = new SpeechSynthesisUtterance(text);
  u.lang = bcp47();
  const v = pickVoice();
  if (v) u.voice = v;
  u.rate = 0.95;
  u.onend = () => setLive("tap");
  speechSynthesis.speak(u);
}

function renderSpeakToggle() {
  const b = $("#speakToggle");
  b.setAttribute("aria-pressed", String(state.speakReplies));
  b.textContent = state.speakReplies ? tr("voiceOn") : tr("voiceOff");
}
$("#speakToggle").addEventListener("click", () => {
  state.speakReplies = !state.speakReplies;
  localSet("velan.speak", state.speakReplies ? "1" : "0");
  renderSpeakToggle();
  if (!state.speakReplies) stopSpeaking();
});
$("#replay").addEventListener("click", () => { const prev = state.speakReplies; state.speakReplies = true; speak(state.lastReply); state.speakReplies = prev; });

/* ---------------- speech in ---------------- */
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognizer = null;
let recorder = null;

function startBrowserRecognition() {
  recognizer = new Recognition();
  recognizer.lang = bcp47();
  recognizer.interimResults = true;
  recognizer.maxAlternatives = 1;
  let finalText = "";
  let lowConfidence = false;
  recognizer.onresult = (e) => {
    let interim = "";
    for (let i = e.resultIndex; i < e.results.length; i++) {
      const r = e.results[i];
      if (r.isFinal) {
        finalText += r[0].transcript;
        // Chrome reports 0 when it has no estimate; only a real, very low score counts
        if (r[0].confidence > 0 && r[0].confidence < 0.35) lowConfidence = true;
      } else interim += r[0].transcript;
    }
    setLive(null, interim || finalText || tr("listening"));
  };
  recognizer.onerror = () => { stopListening(); didNotCatch(); };
  recognizer.onend = () => {
    const text = finalText.trim();
    stopListening();
    if (!text || lowConfidence) didNotCatch(); else sendText(text);
  };
  recognizer.start();
}

async function startServerRecording() {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  const chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = (e) => chunks.push(e.data);
  recorder.onstop = async () => {
    stream.getTracks().forEach((t) => t.stop());
    stopListening();
    setLive("thinking");
    try {
      // Wispr Flow (and Sarvam) take 16 kHz mono WAV; the phone records WebM, so convert here
      const wav = await toWav16k(new Blob(chunks, { type: recorder.mimeType }));
      const fd = new FormData();
      fd.append("audio", wav, "speech.wav");
      fd.append("lang", state.lang);
      fd.append("user_id", USER);
      const res = await fetch("/api/stt", { method: "POST", body: fd });
      if (!res.ok) throw new Error(String(res.status));
      const { text } = await res.json();
      if (text) sendText(text); else didNotCatch();
    } catch {
      // the speech service is unreachable: use the phone's own recognition from the next tap
      if (Recognition) state.config.server_stt = false;
      didNotCatch();
    }
  };
  recorder.start();
}

/* WebM/Opus from MediaRecorder -> 16 kHz mono 16-bit PCM WAV (the format Wispr Flow's API documents) */
async function toWav16k(blob) {
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const decoded = await ctx.decodeAudioData(await blob.arrayBuffer());
  ctx.close?.();
  const rate = 16000;
  const offline = new OfflineAudioContext(1, Math.max(1, Math.ceil(decoded.duration * rate)), rate);
  const src = offline.createBufferSource();
  src.buffer = decoded;
  src.connect(offline.destination);
  src.start(0);
  const pcm = (await offline.startRendering()).getChannelData(0);
  const buf = new ArrayBuffer(44 + pcm.length * 2);
  const v = new DataView(buf);
  const str = (o, t) => { for (let i = 0; i < t.length; i++) v.setUint8(o + i, t.charCodeAt(i)); };
  str(0, "RIFF"); v.setUint32(4, 36 + pcm.length * 2, true); str(8, "WAVE");
  str(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
  str(36, "data"); v.setUint32(40, pcm.length * 2, true);
  for (let i = 0; i < pcm.length; i++) {
    const x = Math.max(-1, Math.min(1, pcm[i]));
    v.setInt16(44 + i * 2, x < 0 ? x * 0x8000 : x * 0x7fff, true);
  }
  return new Blob([buf], { type: "audio/wav" });
}

function showOffline() {
  state.sessionId = null;
  showHome(true);
  setLive(null, tr("offline"));
}

function didNotCatch() {
  showHome(false);
  showReply(tr("heardNothing"));
  state.lastReply = tr("heardNothing");
  speak(tr("heardNothing"));
}

function stopListening() {
  state.listening = false;
  app.classList.remove("listening");
}

micBtn.addEventListener("click", async () => {
  stopSpeaking();
  if (state.busy) return;
  if (state.listening) {
    // the second tap ends the utterance
    if (recognizer) recognizer.stop();
    if (recorder && recorder.state === "recording") recorder.stop();
    return;
  }
  const canServer = state.config?.server_stt && navigator.mediaDevices && window.MediaRecorder;
  if (!Recognition && !canServer) {
    setLive("noMic");
    setTyping(true);
    return;
  }
  state.listening = true;
  app.classList.add("listening");
  setLive("listening");
  try {
    // server speech-to-text handles code-mixed Indian speech better, when configured
    if (canServer) await startServerRecording(); else startBrowserRecognition();
  } catch {
    stopListening();
    setLive("noMic");
    setTyping(true);
  }
});

/* ---------------- typing, sheets, notices ---------------- */
/* typing: one slim row (small mic, text box, send) instead of the big mic plus a text box */
function setTyping(on) {
  $("#textForm").hidden = !on;
  app.classList.toggle("typing", on);
  if (on) $("#textInput").focus();
}
$("#kbBtn").addEventListener("click", () => setTyping(true));
$("#micSmall").addEventListener("click", () => { setTyping(false); micBtn.click(); });
$("#textForm").addEventListener("submit", (e) => {
  e.preventDefault();
  const inp = $("#textInput");
  sendText(inp.value);
  inp.value = "";
});
$("#historyBtn").addEventListener("click", () => { renderHistory(); $("#history").hidden = false; });
$("#myFarmBtn2").addEventListener("click", () => { $("#history").hidden = true; openFarm(); });
$("#myAppsBtn").addEventListener("click", () => { $("#history").hidden = true; sendText(tr("myApps")); });
$("#newChat").addEventListener("click", async () => { $("#history").hidden = true; stopSpeaking(); await newSession(); });
document.querySelectorAll("[data-close]").forEach((b) => b.addEventListener("click", () => { $("#" + b.dataset.close).hidden = true; }));
document.querySelectorAll(".sheet").forEach((s) => s.addEventListener("click", (e) => { if (e.target === s) s.hidden = true; }));
document.addEventListener("keydown", (e) => { if (e.key === "Escape") document.querySelectorAll(".sheet").forEach((s) => { s.hidden = true; }); });

function renderModeChip() {
  const chip = $("#modeChip");
  if (!state.config) return;
  const lines = [];
  if (state.config.agent === "offline") lines.push(tr("keyNotSet"));
  if (!state.config.server_stt) lines.push(tr("speechKeyNotSet"));
  if (state.config.stt_provider === "wispr") lines.push(tr("wisprOn"));
  chip.hidden = !lines.length;
  const wispr = state.config.stt_provider === "wispr";
  chip.textContent = chip.classList.contains("open") ? lines.join(" ") : "ⓘ " + tr(wispr ? "voiceBy" : "basicMode");
  chip.onclick = () => { chip.classList.toggle("open"); renderModeChip(); };
}

/* ---------------- start ---------------- */
const DEFAULT_CONFIG = { agent: "offline", server_stt: false, server_tts: false,
  languages: { ta: { bcp47: "ta-IN" }, hi: { bcp47: "hi-IN" }, en: { bcp47: "en-IN" } } };

(async function boot() {
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
  if ("speechSynthesis" in window) speechSynthesis.getVoices();
  // draw the home screen even with no signal; the answers need the server, so say so plainly
  try { state.config = await api("/api/config"); } catch { state.config = DEFAULT_CONFIG; }
  applyLang();
  await loadServices();
  try { await newSession(); } catch { showOffline(); }
})();
window.addEventListener("online", async () => { if (!state.sessionId) { try { await newSession(); } catch { /* still offline */ } } });
