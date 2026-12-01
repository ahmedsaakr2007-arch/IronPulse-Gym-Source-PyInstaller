"""English / Arabic support. Pages are written in English and translated on the way out when the lang cookie is 'ar'."""
from __future__ import annotations

import re

AR: dict[str, str] = {
    # navigation and pages
    "Dashboard": "لوحة التحكم", "Members": "الأعضاء", "Classes": "الحصص", "Personal training": "التدريب الشخصي",
    "Check-in desk": "مكتب تسجيل الدخول", "Billing": "الفواتير والمدفوعات", "Leads": "العملاء المحتملون", "Plans": "الاشتراكات",
    "Trainers and payroll": "المدربون والرواتب", "Expenses": "المصروفات", "Reports": "التقارير", "Equipment": "المعدات",
    "News": "الأخبار", "Staff": "الموظفون", "Member portal": "بوابة الأعضاء", "Member portal ↗": "بوابة الأعضاء ↗",
    "Sign out": "تسجيل الخروج", "Sign in": "تسجيل الدخول", "Staff sign in": "دخول الموظفين", "Member sign in": "دخول الأعضاء",
    "Run the club: members, classes, billing and reports.": "أدر النادي: الأعضاء والحصص والفواتير والتقارير.",
    "Demo accounts (click to fill)": "حسابات تجريبية (اضغط للتعبئة)", "Owner · sees everything": "المالك · يرى كل شيء",
    "Manager · no staff admin": "المدير · بدون إدارة الموظفين", "Front desk · no reports or payroll": "الاستقبال · بدون التقارير والرواتب",
    "Coach · classes and members": "المدرب · الحصص والأعضاء", "Members sign in at": "يدخل الأعضاء من",
    "Username": "اسم المستخدم", "Email": "البريد الإلكتروني", "Password": "كلمة المرور",
    "Wrong username or password": "اسم المستخدم أو كلمة المرور غير صحيحة",
    "Wrong email or password": "اسم المستخدم أو كلمة المرور غير صحيحة",
    "No access": "لا توجد صلاحية", ") cannot open this page. Ask the owner.": ") لا يستطيع فتح هذه الصفحة. اسأل المالك.",
    "Your role (": "دورك (", "Back to dashboard": "العودة للوحة التحكم", "Back": "رجوع",
    "IronPulse Gym": "نادي أيرون بالس", "IronPulse Members": "أعضاء أيرون بالس", "IronPulse": "أيرون بالس",
    "Owner": "المالك", "Manager": "المدير", "Frontdesk": "الاستقبال", "Coach": "المدرب", "Front desk": "الاستقبال",
    # dashboard
    "Active members": "الأعضاء النشطون", "Check-ins today": "تسجيلات الدخول اليوم", "Collected this month": "المحصّل هذا الشهر",
    "Balance due": "الرصيد المستحق", "Expiring within 7 days": "تنتهي خلال 7 أيام", "Nobody is about to expire.": "لا أحد على وشك الانتهاء.",
    "Live activity": "النشاط المباشر", "Today's classes": "حصص اليوم", "No classes today.": "لا توجد حصص اليوم.",
    "Check-ins, last 14 days": "تسجيلات الدخول آخر 14 يوم", "Latest payments": "آخر المدفوعات", "Latest entries": "آخر الإدخالات",
    "Revenue collected (EGP, 6 months)": "الإيرادات المحصّلة (جنيه، 6 أشهر)", "New members per month": "الأعضاء الجدد شهريًا",
    "people trained in the last 90 minutes": "أشخاص تدربوا في آخر 90 دقيقة", "Hi": "أهلاً", "Active:": "النشطون:",
    "Unpaid (": "غير مدفوعة (", "invoices)": "فواتير)", "bar chart": "رسم بياني",
    # members
    "+ New member": "+ عضو جديد", "New member": "عضو جديد", "Add a member": "إضافة عضو", "Create member": "إنشاء عضو",
    "Search members": "ابحث في الأعضاء", "Search name, code, phone, email": "ابحث بالاسم أو الكود أو الهاتف أو البريد",
    "Status filter": "تصفية الحالة", "Filter": "تصفية", "Full name *": "الاسم الكامل *", "Gender": "النوع", "Male": "ذكر", "Female": "أنثى",
    "Date of birth": "تاريخ الميلاد", "Birthday": "تاريخ الميلاد", "Phone": "الهاتف", "Emergency contact": "جهة اتصال للطوارئ",
    "Emergency": "الطوارئ", "Starting plan": "الاشتراك المبدئي", "Liability waiver signed": "تم توقيع إقرار المسؤولية",
    "Waiver": "الإقرار", "No waiver": "لا يوجد إقرار", "Sign waiver": "توقيع الإقرار", "Profile": "الملف الشخصي", "ID card": "بطاقة العضوية",
    "Print card": "طباعة البطاقة", "Print": "طباعة", "Member code": "كود العضو", "Member code or PIN": "كود العضو أو الرقم السري",
    "Membership actions": "إجراءات العضوية", "Renew or change plan": "تجديد أو تغيير الاشتراك", "Mark first invoice as paid": "تسجيل أول فاتورة كمدفوعة",
    "Freeze days": "أيام التجميد", "Freeze": "تجميد", "Unfreeze (frozen to": "إلغاء التجميد (مجمّد حتى", "Suspend": "إيقاف", "Reinstate": "إعادة تفعيل",
    "Suspend this member?": "هل تريد إيقاف هذا العضو؟", "Body progress": "تقدم الجسم", "Weight": "الوزن", "Weight kg": "الوزن كجم",
    "Body fat": "نسبة الدهون", "Fat %": "الدهون %", "Chest": "الصدر", "Waist": "الخصر", "No measurements yet.": "لا توجد قياسات بعد.",
    "Coach notes": "ملاحظات المدرب", "Save notes": "حفظ الملاحظات", "Notes": "ملاحظات", "Note": "ملاحظة", "Recent visits": "آخر الزيارات",
    "My recent visits": "زياراتي الأخيرة", "Visits in 30 days": "الزيارات في 30 يومًا", "Visits left": "الزيارات المتبقية",
    "Visits (punch card)": "الزيارات (كارت الزيارات)", "visits left": "زيارات متبقية", "Valid until": "صالح حتى", "Valid days": "أيام الصلاحية",
    "No plan yet": "لا يوجد اشتراك", "Plan · ends": "الاشتراك · ينتهي", "Next →": "التالي ←", "← Prev": "→ السابق",
    "Member": "العضو", "Name": "الاسم", "Plan": "الاشتراك", "Status": "الحالة", "Actions": "إجراءات", "Code": "الكود", "PIN": "الرقم السري",
    "Save": "حفظ", "Add": "إضافة", "Cancel": "إلغاء", "Show": "عرض", "Move": "نقل", "Move to": "نقل إلى", "Done": "تم", "Book": "حجز",
    "History": "السجل", "Health": "الصحة", "Focus": "التركيز", "Role": "الدور", "Type": "النوع", "Title": "العنوان", "Message": "الرسالة",
    "Description": "الوصف", "Category": "الفئة", "Amount": "المبلغ", "Amount EGP": "المبلغ بالجنيه", "Price EGP": "السعر بالجنيه",
    "Date": "التاريخ", "Time": "الوقت", "When": "متى", "Method": "طريقة الدفع", "Month": "الشهر", "Minutes": "دقائق", "Source": "المصدر",
    "Active": "نشط", "Expired": "منتهي", "Frozen": "مجمّد", "Suspended": "موقوف", "Cancelled": "ملغي", "Overdue": "متأخر", "Paid": "مدفوع",
    "Denied": "مرفوض", "Access OK": "الدخول مسموح", "Can enter": "يمكنه الدخول", "Can open": "يمكنه الفتح", "Needs service": "يحتاج صيانة",
    "Serviced / OK": "تمت الصيانة / سليم", "Out of order": "عطلان", "Today": "اليوم", "Hi,": "أهلاً،",
    # classes
    "Class schedule": "جدول الحصص", "Schedule a class": "جدولة حصة", "Add to schedule": "إضافة للجدول", "Repeat weekly (times)": "تكرار أسبوعي (مرات)",
    "Class": "الحصة", "Room": "القاعة", "Roster": "قائمة الحضور", "Mark attended": "تسجيل الحضور", "No-show": "لم يحضر", "Cancel class": "إلغاء الحصة",
    "Cancel the whole class": "إلغاء الحصة بالكامل", "Cancel this class for everyone?": "هل تريد إلغاء هذه الحصة للجميع؟", "Week of": "أسبوع",
    "This week": "هذا الأسبوع", "Classes and training": "الحصص والتدريب", "Classes taught": "الحصص المُدرَّسة", "My classes": "حصصي",
    "Book a class this week": "احجز حصة هذا الأسبوع", "Book a session": "احجز جلسة", "PT with": "تدريب شخصي مع", "PT sessions": "جلسات التدريب الشخصي",
    "· FULL": "· ممتلئة", "Studio A": "استوديو أ", "Studio B": "استوديو ب", "Main floor": "الصالة الرئيسية", "Zone": "المنطقة",
    "When the class is full the member joins the waitlist and moves up automatically after a cancellation.":
        "عندما تمتلئ الحصة ينضم العضو لقائمة الانتظار ويتقدم تلقائيًا بعد أي إلغاء.",
    "Most attended classes": "الحصص الأكثر حضورًا", "Class no-show rate:": "نسبة الغياب عن الحصص:", "Waitlist": "قائمة الانتظار", "waitlist": "قائمة الانتظار",
    "Booked": "محجوز", "booked": "محجوز", "Attended": "حضر", "attended": "حضر", "Power Lifting": "رفع الأثقال", "Vinyasa Yoga": "يوجا فينياسا",
    "HIIT Burn": "حرق الدهون HIIT", "Spin Ride": "سباق الدراجات", "Boxing Basics": "أساسيات الملاكمة", "Mobility Flow": "مرونة وحركة",
    "All levels": "كل المستويات", "Beginner": "مبتدئ", "Intermediate": "متوسط", "Level": "المستوى", "Capacity": "السعة",
    "Squat, bench and deadlift technique and programming.": "تقنية السكوات والبنش والديدليفت والبرمجة.",
    "Flowing yoga with breath work.": "يوجا انسيابية مع تمارين التنفس.", "High intensity intervals, 45 minutes.": "فترات عالية الشدة، 45 دقيقة.",
    "Indoor cycling to music.": "سباق دراجات داخلي على الموسيقى.", "Pads, bag work and footwork.": "تمرين على الوسادات والكيس وحركة القدمين.",
    "Stretching and recovery.": "إطالة واستشفاء.",
    # check-in
    "Check in": "تسجيل دخول", "Check-in": "تسجيل الدخول", "Scan a member card or type the code (GM1001) or the 4-digit PIN. Expired, frozen or empty passes are refused.":
        "امسح بطاقة العضو أو اكتب الكود (GM1001) أو الرقم السري المكوّن من 4 أرقام. الاشتراكات المنتهية أو المجمّدة أو الفارغة تُرفض.",
    "Scan at the front desk or type the code at the kiosk. PIN": "امسح عند الاستقبال أو اكتب الكود عند الجهاز. الرقم السري",
    "Membership suspended": "العضوية موقوفة", "No active plan": "لا يوجد اشتراك نشط", "No visits left on the pass": "لا توجد زيارات متبقية في الكارت",
    "Member not found": "العضو غير موجود", "Already checked in a moment ago": "سجّل دخوله منذ لحظات", "No member with that code or PIN": "لا يوجد عضو بهذا الكود أو الرقم السري",
    "Wrong member code or PIN": "كود العضو أو الرقم السري غير صحيح", "Plan expired": "انتهى الاشتراك",
    # billing
    "Invoices": "الفواتير", "Invoice": "فاتورة", "New invoice": "فاتورة جديدة", "Create invoice": "إنشاء فاتورة", "Issued": "تاريخ الإصدار",
    "Billed": "المفوتَر", "Balance": "الرصيد", "Pay": "دفع", "Paid now": "المدفوع الآن", "Payment": "دفعة", "Payment method": "طريقة الدفع",
    "Locker rental, protein shake…": "إيجار خزانة، بروتين شيك…", "Ends": "ينتهي", "· due": "· مستحق", "· collected": "· محصّل", "· outstanding": "· متبقي",
    "cash": "نقدًا", "card": "بطاقة", "transfer": "تحويل", "wallet": "محفظة إلكترونية", "check": "شيك", "Membership": "العضوية", "membership": "عضوية",
    "Total": "الإجمالي", "Due": "المستحق", "Due date": "تاريخ الاستحقاق", "Number": "الرقم",
    # leads
    "Leads pipeline": "مسار العملاء المحتملين", "Add lead": "إضافة عميل محتمل", "Lead funnel:": "قمع العملاء:", "prospects": "عملاء محتملون",
    "Best sources": "أفضل المصادر", "Make member + free trial": "تحويل لعضو + تجربة مجانية", "New": "جديد", "Contacted": "تم التواصل", "Trial booked": "حُجزت تجربة",
    "Joined": "انضم", "Lost": "خسرناه", "Instagram": "إنستجرام", "Walk-in": "زيارة مباشرة", "Friend referral": "ترشيح من صديق",
    "Website form": "نموذج الموقع", "Facebook": "فيسبوك", "Flyer": "منشور ورقي", "Google search": "بحث جوجل", "Assigned": "المسؤول", "Other": "أخرى",
    "Asked about annual price": "سأل عن سعر الاشتراك السنوي", "Wants evening classes": "يريد حصصًا مسائية", "Coming with a friend": "سيأتي مع صديق",
    "Needs a women-only hour": "تحتاج ساعة للسيدات فقط", "· joined": "· انضم",
    # plans
    "Membership plans": "اشتراكات العضوية", "Add a plan": "إضافة اشتراك", "Add plan": "إضافة اشتراك", "Active plans": "الاشتراكات النشطة",
    "Recurring, punch cards, drop-ins and free trials.": "اشتراكات متجددة وكروت زيارات وزيارات يومية وتجارب مجانية.",
    "Monthly Standard": "الشهري العادي", "Quarterly Plus": "ربع سنوي بلس", "Annual Elite": "السنوي المميز", "10-Visit Punch Card": "كارت 10 زيارات",
    "Day Pass": "تذكرة يوم", "7-Day Free Trial": "تجربة مجانية 7 أيام", "Full gym floor access, locker and 2 classes a week.": "دخول كامل للجيم وخزانة وحصتان أسبوعيًا.",
    "3 months, unlimited classes and 1 free PT session.": "3 أشهر، حصص غير محدودة وجلسة تدريب شخصي مجانية.",
    "12 months, everything included plus 4 PT sessions.": "12 شهرًا، كل شيء مشمول مع 4 جلسات تدريب شخصي.",
    "Ten visits, valid for 4 months.": "عشر زيارات صالحة لمدة 4 أشهر.", "One-off visit for travelers and first-timers.": "زيارة لمرة واحدة للمسافرين وأول مرة.",
    "Free week to try the gym.": "أسبوع مجاني لتجربة الجيم.", "recurring": "متجدد", "punchcard": "كارت زيارات", "dropin": "زيارة يومية", "trial": "تجربة",
    "days": "يوم", "visits": "زيارات", "Visits": "الزيارات",
    # trainers / payroll
    "Trainers": "المدربون", "Pay for": "راتب", "Total payroll:": "إجمالي الرواتب:", "Pay = classes taught x class rate + personal sessions x PT rate":
        "الراتب = الحصص المُدرَّسة × سعر الحصة + الجلسات الشخصية × سعر الجلسة",
    "Strength and powerlifting": "القوة ورفع الأثقال", "Yoga and mobility": "اليوجا والمرونة", "HIIT and conditioning": "HIIT واللياقة",
    "Cycling and cardio": "الدراجات والكارديو", "Boxing and MMA": "الملاكمة وفنون القتال", "Ten years coaching strength athletes.": "عشر سنوات في تدريب لاعبي القوة.",
    "RYT-500 yoga teacher.": "مدرّبة يوجا معتمدة RYT-500.", "Former national sprinter.": "عدّاء سابق في المنتخب الوطني.",
    "Spin instructor and nutrition coach.": "مدربة سبين ومدربة تغذية.", "Amateur boxing champion.": "بطل ملاكمة هواة.",
    # expenses / reports / equipment
    "Expenses (EGP)": "المصروفات (جنيه)", "Record expense": "تسجيل مصروف", "This month by category": "هذا الشهر حسب الفئة", "Profit by month": "الربح شهريًا",
    "Retention:": "نسبة الاستمرار:", "Busy hours (check-ins, last 90 days)": "ساعات الذروة (تسجيلات الدخول، آخر 90 يوم)", "Rent": "الإيجار", "Electricity": "الكهرباء",
    "Salaries": "الرواتب", "Cleaning": "النظافة", "Marketing": "التسويق", "Maintenance": "الصيانة", "Machine": "الجهاز", "Last service": "آخر صيانة",
    "Next service": "الصيانة القادمة", "Cardio": "كارديو", "Strength": "قوة", "Studio": "استوديو", "Free weights": "أوزان حرة", "Boxing": "ملاكمة",
    "Treadmill": "جهاز مشي", "Rowing Machine": "جهاز تجديف", "Power Rack": "راك القوة", "Cable Crossover": "كابل كروس", "Leg Press": "ضغط الأرجل",
    "Spin Bike Set": "مجموعة دراجات سبين", "Dumbbell Rack": "رف دمبل", "Heavy Bag Set": "مجموعة أكياس الملاكمة", "Smith Machine": "جهاز سميث",
    "ok": "سليم", "repair": "قيد الإصلاح", "service": "صيانة", "Monthly": "شهري",
    # news
    "Club news": "أخبار النادي", "All news": "كل الأخبار", "Post to members": "نشر للأعضاء", "Ramadan opening hours": "مواعيد العمل في رمضان",
    "Gym opens 9 PM to 3 AM during Ramadan.": "يفتح الجيم من 9 مساءً حتى 3 فجرًا في رمضان.", "New Boxing Basics class": "حصة أساسيات الملاكمة الجديدة",
    "Starts Tuesday 18:30 with Coach Omar.": "تبدأ الثلاثاء 18:30 مع الكابتن عمر.", "Locker clean-up": "تنظيف الخزائن",
    "Please empty day lockers by Friday.": "برجاء إخلاء الخزائن اليومية قبل الجمعة.", "Demo members": "أعضاء تجريبيون", "My gym": "ناديّ",
    "Staff and roles": "الموظفون والصلاحيات", "Equipment status": "حالة المعدات", "Demo data loaded": "تم تحميل البيانات التجريبية",
    # flashes
    "Name is required": "الاسم مطلوب", "Plan updated and invoice created": "تم تحديث الاشتراك وإنشاء الفاتورة", "Membership unfrozen": "تم إلغاء تجميد العضوية",
    "Member suspended": "تم إيقاف العضو", "Member reinstated": "تمت إعادة تفعيل العضو", "Waiver signed and stored": "تم توقيع الإقرار وحفظه",
    "Measurements saved": "تم حفظ القياسات", "Enter a valid weight": "أدخل وزنًا صحيحًا", "Notes saved": "تم حفظ الملاحظات", "Plan added": "تمت إضافة الاشتراك",
    "Check the plan fields": "راجع بيانات الاشتراك", "Pick a class, date and time": "اختر الحصة والتاريخ والوقت", "Booking cancelled": "تم إلغاء الحجز",
    " and the first person on the waitlist got the spot": " وحصل أول شخص في قائمة الانتظار على المكان",
    "Class cancelled. Booked members will see it in their portal.": "تم إلغاء الحصة. سيرى الأعضاء المحجوزون ذلك في بوابتهم.",
    "Pick a valid date and time": "اختر تاريخًا ووقتًا صحيحين", "Pick a member and a trainer": "اختر عضوًا ومدربًا",
    "That coach already has a session at this time": "هذا المدرب لديه جلسة في نفس الوقت", "Personal training session booked": "تم حجز جلسة تدريب شخصي",
    "Payment recorded": "تم تسجيل الدفعة", "Invoice created": "تم إنشاء الفاتورة", "Check the amount and member": "راجع المبلغ والعضو", "Lead added": "تمت إضافة العميل المحتمل",
    "Expense recorded": "تم تسجيل المصروف", "Enter a valid amount": "أدخل مبلغًا صحيحًا", "Equipment updated": "تم تحديث المعدات",
    "Announcement posted to the member portal": "تم نشر الإعلان في بوابة الأعضاء", "Not found": "غير موجود", "This class was cancelled": "تم إلغاء هذه الحصة",
    "This class already started": "بدأت هذه الحصة بالفعل", "Class is full, added to the waitlist": "الحصة ممتلئة، تمت إضافتك لقائمة الانتظار",
    "Amount must be positive": "يجب أن يكون المبلغ موجبًا", "Invoice not found": "الفاتورة غير موجودة", "Already booked": "محجوز بالفعل", "Already waitlist": "في قائمة الانتظار بالفعل",
    # raw values
    "done": "تم", "cancelled": "ملغي", "noshow": "لم يحضر", "pay": "دفع", "joined": "انضم", "unfreeze": "إلغاء التجميد", "freeze": "تجميد",
    "reinstate": "إعادة تفعيل", "renew": "تجديد", "convert": "تحويل", "measure": "قياس", "info": "معلومة", "payment": "دفعة", "booking": "حجز",
    "members": "أعضاء", "active members": "أعضاء نشطون", "by": "بواسطة", "of": "من", "kg": "كجم", "cm": "سم", "Language": "اللغة",
    "Overdue invoices": "فواتير متأخرة", "Revenue": "الإيرادات", "Profit": "الربح", "Retention": "الاستمرار", "Search": "بحث", "Open": "فتح", "Edit": "تعديل",
}

AR.update({
    "Partial": "جزئية", "New": "جديد", "Everything": "كل شيء", "All except staff": "كل شيء عدا الموظفين", "owner": "المالك", "manager": "المدير",
    "frontdesk": "الاستقبال", "coach": "المدرب", "gym": "gym", "Full name": "الاسم الكامل", "Overview": "نظرة عامة",
    "Members, classes, check-in, billing, leads": "الأعضاء والحصص وتسجيل الدخول والفواتير والعملاء",
    "members, classes, check-in, billing, leads": "الأعضاء والحصص وتسجيل الدخول والفواتير والعملاء",
    "paid": "مدفوعة", "overdue": "متأخرة", "partial": "جزئية", "open": "مفتوحة", "pin": "رقم سري", "qr": "QR", "desk": "الاستقبال",
    "All": "الكل", "Retire plan": "إيقاف الاشتراك", "Technique review": "مراجعة الأسلوب", "Mobility assessment": "تقييم المرونة",
    "Fat loss plan": "خطة خسارة دهون", "Strength test": "اختبار قوة", "Wants to lose 8 kg.": "يريد خسارة 8 كجم.",
    "Prefers morning sessions.": "يفضل الحصص الصباحية.", "Knee injury, avoid heavy squats.": "إصابة في الركبة، تجنب السكوات الثقيل.",
    "Family contact": "جهة اتصال من العائلة", "Expiring in 14 days": "تنتهي خلال 14 يومًا", "shown": "معروض", "leads": "عملاء محتملون",
    "invoices": "فواتير", "Retire": "إيقاف", "Test": "اختبار",
    "Monday": "الإثنين", "Tuesday": "الثلاثاء", "Wednesday": "الأربعاء", "Thursday": "الخميس", "Friday": "الجمعة", "Saturday": "السبت", "Sunday": "الأحد",
    "Sakr Owner": "صقر المالك", "Mona Manager": "منى المديرة", "Hady Front Desk": "هادي الاستقبال", "Coach Karim": "الكابتن كريم",
    "Mona": "منى", "Hady": "هادي", "Gym": "الجيم", "Google": "جوجل",
})
NAMES = {
    "Omar": "عمر", "Youssef": "يوسف", "Ahmed": "أحمد", "Mostafa": "مصطفى", "Karim": "كريم", "Ali": "علي", "Hassan": "حسن", "Tarek": "طارق",
    "Khaled": "خالد", "Mahmoud": "محمود", "Ibrahim": "إبراهيم", "Adam": "آدم", "Sara": "سارة", "Nour": "نور", "Mariam": "مريم", "Laila": "ليلى",
    "Hana": "هنا", "Salma": "سلمى", "Dina": "دينا", "Farah": "فرح", "Yasmin": "ياسمين", "Jana": "جنى", "Rana": "رنا", "Nada": "ندى", "Aya": "آية",
    "Emma": "إيما", "Liam": "ليام", "Noah": "نوح", "Mia": "ميا", "Lucas": "لوكاس", "Sofia": "صوفيا", "Daniel": "دانيال", "Chloe": "كلوي", "Ethan": "إيثان",
    "Zoe": "زوي", "Mansour": "منصور", "Fathy": "فتحي", "Saleh": "صالح", "Nasser": "ناصر", "Adel": "عادل", "Farouk": "فاروق", "Gamal": "جمال",
    "Kamel": "كامل", "Said": "سعيد", "Sharaf": "شرف", "Morsy": "مرسي", "Helmy": "حلمي", "Zaki": "زكي", "Ragab": "رجب", "Soliman": "سليمان",
    "Hegazy": "حجازي", "Anwar": "أنور", "Lotfy": "لطفي", "Abdel": "عبد", "Reda": "رضا", "Elsayed": "السيد", "Fouad": "فؤاد", "Tawfik": "توفيق", "Sakr": "صقر",
}
_NAME_RE = re.compile(r"(?<![A-Za-z@.])(" + "|".join(NAMES) + r")(?![A-Za-z@.])")
# Patterns for sentences that carry numbers or names.
PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"Member (.+?) created \((.+?)\)"), r"تم إنشاء العضو \1 (\2)"),
    (re.compile(r"Membership frozen until (\S+)"), r"تم تجميد العضوية حتى \1"),
    (re.compile(r"(\d+) session\(s\) scheduled"), r"تمت جدولة \1 حصة"),
    (re.compile(r"(.+?) is now a member \((.+?)\) on the free trial"), r"\1 أصبح عضوًا (\2) بتجربة مجانية"),
    (re.compile(r"Plan expired on (\S+)"), r"انتهى الاشتراك في \1"),
    (re.compile(r"Membership frozen until (\S+)"), r"العضوية مجمّدة حتى \1"),
    (re.compile(r"Amount is more than the ([\d.,]+) still due"), r"المبلغ أكبر من المتبقي \1"),
    (re.compile(r"Class (.+?) on (\S+) cancelled"), r"تم إلغاء حصة \1 بتاريخ \2"),
    (re.compile(r"Payment ([\d.,]+) received for (\S+)"), r"تم استلام دفعة \1 للفاتورة \2"),
    (re.compile(r"(\d+) leads?\b"), r"\1 عميل"), (re.compile(r"(\d+) joined"), r"\1 انضموا"), (re.compile(r"(\d+) shown"), r"\1 معروض"),
    (re.compile(r"(\d+) invoices\)"), r"\1 فاتورة)"), (re.compile(r"(.+?) membership$"), r"اشتراك \1"),
    (re.compile(r"(\d+) visits left"), r"\1 زيارات متبقية"), (re.compile(r"(\d+) days\b"), r"\1 يوم"), (re.compile(r"(\d+) visits\b"), r"\1 زيارة"), (re.compile(r"of (\d+) members"), r"من \1 عضو"),
    (re.compile(r"(\d+) prospects"), r"\1 عميل محتمل"), (re.compile(r"· cash\b"), "· نقدًا"), (re.compile(r"· card\b"), "· بطاقة"),
    (re.compile(r"· wallet\b"), "· محفظة"), (re.compile(r"· transfer\b"), "· تحويل"), (re.compile(r"\bNew (\d+)"), r"جديد \1"),
    (re.compile(r"\bby cash\b"), "نقدًا"), (re.compile(r"\bby card\b"), "بالبطاقة"), (re.compile(r"\bby wallet\b"), "بالمحفظة"),
    (re.compile(r"\bby transfer\b"), "بالتحويل"), (re.compile(r"(?<=[\u0600-\u06FF\d]) on (?=[\u0600-\u06FF])"), " يوم "),
    (re.compile(r"\bStudio A\b"), "استوديو أ"), (re.compile(r"\bStudio B\b"), "استوديو ب"),
    (re.compile(r"(\d+) EGP"), r"\1 جنيه"),
    (re.compile(r"([\d,]+\.\d+) EGP"), r"\1 جنيه"),
]
DAYS = {"Mon": "الإثنين", "Tue": "الثلاثاء", "Wed": "الأربعاء", "Thu": "الخميس", "Fri": "الجمعة", "Sat": "السبت", "Sun": "الأحد"}
MONTHS = {"Jan": "يناير", "Feb": "فبراير", "Mar": "مارس", "Apr": "أبريل", "May": "مايو", "Jun": "يونيو", "Jul": "يوليو", "Aug": "أغسطس",
          "Sep": "سبتمبر", "Oct": "أكتوبر", "Nov": "نوفمبر", "Dec": "ديسمبر"}

_SUB = {k: v for k, v in AR.items() if (" " in k or not k[0].isalpha() or k[0].isupper()) and len(k) > 3}
_SUB_RE = re.compile("|".join("(?<![A-Za-z])" + re.escape(k) + ("(?![A-Za-z])" if k[-1].isalpha() else "") for k in sorted(_SUB, key=len, reverse=True)))
_DATE_RE = re.compile(r"(?<![A-Za-z])(" + "|".join(list(DAYS) + list(MONTHS)) + r")(?![A-Za-z])")
_TOKEN = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]*>)", re.S)
_ATTR = re.compile(r'\b(placeholder|title|aria-label|data-confirm)="([^"]*)"')


def tr_text(s: str) -> str:
    core = s.strip()
    if not core or not re.search(r"[A-Za-z]", core):
        return s
    lead, trail = s[: len(s) - len(s.lstrip())], s[len(s.rstrip()):]
    if core in AR:
        return lead + AR[core] + trail
    out = core
    for pat, rep in PATTERNS:
        out = pat.sub(rep, out)
    out = _SUB_RE.sub(lambda m: _SUB[m.group(0)], out)
    out = _NAME_RE.sub(lambda m: NAMES[m.group(1)], out)
    out = _DATE_RE.sub(lambda m: DAYS.get(m.group(1)) or MONTHS[m.group(1)], out)
    return lead + out + trail


def translate_html(html: str) -> str:
    parts = _TOKEN.split(html)
    for i, p in enumerate(parts):
        if i % 2 == 0:
            parts[i] = tr_text(p) if "&nbsp;" not in p else p
        elif p.startswith("<") and not p.startswith(("<script", "<style")):
            parts[i] = _ATTR.sub(lambda m: f'{m.group(1)}="{tr_text(m.group(2))}"', p)
    out = "".join(parts)
    return out.replace('<html lang="en">', '<html lang="ar" dir="rtl">', 1)
