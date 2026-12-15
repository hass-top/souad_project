"""Site web de l'Association NADA - Flask + PostgreSQL (arabe / français)."""
import os
import secrets
import threading
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

import click
import psycopg
from dotenv import load_dotenv
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash

import admin
import auth
from db import close_db, execute, query
from translations import LANGS, T

load_dotenv()

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "0") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)
if os.getenv("TRUST_PROXY", "0") == "1":
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)
app.teardown_appcontext(close_db)
app.register_blueprint(auth.bp)
app.register_blueprint(admin.bp)

EMAIL_RE = auth.EMAIL_RE

# Adresse qui reçoit les notifications des formulaires publics.
NOTIFY_EMAIL = os.getenv("NOTIFY_EMAIL", "souadkassem605@gmail.com")


def notify_email(subject, fields):
    """Notifie l'association par e-mail via FormSubmit (aucun SMTP à configurer)."""
    if not NOTIFY_EMAIL:
        return
    payload = {"_subject": subject, "_template": "table", "_captcha": "false"}
    payload.update({k: str(v) for k, v in fields.items() if v not in (None, "")})
    data = urllib.parse.urlencode(payload).encode("utf-8")

    def send():
        req = urllib.request.Request(
            f"https://formsubmit.co/ajax/{NOTIFY_EMAIL}",
            data=data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (compatible; NADA-site/1.0)",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                resp.read()
        except Exception as exc:  # ne bloque jamais la demande de l'utilisateur
            app.logger.warning("Notification e-mail non envoyée : %s", exc)

    threading.Thread(target=send, daemon=True).start()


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
REF_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
REF_TABLES = {"BEN": "beneficiary_requests", "VOL": "volunteers"}


def new_reference(prefix):
    """Génère une référence unique du type BEN-2026-AB12CD."""
    table = REF_TABLES[prefix]
    while True:
        code = "".join(secrets.choice(REF_ALPHABET) for _ in range(6))
        ref = f"{prefix}-{datetime.now().year}-{code}"
        if not query(f"SELECT 1 FROM {table} WHERE reference = %s", (ref,), one=True):
            return ref


def settings():
    lang = g.lang
    return {r["key"]: r[f"value_{lang}"] for r in query("SELECT * FROM settings")}


# ------------------------------------------------------------------ i18n + sécurité
@app.url_value_preprocessor
def pull_lang(_endpoint, values):
    g.lang = (values or {}).pop("lang", None) or session.get("lang", "ar")
    if g.lang not in LANGS:
        g.lang = "ar"
        abort(404)
    session["lang"] = g.lang


@app.url_defaults
def add_lang(endpoint, values):
    if "lang" not in values and app.url_map.is_endpoint_expecting(endpoint, "lang"):
        values["lang"] = g.get("lang", "ar")


@app.before_request
def before():
    if request.endpoint == "static":
        return
    auth.check_csrf()
    auth.load_user()


@app.context_processor
def inject():
    lang = g.get("lang", "ar")

    def L(row, field):
        """Retourne row[field_<lang>]."""
        return row.get(f"{field}_{lang}") or row.get(f"{field}_ar", "")

    def switch_url():
        args = dict(request.view_args or {})
        args.update(request.args.to_dict())
        args["lang"] = T[lang]["other_lang"]
        try:
            return url_for(request.endpoint, **args)
        except Exception:
            return url_for("home", lang=args["lang"])

    return dict(t=T[lang], lang=lang, L=L, switch_url=switch_url,
                current_user=g.get("user"), csrf_token=auth.csrf_token,
                project_photos=PROJECT_PHOTOS, project_logos=PROJECT_LOGOS,
                site_contact=SITE_CONTACT, site_office=SITE_OFFICE,
                site_project_leads=SITE_PROJECT_LEADS, site_videos=SITE_VIDEOS,
                project_team=PROJECT_TEAM,
                year=datetime.now().year)


# ------------------------------------------------------------------ pages
@app.route("/")
def root():
    return redirect(url_for("home", lang=session.get("lang", "ar")))


@app.route("/<lang>/")
def home():
    return render_template(
        "index.html",
        s=settings(),
        projects=query("SELECT * FROM projects WHERE is_active ORDER BY position"),
        groups=query("SELECT * FROM target_groups ORDER BY position"),
        activities_count=query("SELECT COUNT(*) AS n FROM activities", one=True)["n"],
        services=query("SELECT * FROM services ORDER BY position LIMIT 4"),
    )


@app.route("/<lang>/about")
def about():
    return render_template(
        "about.html",
        s=settings(),
        goals=query("SELECT * FROM goals ORDER BY position"),
        groups=query("SELECT * FROM target_groups ORDER BY position"),
    )


@app.route("/<lang>/projects")
def projects():
    return render_template(
        "projects.html",
        projects=query("SELECT * FROM projects WHERE is_active ORDER BY position"),
    )


@app.route("/<lang>/projects/<slug>")
def project_detail(slug):
    p = query("SELECT * FROM projects WHERE slug = %s AND is_active", (slug,), one=True)
    if not p:
        abort(404)
    others = query("SELECT * FROM projects WHERE slug <> %s AND is_active ORDER BY position", (slug,))
    return render_template("project_detail.html", p=p, others=others)


@app.route("/<lang>/activities")
def activities():
    return render_template(
        "activities.html",
        activities=query("SELECT * FROM activities ORDER BY position"),
        services=query("SELECT * FROM services ORDER BY position"),
    )


@app.route("/<lang>/contact", methods=["GET", "POST"])
def contact():
    t = T[g.lang]
    user = g.user
    if request.method == "POST":
        form = request.form
        name, email, msg = (form.get(k, "").strip() for k in ("full_name", "email", "message"))
        if user:  # un membre connecté écrit toujours avec son propre compte
            name, email = user["full_name"], user["email"]
        if not name or not EMAIL_RE.match(email) or len(msg) < 5:
            flash(t["f_required"], "error")
            return render_template("contact.html", s=settings(), form=form), 400
        execute(
            """INSERT INTO contact_messages (full_name, email, phone, subject, message, lang, user_id)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (name[:150], email[:150], form.get("phone", "").strip()[:40],
             form.get("subject", "").strip()[:200], msg, g.lang, user["id"] if user else None),
        )
        notify_email("NADA — Nouveau message de contact", {
            "Nom": name, "E-mail": email, "Téléphone": form.get("phone", ""),
            "Sujet": form.get("subject", ""), "Message": msg, "Langue": g.lang,
        })
        flash(t["msg_sent"] + (" " + t["auth_follow_account"] if user else ""), "success")
        return redirect(url_for("contact"))
    prefill = {"full_name": user["full_name"], "email": user["email"],
               "phone": user["phone"] or ""} if user else {}
    return render_template("contact.html", s=settings(), form=prefill)


# ------------------------------------------------------------------ demandes publiques
@app.route("/<lang>/beneficiaire", methods=["GET", "POST"])
def beneficiaire():
    """Demande d'aide / de services, sans création de compte."""
    t = T[g.lang]
    groups = query("SELECT * FROM target_groups ORDER BY position")
    services = query("SELECT * FROM services ORDER BY position")
    form = request.form
    if request.method == "POST":
        name = form.get("full_name", "").strip()
        phone = form.get("phone", "").strip()
        email = form.get("email", "").strip().lower()
        city = form.get("city", "").strip()
        address = form.get("address", "").strip()
        group = next((x for x in groups if str(x["id"]) == form.get("target_group_id")), None)
        need = form.get("need_type", "").strip()
        if need == "other":
            need = form.get("need_other", "").strip()
        desc = form.get("description", "").strip()
        family_size = form.get("family_size", "").strip()
        children_ages = form.get("children_ages", "").strip()
        consent = form.get("consent") == "on"
        error = None
        if len(name) < 3 or len(phone) < 6 or not group or not need or len(desc) < 10 or not consent:
            error = t["f_required"]
        elif email and not EMAIL_RE.match(email):
            error = t["f_required"]
        if error:
            flash(error, "error")
            return render_template("beneficiaire.html", groups=groups, services=services, form=form), 400
        fam = int(family_size) if family_size.isdigit() and 0 < int(family_size) <= 50 else None
        ref = new_reference("BEN")
        execute(
            """INSERT INTO beneficiary_requests
               (reference, full_name, phone, email, city, address, target_group_id, need_type,
                description, family_size, children_ages, consent, lang)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (ref, name[:150], phone[:40], email[:150] or None, city[:100], address,
             group["id"], need[:200], desc, fam, children_ages[:200], consent, g.lang),
        )
        notify_email("NADA — Nouvelle demande d'aide", {
            "Référence": ref, "Nom": name, "Téléphone": phone, "E-mail": email,
            "Ville": city, "Besoin": need, "Description": desc,
            "Taille de la famille": family_size, "Langue": g.lang,
        })
        flash(t["form_sent"].format(ref=ref), "success")
        return redirect(url_for("track", ref=ref))
    return render_template("beneficiaire.html", groups=groups, services=services, form={})


@app.route("/<lang>/join", methods=["GET", "POST"])
def join():
    """Bénévolat ou adhésion à l'association, sans création de compte."""
    t = T[g.lang]
    plist = query("SELECT id, slug, title_ar, title_fr FROM projects WHERE is_active ORDER BY position")
    form = request.form
    if request.method == "POST":
        name = form.get("full_name", "").strip()
        email = form.get("email", "").strip().lower()
        phone = form.get("phone", "").strip()
        city = form.get("city", "").strip()
        rtype = form.get("request_type")
        if rtype not in ("volunteer", "member"):
            rtype = "volunteer"
        pid = form.get("project_id")
        pid = int(pid) if pid and pid.isdigit() and any(p["id"] == int(pid) for p in plist) else None
        error = None
        if len(name) < 3 or len(phone) < 6:
            error = t["f_required"]
        elif email and not EMAIL_RE.match(email):
            error = t["f_required"]
        if error:
            flash(error, "error")
            return render_template("join.html", projects=plist, form=form), 400
        ref = new_reference("VOL")
        execute(
            """INSERT INTO volunteers
               (reference, request_type, full_name, email, phone, city, project_id,
                profession, skills, availability, motivation, lang, user_id)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (ref, rtype, name[:150], email[:150] or None, phone[:40], city[:100], pid,
             form.get("profession", "").strip()[:120],
             form.get("skills", "").strip(),
             form.get("availability", "").strip()[:150],
             form.get("motivation", "").strip(), g.lang,
             g.user["id"] if g.user else None),
        )
        notify_email("NADA — Nouvelle demande de bénévolat / adhésion", {
            "Référence": ref,
            "Type": "Adhésion" if rtype == "member" else "Bénévolat",
            "Nom": name, "Téléphone": phone, "E-mail": email, "Ville": city,
            "Projet": next((p["title_fr"] for p in plist if p["id"] == pid), ""),
            "Disponibilité": form.get("availability", "").strip()[:150],
            "Motivation": form.get("motivation", "").strip(),
            "Langue": g.lang,
        })
        flash(t["form_sent"].format(ref=ref), "success")
        return redirect(url_for("track", ref=ref))
    return render_template("join.html", projects=plist, form={
        "project_slug": request.args.get("project", "")})


@app.route("/<lang>/suivi", methods=["GET", "POST"])
def track():
    """Suivi public d'une demande à partir de sa référence."""
    t = T[g.lang]
    ref = (request.values.get("ref") or "").strip().upper()
    result = None
    if ref:
        result = query(
            """SELECT 'beneficiary' AS kind, reference, full_name, status, created_at, updated_at
                 FROM beneficiary_requests WHERE reference = %s
               UNION ALL
               SELECT 'volunteer', reference, full_name, status, created_at, updated_at
                 FROM volunteers WHERE reference = %s
               LIMIT 1""",
            (ref, ref), one=True,
        )
        if not result:
            flash(t["track_not_found"], "error")
    return render_template("track.html", ref=ref, result=result, searched=bool(ref))


# ------------------------------------------------------------------ erreurs
@app.errorhandler(403)
def forbidden(_e):
    g.lang = g.get("lang") if g.get("lang") in LANGS else "ar"
    return render_template("404.html", code=403), 403


@app.errorhandler(404)
def not_found(_e):
    if g.get("lang") not in LANGS:
        g.lang = "ar"
    return render_template("404.html"), 404


@app.errorhandler(psycopg.OperationalError)
def db_down(e):
    app.logger.error("DB error: %s", e)
    g.lang = g.get("lang") if g.get("lang") in LANGS else "ar"
    return render_template("404.html", db_error=True), 503


# ------------------------------------------------------------------ commande admin
@app.cli.command("create-admin")
@click.option("--email", prompt=True)
@click.option("--name", prompt="Nom complet", default="Administrateur")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
def create_admin(email, name, password):
    """Crée (ou promeut) un compte administrateur."""
    email = email.strip().lower()
    if not EMAIL_RE.match(email) or len(password) < auth.MIN_PASSWORD:
        raise click.BadParameter(f"E-mail invalide ou mot de passe < {auth.MIN_PASSWORD} caractères.")
    execute(
        """INSERT INTO users (full_name, email, password_hash, role) VALUES (%s, %s, %s, 'admin')
           ON CONFLICT (email) DO UPDATE SET role = 'admin', password_hash = EXCLUDED.password_hash,
                                             is_active = TRUE""",
        (name, email, generate_password_hash(password)),
    )
    click.echo(f"Admin prêt : {email}")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
