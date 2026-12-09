const translations = {
  "page-title": ["إعدادات حراجيوم", "Harajium Settings"],
  "accounts-aria": ["إعدادات الحسابات", "Account settings"],
  "haraj-icon": ["ح", "H"],
  "haraj-heading": ["حساب حراج", "Haraj account"],
  "haraj-help-label": ["تعليمات حساب حراج", "Haraj account help"],
  "haraj-subtitle": ["لتفعيل الإجراءات التي تحتاج حسابك", "For actions that require your account"],
  connected: ["متصل", "Connected"],
  saved: ["بيانات محفوظة", "Saved"],
  optional: ["اختياري", "Optional"],
  "phone-label": ["رقم الجوال أو اسم المستخدم", "Phone number or username"],
  "password-label": ["كلمة المرور", "Password"],
  "password-hint": ["لا تظهر كلمة المرور في الصفحة بعد حفظها.", "Your password won't be shown on this page after saving."],
  "stays-local": ["تبقى على جهازك", "Stays on this device"],
  "save-settings": ["حفظ", "Save"],
  "telegram-heading": ["تنبيهات تيليجرام", "Telegram notifications"],
  "telegram-help-label": ["تعليمات بوت تيليجرام", "Telegram bot help"],
  "telegram-subtitle": ["لإرسال التقارير والنتائج إليك", "Send reports and results to you"],
  linked: ["مربوط", "Connected"],
  "token-label": ["توكن البوت", "Bot token"],
  "chat-label": ["معرّف المحادثة (Chat ID)", "Chat ID"],
  "token-hint": ["لا تشارك التوكن مع أحد؛ من يملكه يستطيع التحكم بالبوت.", "Keep your token private; anyone who has it can control your bot."],
  "guide-eyebrow": ["خطوة بخطوة", "Step by step"],
  "guide-heading": ["اربط حراجيوم بمساعدك", "Connect Harajium to your assistant"],
  "guide-description": ["للاتصال من خدمة سحابية، أنشئ نفقًا واحدًا فقط: Cloudflare أو ngrok.", "To connect from a cloud service, create just one tunnel: Cloudflare or ngrok."],
  "cloudflare-intro": ["ثبّت", "Install"],
  "cloudflare-guide": ["من", "using"],
  "cloudflare-link": ["تعليمات Cloudflare الرسمية", "the official Cloudflare instructions"],
  "cloudflare-end": ["، ثم شغّل الأمر التالي في نافذة طرفية جديدة:", ", then run this command in a new terminal window:"],
  "copy-https": ["انسخ عنوان HTTPS الذي يظهر، وأضف إليه", "Copy the HTTPS address shown and add"],
  "ngrok-intro": ["ثبّت ngrok وسجّل الدخول حسب", "Install ngrok and sign in using"],
  "ngrok-link": ["دليل الإعداد الرسمي", "the official setup guide"],
  "ngrok-end": ["، ثم شغّل:", ", then run:"],
  "use-https": ["استخدم عنوان HTTPS الذي يظهر مع", "Use the HTTPS address shown, ending in"],
  "at-end": ["في نهايته.", ""],
  "connect-heading": ["اربط حراجيوم عبر Custom Connectors", "Connect Harajium through Custom Connectors"],
  "connect-description": ["افتح قسم الموصلات المخصصة في إعدادات المساعد لإنشاء اتصال بخادم حراجيوم.", "Open Custom Connectors in your assistant settings to connect to the Harajium server."],
  "connect-step-1": ["افتح قسم Custom Connectors في إعدادات المساعد.", "Open Custom Connectors in your assistant settings."],
  "connect-step-2": ["أنشئ موصلًا جديدًا واختر", "Create a new connector and select"],
  "connect-step-2-end": ["إذا طُلب نوع الاتصال.", "if asked for a connection type."],
  "connect-step-3": ["الصق رابط HTTPS للنفق المنتهي بـ", "Paste your HTTPS tunnel URL ending in"],
  "connect-step-3-end": ["في الموصل ثم احفظه.", "into the connector and save it."],
  "connect-step-4": ["إذا سُئلت عن طريقة المصادقة، اختر No Auth.", "If asked about authentication, select No Auth."],
  "local-use-only": ["للاستخدام على هذا الجهاز فقط", "For use on this device only"],
  warning: ["تنبيه:", "Warning:"],
  "security-warning": ["صفحة الإعدادات متاحة محليًا فقط ولا تمر عبر النفق. أما خادم MCP عبر النفق فلا يوفّر مصادقة واردة في هذا المشروع؛ لا تشارك رابط النفق علنًا وأوقفه عند الانتهاء.", "The settings page is only available locally and is not exposed through the tunnel. This project does not provide inbound authentication for the MCP server through the tunnel. Do not share the tunnel URL publicly, and stop it when finished."],
  "footer-tagline": ["إعداد بسيط، بحث أذكى", "Simple setup, smarter search"],
  "footer-storage": ["البيانات تُحفظ في ملف محلي ضمن مجلد المستخدم، بصيغة غير مشفّرة.", "Data is saved unencrypted in a local file in your user folder."],
  "haraj-setup": ["إعداد حراج", "Haraj setup"],
  "account-details": ["بيانات حسابك", "Your account details"],
  "haraj-purpose": ["ربط حساب حراج يفعّل ميزة المكاسرة والمساومة التلقائية في التعليقات على حراج.", "Connecting your Haraj account enables automatic bargaining and negotiation in Haraj comments."],
  "haraj-help-1": ["اكتب رقم الجوال المرتبط بحساب حراج أو اسم المستخدم.", "Enter the phone number or username for your Haraj account."],
  "haraj-help-2": ["أدخل كلمة المرور في الحقل المخصص.", "Enter your password in the password field."],
  "haraj-help-3": ["اضغط حفظ. يحاول الخادم تسجيل الدخول تلقائيًا، ويعيد المحاولة عند تشغيله لاحقًا.", "Select Save. The server will try to sign in automatically and retry the next time it starts."],
  "haraj-help-4": ["إذا تركت الحقلين فارغين، يستمر البحث دون تسجيل دخول.", "Leave both fields empty to search without signing in."],
  "haraj-dialog-warning": ["لا ترسل بيانات الدخول في محادثة المساعد. تُحفظ محليًا في ملف إعدادات، ولا تُعرض للذكاء الاصطناعي كمدخلات أدوات.", "Do not send your login details in the assistant chat. They are saved locally in a settings file and are not exposed to the AI as tool inputs."],
  "telegram-setup": ["إعداد تيليجرام", "Telegram setup"],
  "telegram-purpose": ["ربط تيليجرام يتيح لحراجيوم إرسال التقارير والنتائج إليك في محادثتك.", "Connecting Telegram lets Harajium send reports and results to you in your chat."],
  "token-id-heading": ["كيف تحصل على التوكن والـ ID؟", "How do I get the token and ID?"],
  "telegram-help-1a": ["افتح", "Open"],
  "botfather-link": ["BotFather الرسمي", "the official BotFather"],
  "telegram-help-1b": ["، ثم أرسل", ", send"],
  "and-follow": ["واتبع الخطوات.", "and follow the steps."],
  "telegram-help-2": ["انسخ التوكن الذي يرسله BotFather والصقه في حقل توكن البوت.", "Copy the token from BotFather and paste it into the bot token field."],
  "telegram-help-3a": ["ابدأ محادثة مع بوتك وأرسل له", "Start a chat with your bot and send it"],
  "telegram-help-4a": ["لمعرفة معرّفك الرقمي، استخدم بوتًا موثوقًا مثل", "To find your numeric ID, use a trusted bot such as"],
  "telegram-help-4b": ["وانسخ قيمة ID إلى الحقل.", "and copy the ID into the field."],
  "telegram-help-5": ["احفظ الإعدادات. اترك الحقول فارغة لاحقًا إذا أردت الاحتفاظ بالقيم الحالية.", "Save your settings. Later, leave the fields empty to keep their current values."],
  "telegram-dialog-warning": ["التوكن سرّ خاص: لا تنشره ولا ترسله للمساعد. إذا انكشف، ألغِه من BotFather وأنشئ توكنًا جديدًا.", "Your token is a secret: never publish it or send it to the assistant. If exposed, revoke it through BotFather and create a new one."],
  "close-label": ["إغلاق", "Close"],
  "phone-placeholder": ["مثال: 05xxxxxxxx أو اسم المستخدم", "e.g. 05xxxxxxxx or username"],
  "phone-placeholder-saved": ["اتركه فارغًا للاحتفاظ بالقيمة المحفوظة", "Leave blank to keep the saved value"],
  "password-placeholder": ["أدخل كلمة مرور حساب حراج", "Enter your Haraj account password"],
  "password-placeholder-saved": ["اتركها فارغة للاحتفاظ بكلمة المرور", "Leave blank to keep the saved password"],
  "token-placeholder": ["الصقه من BotFather", "Paste it from BotFather"],
  "token-placeholder-saved": ["اتركه فارغًا للاحتفاظ بالتوكن", "Leave blank to keep the saved token"],
  "chat-placeholder": ["مثال: 123456789", "e.g. 123456789"],
  "chat-placeholder-saved": ["اتركه فارغًا للاحتفاظ بالمعرّف", "Leave blank to keep the saved ID"],
};

const messageTranslations = new Map([
  ["تم حفظ الإعدادات. تبقى بيانات حراج كما هي.", "Settings saved. Your Haraj details are unchanged."],
  ["تم الحفظ. أكمل رقم/اسم المستخدم وكلمة المرور لتفعيل تسجيل الدخول.", "Saved. Complete your username and password to enable sign-in."],
  ["تم الحفظ وتسجيل الدخول إلى حراج بنجاح.", "Saved and signed in to Haraj successfully."],
  ["تم حفظ البيانات، لكن تعذّر تسجيل الدخول الآن. يستمر البحث دون تسجيل دخول.", "Settings saved, but sign-in failed. Search will continue without signing in."],
  ["تجاوز أحد الحقول الحد المسموح. راجع البيانات وحاول مرة أخرى.", "A field exceeds the allowed length. Check your entries and try again."],
  ["تعذّر حفظ الإعدادات محليًا. راجع صلاحيات مجلد المستخدم ثم أعد المحاولة.", "Could not save settings locally. Check your user folder permissions and try again."],
]);

document.querySelectorAll("[data-dialog]").forEach((button) => {
  button.addEventListener("click", () => {
    const dialog = document.getElementById(button.dataset.dialog);
    if (dialog instanceof HTMLDialogElement) {
      dialog.showModal();
    }
  });
});

document.querySelectorAll("dialog").forEach((dialog) => {
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) {
      dialog.close();
    }
  });
});

function setLanguage(language) {
  const isEnglish = language === "en";
  document.documentElement.lang = language;
  document.documentElement.dir = isEnglish ? "ltr" : "rtl";
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const translation = translations[element.dataset.i18n];
    if (translation) {
      element.textContent = translation[isEnglish ? 1 : 0];
    }
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((element) => {
    const translation = translations[element.dataset.i18nAria];
    if (translation) {
      element.setAttribute("aria-label", translation[isEnglish ? 1 : 0]);
    }
  });
  document.querySelectorAll("[data-i18n-alt]").forEach((element) => {
    const translation = translations[element.dataset.i18nAlt];
    if (translation) {
      element.setAttribute("alt", translation[isEnglish ? 1 : 0]);
    }
  });
  document.querySelectorAll("[data-i18n-title]").forEach((element) => {
    const translation = translations[element.dataset.i18nTitle];
    if (translation) {
      element.textContent = translation[isEnglish ? 1 : 0];
    }
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
    const translation = translations[element.dataset.i18nPlaceholder];
    if (translation) {
      element.setAttribute("placeholder", translation[isEnglish ? 1 : 0]);
    }
  });
  document.querySelectorAll("[data-i18n-message]").forEach((element) => {
    if (element.dataset.arMessage === undefined) {
      element.dataset.arMessage = element.textContent.trim();
    }
    const arabicMessage = element.dataset.arMessage;
    element.textContent = isEnglish
      ? (messageTranslations.get(arabicMessage) || arabicMessage)
      : arabicMessage;
  });
  const toggle = document.querySelector("[data-language-toggle]");
  toggle.textContent = isEnglish ? "العربية" : "English";
  toggle.setAttribute("aria-label", isEnglish ? "التبديل إلى العربية" : "Switch to English");
}

document.querySelector("[data-language-toggle]").addEventListener("click", () => {
  const language = document.documentElement.lang === "ar" ? "en" : "ar";
  setLanguage(language);
  localStorage.setItem("harajium-language", language);
});

setLanguage(localStorage.getItem("harajium-language") === "en" ? "en" : "ar");
