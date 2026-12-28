"""Every message AirNudge sends. Edit the words between the quotes only.
"en" is English, "hi" is Hindi. Keep anything in {curly brackets} as it is."""

TEXT = {
"en": {
    "consent": """Hi! I'm AirNudge. I turn air quality into one simple action.

I'm a student project, and I'd like to learn if my tips help. If you agree, I'll save:
- your Telegram chat number, so I can reply
- your city and language
- which tips you got and which button you tapped

I don't save your name, phone number or messages. It's your choice, and /delete erases everything. If you're under 18, please ask a parent first.

Can I save this?""",
    "yes": "✅ I agree", "no": "No thanks",
    "agreed": "Thank you!", "declined": "No problem. You can still use me, and I won't save anything.",
    "help": """/air - check the outside air
/window - open or shut the window?
/cooking - what to do while cooking
/city - switch Delhi or Mohali
/language - English or हिंदी
/remind - get 3 short tips a day
/stop - stop the daily tips
/delete - erase my data

General tips only, not medical advice.""",
    "air": "Outside air in {city}: {band} (about AQI {aqi})",
    "source": "Station: {station}, measured {age}. Estimated from PM2.5, so it may differ from the official AQI. Source: aqicn.org",
    "air_bad": """Homes like the ones we studied can stay smoky all day, not just at peak times.

✅ Your one thing: keep windows shut until you check /air again later.
Got a purifier? Run it in the room you use most.""",
    "air_ok": "✅ Your one thing: open your windows for 10 minutes now to let stale air out.",
    "cooking_plain": """🍳 Cooking can fill a home with smoke.

✅ When you turn on the stove, turn on the exhaust too. Keep it running for 10 minutes after you finish.
No exhaust? Use lids on pots, open the kitchen window while you cook, and shut the kitchen door so smoke doesn't spread.""",
    "cooking_friendly": """🍳 Tadka time? Your exhaust fan wants to help!

✅ When you turn on the stove, turn on the exhaust too. Keep it running for 10 minutes after you finish.
No exhaust? Use lids on pots, open the kitchen window while you cook, and shut the kitchen door so smoke doesn't spread.""",
    "night": """🌙 Before bed: smoke can build up in a closed bedroom.

✅ Skip agarbatti, coils or anything that burns tonight.
Need mosquito protection? Use a net.""",
    "win_open": "🪟 ✅ Open two windows on opposite sides for 10 minutes. The breeze clears stale air.",
    "win_short": """🪟 Tricky: a stuffy room needs fresh air, but it's smoky outside.

✅ Open one window for 3-5 minutes, then shut it.""",
    "win_shut": """🪟 Keep the window shut for now: the outside air is very smoky.

✅ Open the door to another room instead, and run a purifier if you have one.""",
    "safety": "Safety: never burn coal, wood or a gas heater in a shut room. If you smell gas, open up and get out.",
    "done": "✅ Done", "later": "❌ Not now",
    "done_reply": "💚 Nice! Small habits add up.", "later_reply": "No problem. Maybe next time.",
    "no_data": """I can't get the outdoor air data right now, so to be safe:

✅ Your one thing: keep windows shut for now. Try /air again in an hour.""",
    "pick_city": "Which city?", "saved": "Saved.",
    "need_consent": "I need to save your chat number for that. Send /start and tap I agree.",
    "remind_on": "Done! I'll send tips at 7:00 am, 6:30 pm and 9:30 pm. Send /stop any time.",
    "remind_off": "Daily tips are off.", "deleted": "Everything I saved about you is erased.",
    "air_unsure": """The outdoor readings I have are old or too few, so to be safe:

✅ Your one thing: keep windows shut for now and check /air again in an hour.""",
    "other": "Try /air, /window or /cooking. Send /help for more.",
},
"hi": {
    "consent": """नमस्ते! मैं AirNudge हूँ। मैं हवा की जानकारी से एक आसान काम बताता हूँ।

यह एक स्टूडेंट प्रोजेक्ट है। हम जानना चाहते हैं कि ये सुझाव काम आते हैं या नहीं। आप हाँ कहें, तो मैं यह सेव करूँगा:
- आपका Telegram चैट नंबर, ताकि मैं जवाब दे सकूँ
- आपका शहर और भाषा
- कौन सा सुझाव मिला और आपने कौन सा बटन दबाया

मैं नाम, फ़ोन नंबर या मैसेज सेव नहीं करता। यह आपकी मर्ज़ी है, और /delete से सब मिट जाएगा। अगर आप 18 साल से छोटे हैं, तो पहले माता-पिता से पूछें।

क्या मैं यह सेव कर सकता हूँ?""",
    "yes": "✅ हाँ", "no": "नहीं",
    "agreed": "धन्यवाद!", "declined": "कोई बात नहीं। आप फिर भी मेरा इस्तेमाल कर सकते हैं। मैं कुछ सेव नहीं करूँगा।",
    "help": """/air - बाहर की हवा देखें
/window - खिड़की खोलें या बंद रखें?
/cooking - खाना बनाते समय क्या करें
/city - दिल्ली या मोहाली चुनें
/language - English या हिंदी
/remind - रोज़ 3 छोटे सुझाव पाएँ
/stop - रोज़ के सुझाव बंद करें
/delete - मेरी जानकारी मिटाएँ

ये आम सुझाव हैं, डॉक्टर की सलाह नहीं।""",
    "air": "{city} में बाहर की हवा: {band} (AQI लगभग {aqi})",
    "source": "स्टेशन: {station}, {age} मापा गया। यह PM2.5 से लगाया गया अनुमान है, सरकारी AQI से अलग हो सकता है। स्रोत: aqicn.org",
    "air_bad": """हमने जिन घरों को देखा, वैसे घरों में धुआँ पूरे दिन रह सकता है।

✅ बस एक काम: खिड़कियाँ बंद रखें और बाद में फिर /air देखें।
प्यूरीफ़ायर है? उसे उस कमरे में चलाएँ जहाँ आप सबसे ज़्यादा रहते हैं।""",
    "air_ok": "✅ बस एक काम: अभी 10 मिनट के लिए खिड़कियाँ खोलें, ताकि बासी हवा निकल जाए।",
    "cooking_plain": """🍳 खाना बनाने से घर में धुआँ भर सकता है।

✅ चूल्हा जलाते ही एग्ज़ॉस्ट भी चलाएँ। खाना बनने के बाद भी 10 मिनट चलने दें।
एग्ज़ॉस्ट नहीं है? बर्तन ढककर पकाएँ, खाना बनाते समय रसोई की खिड़की खोलें और रसोई का दरवाज़ा बंद रखें, ताकि धुआँ घर में न फैले।""",
    "cooking_friendly": """🍳 तड़का लगने वाला है? एग्ज़ॉस्ट फ़ैन भी मदद करना चाहता है!

✅ चूल्हा जलाते ही एग्ज़ॉस्ट भी चलाएँ। खाना बनने के बाद भी 10 मिनट चलने दें।
एग्ज़ॉस्ट नहीं है? बर्तन ढककर पकाएँ, खाना बनाते समय रसोई की खिड़की खोलें और रसोई का दरवाज़ा बंद रखें, ताकि धुआँ घर में न फैले।""",
    "night": """🌙 सोने से पहले: बंद कमरे में धुआँ जमा हो सकता है।

✅ आज रात अगरबत्ती, कॉइल या कुछ भी न जलाएँ।
मच्छरों से बचना है? मच्छरदानी लगाएँ।""",
    "win_open": "🪟 ✅ आमने-सामने की दो खिड़कियाँ 10 मिनट के लिए खोलें। इससे बासी हवा निकल जाती है।",
    "win_short": """🪟 कमरे को ताज़ी हवा चाहिए, पर बाहर धुआँ है।

✅ एक खिड़की 3-5 मिनट के लिए खोलें, फिर बंद कर दें।""",
    "win_shut": """🪟 अभी खिड़की बंद रखें: बाहर बहुत धुआँ है।

✅ इसकी जगह दूसरे कमरे का दरवाज़ा खोलें। प्यूरीफ़ायर हो तो चलाएँ।""",
    "safety": "सावधानी: बंद कमरे में कोयला, लकड़ी या गैस हीटर कभी न जलाएँ। गैस की गंध आए तो खिड़की-दरवाज़े खोलें और बाहर निकलें।",
    "done": "✅ कर लिया", "later": "❌ अभी नहीं",
    "done_reply": "💚 बहुत अच्छे! छोटी आदतें काम आती हैं।", "later_reply": "कोई बात नहीं, अगली बार।",
    "no_data": """अभी बाहर की हवा की जानकारी नहीं मिल रही, इसलिए सावधानी के लिए:

✅ बस एक काम: अभी खिड़कियाँ बंद रखें। एक घंटे बाद फिर /air देखें।""",
    "pick_city": "कौन सा शहर?", "saved": "सेव हो गया।",
    "need_consent": "इसके लिए मुझे आपका चैट नंबर सेव करना होगा। /start भेजें और हाँ दबाएँ।",
    "remind_on": "हो गया! मैं सुबह 7:00, शाम 6:30 और रात 9:30 बजे सुझाव भेजूँगा। बंद करने के लिए /stop भेजें।",
    "remind_off": "रोज़ के सुझाव बंद हैं।", "deleted": "आपकी सारी सेव की हुई जानकारी मिटा दी गई है।",
    "air_unsure": """बाहर की हवा की जानकारी पुरानी या कम है, इसलिए सावधानी के लिए:

✅ बस एक काम: अभी खिड़कियाँ बंद रखें और एक घंटे बाद फिर /air देखें।""",
    "other": "/air, /window या /cooking भेजें। और जानने के लिए /help भेजें।",
}}

BANDS_HI = {"Good": "अच्छी", "Satisfactory": "संतोषजनक", "Moderate": "मध्यम",
            "Poor": "खराब", "Very Poor": "बहुत खराब", "Severe": "गंभीर"}
CITIES_HI = {"Delhi": "दिल्ली", "Mohali": "मोहाली"}

# Telegram's command menu. The bot sets this by itself.
MENU = [("air", "Check the outside air"), ("window", "Open or shut the window?"),
        ("cooking", "What to do while cooking"), ("city", "Delhi or Mohali"),
        ("language", "English or हिंदी"), ("remind", "Get 3 short tips a day"),
        ("stop", "Stop the daily tips"), ("delete", "Erase my data"), ("help", "See everything")]