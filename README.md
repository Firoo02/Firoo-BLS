# BLS Radar (رادار مواعيد BLS)

> أداة شخصية غير رسمية، ولا علاقة لها بشركة BLS International.
> بتنبّهك بس: ما بتحجزش، وما بتحلّش شبكة الأرقام ولا بتتخطى أي حماية، وبتقف لوحدها لو الموقع قال "Too Many Requests".
> الحالة: خطوات الموقع اتراجعت يدويًا على الموقع الحي، لكن السكريبت نفسه لسه ما اتجربش من أول لآخر على جهاز حقيقي. استخدم حسابك إنت والتزم بشروط الموقع.

## الشرح بالعربي (ويندوز)

### إيه اللي بتعمله
بتفتح كروم، وكل ساعة تقريبًا بتفحص صفحة حجز موعد تأشيرة إسبانيا في مصر (BLS)، وتشوف لو ظهرت رسالة "No Appointments Available" ولا لأ. لو الرسالة مش موجودة بتنبّهك عشان تفتح وتحجز بنفسك.

### التركيب (مرة واحدة)
1. نزّل Python 3.11 أو أحدث من python.org. وقت التثبيت علّم على "Add Python to PATH".
2. تأكد إن Google Chrome متثبت.
3. افتح فولدر الأداة، واضغط على شريط العنوان واكتب `cmd` ثم Enter.
4. اكتب الأمرين دول واحد بعد التاني:
   ```
   pip install -r requirements.txt
   playwright install chrome
   ```

### التشغيل
1. اكتب: `python bls_watch.py`
2. هيفتح شباك كروم على موقع BLS. سجّل دخول بحسابك إنت بإيدك (الإيميل، شبكة الأرقام، الباسورد). الباسورد عمره ما بيتكتب في أي ملف. الجلسة بتتحفظ في فولدر المستخدم بتاعك على الجهاز.
3. سيب الشباك مفتوح وسيب الجهاز شغال. الأداة هتفحص لوحدها.
4. ملف `bls_watch.log` جنب السكريبت بيسجل كل فحص.

### التنبيهات
- لو الصفحة ما قالتش "No Appointments Available": صوت صفير، وإشعار على ويندوز، ورسالة تيليجرام لو ظبطتها. افتح الشباك وشوف بنفسك، الأداة ما بتحجزش. ولو حصل حجز فالموقع هيبعت إيميل لازم تضغط فيه "قبول".
- لو الموقع طلب منك دخول تاني أو شبكة الأرقام: الأداة بتنبّهك وتستناك لحد 15 دقيقة. حلّها بإيدك في الشباك.
- لو الموقع قال "Too Many Requests": الأداة بتقف خالص. استنى كام ساعة قبل ما تشغلها تاني.

### تيليجرام (اختياري)
1. كلّم @BotFather في تيليجرام واعمل بوت جديد بالأمر /newbot، وخد الـ token.
2. ابعت أي رسالة للبوت بتاعك، وبعدين افتح في المتصفح: `https://api.telegram.org/bot<TOKEN>/getUpdates` وهتلاقي رقم الـ chat id.
3. في cmd اكتب:
   ```
   setx TG_BOT_TOKEN "التوكن_بتاعك"
   setx TG_CHAT_ID "رقم_الشات"
   ```
4. اقفل cmd وافتحه من جديد قبل ما تشغل الأداة.

### تغيير المواقع والفئات
افتح `bls_watch.py` بأي محرر نصوص. في أول الملف هتلاقي:
- `LOCATIONS`: المدن، مثلًا `["Cairo"]` بس أو `["Cairo", "Alexandria"]`.
- `CATEGORIES`: الفئات، مثلًا `["Normal", "Prime Time"]`. فئة `Premium` ليها رسوم صالة فخمة، ما حطيتهاش افتراضيًا.
- `CHECK_EVERY_MIN`: الفاصل بين كل جولة بالدقائق. الأقل المسموح 30. مش أنصح بأقل من 60 عشان الحساب ما يتقفلش.
- `ACTIVE_HOURS`: ساعات الفحص بتوقيت جهازك، الافتراضي من 8 لـ 17.

### الحدود (اقرأها)
- الجلسة بتنتهي بسرعة، فهتضطر تدخل وتحل شبكة الأرقام بإيدك كام مرة في اليوم.
- الجهاز لازم يفضل شغال وكروم مفتوح.
- موقع BLS ممكن يغيّر صفحاته، وساعتها الأداة ممكن تحتاج تعديل.
- كل المواعيد بتتفتح من الحكومة على فترات غير معروفة، فمفيش ضمان إنك تلحق موعد.
- الأداة ما بتحجزش ولا هتحجز.

## English (short)

What it does: opens Chrome and, about once an hour, checks the BLS Spain Egypt booking page. If the page does not show "No Appointments Available", it beeps, shows a Windows toast and optionally sends a Telegram message. It never books, never solves or bypasses the number-grid, never changes IP, and stops on "Too Many Requests".

Setup (Windows):
1. Install Python 3.11+ (tick "Add to PATH") and Google Chrome.
2. In the tool folder run: `pip install -r requirements.txt` then `playwright install chrome`.
3. Optional Telegram: create a bot with @BotFather, then `setx TG_BOT_TOKEN "..."` and `setx TG_CHAT_ID "..."`, and reopen the terminal.
4. Run `python bls_watch.py`, log in by hand in the Chrome window with your own BLS account, leave it open.

Edit locations, categories, interval and active hours at the top of `bls_watch.py`. Minimum interval is 30 minutes.

Limits: sessions expire, so you will need to log in or solve the grid by hand now and then. The PC must stay on. The site can change and break the script. Not tested end to end on a real PC yet. Unofficial, use at your own risk and follow the site terms.
