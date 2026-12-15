"""Demandes publiques (sans compte) : bénéficiaire, bénévolat/adhésion, suivi."""
from flask import flash, g, redirect, render_template, request, url_for

from app.database.connection import execute, query
from app.services.email import notify_email
from app.services.references import new_reference
from app.translations import T
from app.blueprints.auth.config import EMAIL_RE


def beneficiaire():
    """Demande d'aide / de services, sans création de compte."""
    t = T[g.lang]
    groups = query("SELECT * FROM target_groups ORDER BY position")
    services = query("SELECT * FROM services ORDER BY position")
    form = request.form
    if request.method == "POST":
        name = (form.get("full_name") or "").strip()
        phone = (form.get("phone") or "").strip()
        email = (form.get("email") or "").strip().lower()
        city = (form.get("city") or "").strip()
        address = (form.get("address") or "").strip()
        group = next((x for x in groups if str(x["id"]) == (form.get("target_group_id") or "")), None)
        need = (form.get("need_type") or "").strip()
        if need == "other":
            need = (form.get("need_other") or "").strip()
        desc = (form.get("description") or "").strip()
        family_size = (form.get("family_size") or "").strip()
        children_ages = (form.get("children_ages") or "").strip()
        consent = form.get("consent") == "on"
        error = None
        if len(name) < 3 or len(name) > 150 or len(phone) < 6 or len(phone) > 40 or not group or not need or len(need) > 200 or len(desc) < 10 or len(desc) > 4000 or not consent:
            error = t["f_required"]
        elif email and (len(email) > 150 or not EMAIL_RE.match(email)):
            error = t["f_required"]
        elif len(city) > 100 or len(address) > 300 or len(children_ages) > 200:
            error = t["f_required"]
        if error:
            flash(error, "error")
            return render_template("beneficiaire.html", groups=groups, services=services, form=form), 400
        try:
            fam = int(family_size) if family_size.isdigit() and 0 < int(family_size) <= 50 else None
        except Exception:
            fam = None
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


def join():
    """Bénévolat ou adhésion à l'association, sans création de compte."""
    t = T[g.lang]
    plist = query("SELECT id, slug, title_ar, title_fr FROM projects WHERE is_active ORDER BY position")
    form = request.form
    if request.method == "POST":
        name = (form.get("full_name") or "").strip()
        email = (form.get("email") or "").strip().lower()
        phone = (form.get("phone") or "").strip()
        city = (form.get("city") or "").strip()
        rtype = form.get("request_type")
        if rtype not in ("volunteer", "member"):
            rtype = "volunteer"
        pid_raw = form.get("project_id")
        pid = None
        if pid_raw and str(pid_raw).isdigit():
            pid_int = int(pid_raw)
            if any(p["id"] == pid_int for p in plist):
                pid = pid_int
        error = None
        if len(name) < 3 or len(phone) < 6 or len(phone) > 40 or len(name) > 150:
            error = t["f_required"]
        elif email and (len(email) > 150 or not EMAIL_RE.match(email)):
            error = t["f_required"]
        elif len(city) > 100:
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
             (form.get("profession") or "").strip()[:120],
             (form.get("skills") or "").strip(),
             (form.get("availability") or "").strip()[:150],
             (form.get("motivation") or "").strip(), g.lang,
             g.user["id"] if g.user else None),
        )
        notify_email("NADA — Nouvelle demande de bénévolat / adhésion", {
            "Référence": ref,
            "Type": "Adhésion" if rtype == "member" else "Bénévolat",
            "Nom": name, "Téléphone": phone, "E-mail": email, "Ville": city,
            "Projet": next((p["title_fr"] for p in plist if p["id"] == pid), ""),
            "Disponibilité": (form.get("availability") or "").strip()[:150],
            "Motivation": (form.get("motivation") or "").strip(),
            "Langue": g.lang,
        })
        flash(t["form_sent"].format(ref=ref), "success")
        return redirect(url_for("track", ref=ref))
    return render_template("join.html", projects=plist, form={
        "project_slug": request.args.get("project", "")})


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


def register(app):
    app.add_url_rule("/<lang>/beneficiaire", "beneficiaire", beneficiaire, methods=["GET", "POST"])
    app.add_url_rule("/<lang>/join", "join", join, methods=["GET", "POST"])
    app.add_url_rule("/<lang>/suivi", "track", track, methods=["GET", "POST"])
