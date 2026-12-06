<div dir="rtl">

# مختبر GRC

مساحة تدريب عملية على الحوكمة والمخاطر والامتثال، من ثلاثة أجزاء مستقلة.

| الجزء | الوصف | الفتح |
| --- | --- | --- |
| [١. المختبر والقضايا](#١-المختبر-والقضايا) | منصة CISO Assistant مع ضوابط ECC-2:2024 ولوحة تحكم وثلاث قضايا عملية | [تشغيل في Codespaces](https://codespaces.new/cybers-sa/grc-bootcamp-lab?hide_repo_select=true&ref=main&geo=EuropeWest&machine=basicLinux32gb) |
| [٢. GRC Workday](#٢-grc-workday) | يوم عمل كامل لأخصائي GRC بقرارات حقيقية وتقرير في النهاية | [فتح الصفحة](https://cybers-sa.github.io/grc-bootcamp-lab/workday/) |
| [٣. GRC Arena](#٣-grc-arena) | ألعاب سريعة في المخاطر والضوابط والمعالجة | [فتح الصفحة](https://cybers-sa.github.io/grc-bootcamp-lab/arena/) |

---

## ١. المختبر والقضايا

بيئة جاهزة على منصة **CISO Assistant** مفتوحة المصدر، وفيها ضوابط الهيئة الوطنية للأمن السيبراني **ECC-2:2024** جاهزة للتحميل. تعمل من المتصفح عبر **GitHub Codespaces** بدون تثبيت.

📄 [تحميل الدليل بصيغة PDF](docs/GRC-Lab-Guide.pdf)

**المتطلبات:** حساب GitHub مجاني ومتصفح حديث (Chrome أو Edge).

### لوحة التحكم والقضايا

بعد فتح الـ Codespace تظهر لوحة **GRC Console** على المنفذ 8000 (تُفتح تلقائيًا). منها:

- تشغيل المنصة وإيقافها وإعادة تشغيلها وعرض بيانات الدخول، بدون أوامر.
- ثلاث قضايا عملية: تقييم المخاطر، ربط الملاحظات بضوابط ECC-2:2024، نسبة الامتثال.
- تحقق تلقائي من الإجابات مع تلميحات، ثم مسودة تقرير تتعبأ من إجاباتك وتنزّل بصيغة Markdown.
- واجهة بالعربية أو الإنجليزية من زر اللغة.

إذا أُغلقت اللوحة: `bash bin/dashboard`

### الخطوة 1: أنشئ الـ Codespace

1. اضغط الزر التالي:

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/cybers-sa/grc-bootcamp-lab?hide_repo_select=true&ref=main&geo=EuropeWest&machine=basicLinux32gb)

2. تأكد من الإعدادات: **Region: Europe West** و **Machine type: 2-core**.
3. اضغط **Create codespace**.

### الخطوة 2: انتظر التجهيز

يفتح محرر في المتصفح وتحته طرفية (Terminal). أول مرة يحمّل المنصة، وتأخذ من **5 إلى 15 دقيقة**.

<img src="docs/images/02-setup.png" width="800">

عند الجاهزية تظهر رسالة **CISO Assistant is ready** مع الرابط وبيانات حساب الأدمن. تُحفظ البيانات أيضًا في ملف `admin-credentials.txt`.

<img src="docs/images/03-ready.png" width="800">

### الخطوة 3: ادخل المنصة

1. اضغط **Ctrl** مع النقر على الرابط الظاهر في الطرفية، أو افتح تبويب **Ports** ثم المنفذ **8080**.
2. سجّل الدخول بالإيميل وكلمة المرور.
3. غيّر كلمة المرور من زر **⋮** بجانب الإيميل أسفل القائمة.

<img src="docs/images/04-login.png" width="800">

<img src="docs/images/05-dashboard.png" width="800">

### الخطوة 4: حمّل ضوابط ECC

1. من القائمة: **CATALOG** ← **Libraries**
2. ابحث عن **ECC** واختر **Essential Cybersecurity Controls (ECC-2:2024)**
3. اضغط زر التحميل مرة واحدة.
4. تأكد من وجوده في **CATALOG** ← **Frameworks**.

<img src="docs/images/06-ecc-framework.png" width="800">

> إذا ظهرت رسالة **Failed to load library** بعد ضغطة ثانية، فالإطار محمّل من الضغطة الأولى.

### مشاركة المنصة مع الفريق

1. من تبويب **Ports**، اضغط بالزر الأيمن على المنفذ **8080**.
2. اختر **Port Visibility** ← **Public**.
3. شارك الرابط مع أعضاء الفريق، وأنشئ لكل عضو حسابًا من **ORGANIZATION** ← **Users**.

> الرابط يعمل فقط أثناء تشغيل الـ Codespace، وأي شخص لديه الرابط يصل لصفحة الدخول. استخدم بيانات تدريبية فقط.

### الإيقاف وإعادة التشغيل

- **الإيقاف:** من [github.com/codespaces](https://github.com/codespaces) اضغط **⋯** ثم **Stop codespace** بعد كل جلسة. يتوقف تلقائيًا بعد 30 دقيقة بدون استخدام.
- **إعادة التشغيل:** افتحه من نفس الصفحة، وتعمل المنصة تلقائيًا والبيانات محفوظة. إذا لم تعمل، اكتب في الطرفية:

```
bash start.sh
```

### الاستهلاك المجاني

| البند | الحساب المجاني شهريًا |
| --- | --- |
| ساعات الحوسبة | 120 ساعة، تعادل 60 ساعة تشغيل على جهاز 2-core |
| التخزين | 15 جيجا، ويُحتسب حتى لو كان الـ Codespace موقفًا |

تابع الاستهلاك من [github.com/settings/billing](https://github.com/settings/billing)، واحذف الـ Codespace بعد نهاية المعسكر.

### حل المشاكل

| المشكلة | الحل |
| --- | --- |
| رسالة `The platform did not start in time` | شغّل `bash start.sh` مرة ثانية |
| الطرفية توقفت بدون رسالة الجاهزية | شغّل `bash start.sh` |
| الصفحة لا تفتح | تأكد أن الـ Codespace يعمل، وافتح المنفذ 8080 من تبويب **Ports** |
| عرض سبب أي خطأ | `docker compose logs --tail=30 backend` |

---

## ٢. GRC Workday

يوم عمل كامل لأخصائي GRC في شركة Nimbus Logistics قبل تدقيق خارجي. تصلك تسع مهام بالتسلسل عبر البريد من زملاء الشركة، وكل مهمة تحتاج قرارًا عمليًا:

1. مراجعة السياسة
2. تقييم المخاطر
3. قياس الامتثال
4. خطة المعالجة
5. مراجعة المورد
6. طلب استثناء
7. حادثة تصيد
8. أدلة التدقيق
9. التقرير للإدارة

في النهاية درجة ورتبة وتقرير يومي يُحمَّل. يعمل على الجوال والحاسب، وفيه زر لإعادة تعيين اليوم.

🔗 https://cybers-sa.github.io/grc-bootcamp-lab/workday/

---

## ٣. GRC Arena

ألعاب سريعة تعمل من المتصفح: سباق المخاطر، مطابقة الضوابط، اختيار المعالجة، والحلبة المختلطة. نقاط وسلاسل ورتب وزر نسخ النتيجة.

🔗 https://cybers-sa.github.io/grc-bootcamp-lab/arena/

</div>
