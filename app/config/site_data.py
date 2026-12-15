"""Données statiques du site (photos, logos, contacts, équipe, vidéos)."""

# Photos d'illustration des projets (fichiers dans static/img/photos/).
# À remplacer par les photos réelles de l'association.
PROJECT_PHOTOS = {
    "yatim": "children.jpg",
    "tamayouz": "students.jpg",
    "iskan-aramil": "family.jpg",
    "chabab-alkhair": "volunteers.jpg",
}


# Logos officiels des projets (extraits du PDF fourni par l'association).
PROJECT_LOGOS = {
    "yatim": "yatim.png",
    "tamayouz": "tamayouz.png",
    "iskan-aramil": "iskan-aramil.png",
    "chabab-alkhair": "chabab-alkhair.png",
}


# Coordonnées officielles de l'association.
SITE_CONTACT = dict(
    phone="+212698885336",
    phone_display="+212 698-885336",
    facebook="https://www.facebook.com/share/1GqCXe6vyD/",
    maps="https://maps.app.goo.gl/GDrqhMz4dJHpqH2MA",
)


# Bureau / responsables (affiché sur le site).
SITE_OFFICE = [
    {"role_ar": "رئيسة الجمعية", "role_fr": "Présidente de l'association",
     "name_ar": "السيدة نادية كرم", "name_fr": "Mme Nadia Karam",
     "photo": "team-nadia.jpg"},
    {"role_ar": "نائبة الرئيسة", "role_fr": "Vice-présidente",
     "name_ar": "السيدة سناء كرم", "name_fr": "Mme Sanaa Karam",
     "photo": "team-sanaa.jpg"},
]


# Responsables des projets (regroupés à part du bureau).
SITE_PROJECT_LEADS = [
    {"role_ar": "مشروع اليتيم", "role_fr": "Projet Al-Yatim — Orphelins",
     "name_ar": "غزلان المراحي", "name_fr": "Ghizlane El Marrahi",
     "initials_ar": "غ.م", "initials_fr": "G. M", "photo": None},
    {"role_ar": "مشروع شباب الخير", "role_fr": "Projet Chabab Al-Khair",
     "name_ar": "ياسمين بناني", "name_fr": "Yasmine Bennani",
     "initials_ar": "ي.ب", "initials_fr": "Y. B", "photo": None},
    {"role_ar": "مشروع شباب الخير", "role_fr": "Projet Chabab Al-Khair",
     "name_ar": "لينة دليل", "name_fr": "Lina Dalil",
     "initials_ar": "ل.د", "initials_fr": "L. D", "photo": None},
    {"role_ar": "مشروع تميز", "role_fr": "Projet Tamayouz — Excellence",
     "name_ar": "السيدة سلمى القاسمي", "name_fr": "Mme Salma El Kasimi",
     "initials_ar": "س.ق", "initials_fr": "S. K", "photo": "team-salma.jpg"},
]


# Responsables par projet.
PROJECT_TEAM = {
    "chabab-alkhair": [
        {"role_ar": "مكلفة بتسيير المشروع", "role_fr": "Responsable du projet",
         "name_ar": "ياسمين بناني", "name_fr": "Yasmine Bennani",
         "initials_ar": "ي.ب", "initials_fr": "Y. B", "photo": None},
        {"role_ar": "مكلفة بتسيير المشروع", "role_fr": "Responsable du projet",
         "name_ar": "لينة دليل", "name_fr": "Lina Dalil",
         "initials_ar": "ل.د", "initials_fr": "L. D", "photo": None},
    ],
    "yatim": [
        {"role_ar": "مكلفة بتسيير المشروع", "role_fr": "Responsable du projet",
         "name_ar": "غزلان المراحي", "name_fr": "Ghizlane El Marrahi",
         "initials_ar": "غ.م", "initials_fr": "G. M", "photo": None},
    ],
    "tamayouz": [
        {"role_ar": "المكلفة بمشروع تميز", "role_fr": "Responsable du projet Tamayouz",
         "name_ar": "السيدة سلمى القاسمي", "name_fr": "Mme Salma El Kasimi",
         "initials_ar": "س.ق", "initials_fr": "S. K", "photo": "team-salma.jpg"},
    ],
}


# Vidéos du terrain (page d'accueil).
SITE_VIDEOS = [
    {"slug": "formation-cv-entretien",
     "title_ar": "دورة تكوينية: السيرة الذاتية والمقابلة الوظيفية",
     "title_fr": "Formation : CV et entretien d'embauche",
     "sub_ar": "مشروع تميز — تأطير الطلبة لسوق الشغل",
     "sub_fr": "Projet Tamayouz — préparer les étudiants au monde professionnel"},
    {"slug": "chabab-alkhair",
     "title_ar": "مشروع شباب الخير: جيل يؤمن ويبادر",
     "title_fr": "Projet Chabab Al-Khair : une génération qui croit et agit",
     "sub_ar": "أنشطة تطوعية وروح المبادرة لدى الشباب",
     "sub_fr": "Activités bénévoles et esprit d'initiative chez les jeunes"},
    {"slug": "formation-se-vendre",
     "title_ar": "دورة تكوينية: كيف تبيع نفسك بقيمتك الحقيقية؟",
     "title_fr": "Formation : se vendre à sa juste valeur",
     "sub_ar": "توجيه مهني: السيرة الذاتية والمقابلة والمسار",
     "sub_fr": "CV, entretien et orientation pour préparer l'avenir"},
    {"slug": "ceremonie-tamayouz",
     "title_ar": "حفل تتويج طلبة مشروع تميز — النسخة الثالثة",
     "title_fr": "Cérémonie de distinction Tamayouz — 3e édition",
     "sub_ar": "نحتفي بالإنجاز والطموح والتميز",
     "sub_fr": "Célébrer l'effort, l'ambition et l'excellence"},
    {"slug": "formation-confiance",
     "title_ar": "دورة تكوينية: مرونة الذات وأهمية النجاح",
     "title_fr": "Formation : confiance en soi et réussite",
     "sub_ar": "مهارات شخصية لتعزيز الثقة والنجاح",
     "sub_fr": "Développer la confiance et les compétences personnelles"},
]
