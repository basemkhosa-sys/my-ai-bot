# 🤖 دليل الرفع الكامل - من الهاتف فقط

## الملفات المطلوبة (3 ملفات فقط):
- bot.py
- requirements.txt
- Procfile

---

## الخطوة 1 — احصل على Groq API Key (مجاني دائم)
1. افتح: console.groq.com
2. سجّل بحساب Google أو GitHub
3. اضغط: API Keys → Create API Key
4. انسخ المفتاح (يبدأ بـ gsk_...)

---

## الخطوة 2 — احصل على Telegram Token
1. افتح تيليغرام → ابحث @BotFather
2. أرسل: /newbot
3. اختر اسماً للبوت
4. انسخ الـ Token

---

## الخطوة 3 — ارفع على GitHub
1. افتح github.com من هاتفك
2. اضغط + → New repository
3. الاسم: my-ai-bot → Create
4. اضغط uploading an existing file
5. ارفع الملفات الثلاثة
6. اضغط Commit changes

---

## الخطوة 4 — انشر على Koyeb (مجاني دائم)
1. افتح koyeb.com
2. سجّل بحساب GitHub
3. اضغط: Create App
4. اختر: GitHub → my-ai-bot
5. في Run command اكتب: python bot.py
6. اضغط: Environment Variables وأضف:
   - TELEGRAM_TOKEN = (التوكن من BotFather)
   - GROQ_API_KEY = (المفتاح من Groq)
7. اضغط: Deploy ✅

---

## البوت جاهز! اذهب لتيليغرام وكلّمه 🎉

### الأوامر:
- /start — القائمة الرئيسية
- /chat — محادثة ذكية
- /auto — AutoGPT تلقائي
- /clear — مسح المحادثة
- /help — المساعدة
