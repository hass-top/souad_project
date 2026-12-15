"""Pages publiques : accueil, à propos, projets, activités, contact."""
from flask import abort, flash, g, redirect, render_template, request, session, url_for

from app.database.connection import execute, query
from .helpers import settings
from app.services.email import notify_email
from app.translations import T
from app.blueprints.auth.config import EMAIL_RE


def root():
    return redirect(url_for("home", lang=session.get("lang", "ar")))


def home():
    return render_template(
        "index.html",
        s=settings(),
        projects=query("SELECT * FROM projects WHERE is_active ORDER BY position"),
        groups=query("SELECT * FROM target_groups ORDER BY position"),
        activities_count=query("SELECT COUNT(*) AS n FROM activities", one=True)["n"],
        services=query("SELECT * FROM services ORDER BY position LIMIT 4"),
    )


def about():
    return render_template(
        "about.html",
        s=settings(),
        goals=query("SELECT * FROM goals ORDER BY position"),
        groups=query("SELECT * FROM target_groups ORDER BY position"),
    )


def projects():
    return render_template(
        "projects.html",
        projects=query("SELECT * FROM projects WHERE is_active ORDER BY position"),
    )


def project_detail(slug):
    p = query("SELECT * FROM projects WHERE slug = %s AND is_active", (slug,), one=True)
    if not p:
        abort(404)
    others = query("SELECT * FROM projects WHERE slug <> %s AND is_active ORDER BY position", (slug,))
    return render_template("project_detail.html", p=p, others=others)


def activities():
    return render_template(
        "activities.html",
        activities=query("SELECT * FROM activities ORDER BY position"),
        services=query("SELECT * FROM services ORDER BY position"),
    )


def contact():
    t = T[g.lang]
    user = g.user
    if request.method == "POST":
        form = request.form
        name, email, msg = (form.get(k, "").strip() for k in ("full_name", "email", "message"))
        if user:  # un membre connecté écrit toujours avec son propre compte
            name, email = user["full_name"], user["email"]
        if not name or len(name) > 150 or not EMAIL_RE.match(email) or len(email) > 150 or len(msg) < 5 or len(msg) > 4000:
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


def register(app):
    app.add_url_rule("/", "root", root)
    app.add_url_rule("/<lang>/", "home", home)
    app.add_url_rule("/<lang>/about", "about", about)
    app.add_url_rule("/<lang>/projects", "projects", projects)
    app.add_url_rule("/<lang>/projects/<slug>", "project_detail", project_detail)
    app.add_url_rule("/<lang>/activities", "activities", activities)
    app.add_url_rule("/<lang>/contact", "contact", contact, methods=["GET", "POST"])
