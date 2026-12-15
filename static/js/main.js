// NADA — interactions du site
document.documentElement.classList.add("js");

document.addEventListener("DOMContentLoaded", () => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // ---- Menu mobile
  const burger = $("#burger");
  const menu = $("#menu");
  const setMenu = (open) => {
    menu.classList.toggle("open", open);
    burger.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", open);
    document.body.classList.toggle("menu-open", open);
  };
  burger?.addEventListener("click", () => setMenu(!menu.classList.contains("open")));
  $$("#menu a").forEach((a) => a.addEventListener("click", () => setMenu(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });
  window.addEventListener("resize", () => { if (window.innerWidth > 1280) setMenu(false); });

  // ---- Header ombré + bouton retour en haut
  const header = $("#header");
  const toTop = $("#toTop");
  const onScroll = () => {
    header.classList.toggle("scrolled", window.scrollY > 10);
    toTop.classList.toggle("show", window.scrollY > 600);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  toTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));

  // ---- Apparition au défilement (avec repli si l'observateur n'est pas dispo)
  const reveals = $$(".reveal");
  const showAll = () => reveals.forEach((el) => el.classList.add("in"));
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { threshold: 0.1, rootMargin: "0px 0px -40px 0px" });
    reveals.forEach((el) => {
      const siblings = [...el.parentElement.children].filter((c) => c.classList.contains("reveal"));
      el.style.transitionDelay = `${Math.min(siblings.indexOf(el), 5) * 70}ms`;
      io.observe(el);
    });
  } else {
    showAll();
  }

  // ---- Compteurs animés
  const animate = (el) => {
    const end = parseInt(el.dataset.count, 10);
    if (Number.isNaN(end)) return;
    const start = end > 1000 ? end - 25 : 0, t0 = performance.now(), dur = 1400;
    const step = (now) => {
      const p = Math.min((now - t0) / dur, 1);
      el.textContent = Math.round(start + (end - start) * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  if ("IntersectionObserver" in window) {
    const co = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { animate(e.target); co.unobserve(e.target); } });
    }, { threshold: 0.6 });
    $$("[data-count]").forEach((el) => co.observe(el));
  }

  // ---- Onglets
  $$(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      $$(".tab").forEach((t) => { t.classList.toggle("active", t === tab); t.setAttribute("aria-selected", t === tab); });
      $$(".tab-panel").forEach((p) => {
        p.classList.toggle("active", p.id === tab.dataset.tab);
        if (p.id === tab.dataset.tab) p.querySelectorAll(".reveal").forEach((el) => el.classList.add("in"));
      });
    });
  });

  // ---- Notifications (toasts)
  const closeFlash = (f) => { f.classList.add("hide"); setTimeout(() => f.remove(), 350); };
  $$(".flash-close").forEach((b) => b.addEventListener("click", () => closeFlash(b.parentElement)));
  setTimeout(() => $$(".flash-success").forEach(closeFlash), 6000);

  // ---- Afficher / masquer le mot de passe
  $$(".pwd-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = btn.parentElement.querySelector("input");
      input.type = input.type === "password" ? "text" : "password";
      btn.style.color = input.type === "text" ? "var(--g-600)" : "";
      input.focus();
    });
  });

  // ---- Validation côté client
  $$("form[data-validate]").forEach((form) => {
    form.addEventListener("submit", (ev) => {
      let ok = true;
      form.querySelectorAll("input, textarea, select").forEach((f) => {
        if (f.type === "hidden" || f.readOnly) return;
        const valid = f.checkValidity() && (!f.required || f.value.trim() !== "");
        f.classList.toggle("invalid", !valid);
        if (!valid) ok = false;
      });
      const err = form.querySelector(".form-error");
      if (err) err.hidden = ok;
      if (!ok) { ev.preventDefault(); form.querySelector(".invalid")?.focus(); }
    });
    form.addEventListener("input", (ev) => ev.target.classList.remove("invalid"));
  });

  // ---- Galerie : ouvrir la photo en grand avec sa légende
  const tiles = $$(".photo-gallery .photo-tile");
  if (tiles.length) {
    const box = document.createElement("div");
    box.className = "lightbox";
    box.hidden = true;
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.innerHTML =
      '<button type="button" class="lightbox-btn lightbox-close" aria-label="Fermer">×</button>' +
      '<button type="button" class="lightbox-btn lightbox-prev" aria-label="Précédent">‹</button>' +
      '<figure class="lightbox-figure"><img class="lightbox-img" alt="">' +
      '<figcaption class="lightbox-caption"><b></b><span></span></figcaption></figure>' +
      '<button type="button" class="lightbox-btn lightbox-next" aria-label="Suivant">›</button>' +
      '<span class="lightbox-count" aria-hidden="true"></span>';
    document.body.appendChild(box);

    const bigImg = box.querySelector(".lightbox-img");
    const bigTitle = box.querySelector(".lightbox-caption b");
    const bigText = box.querySelector(".lightbox-caption span");
    const counter = box.querySelector(".lightbox-count");
    let current = 0;
    let lastFocus = null;
    const rtl = document.documentElement.dir === "rtl";

    const render = (i) => {
      current = (i + tiles.length) % tiles.length;
      const tile = tiles[current];
      const source = tile.querySelector("img");
      const cap = tile.querySelector("figcaption");
      bigImg.src = source.currentSrc || source.src;
      bigImg.alt = source.alt || "";
      bigTitle.textContent = cap?.querySelector("b")?.textContent || source.alt || "";
      bigText.textContent = cap?.querySelector("span")?.textContent || "";
      counter.textContent = (current + 1) + " / " + tiles.length;
    };
    const open = (i) => {
      lastFocus = document.activeElement;
      render(i);
      box.hidden = false;
      document.body.classList.add("lb-open");
      box.querySelector(".lightbox-close").focus();
    };
    const close = () => {
      box.hidden = true;
      document.body.classList.remove("lb-open");
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };

    tiles.forEach((tile, i) => {
      tile.setAttribute("role", "button");
      tile.setAttribute("tabindex", "0");
      const title = tile.querySelector("figcaption b")?.textContent || "";
      tile.setAttribute("aria-label", title ? title + " — agrandir la photo" : "Agrandir la photo");
      tile.addEventListener("click", () => open(i));
      tile.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(i); }
      });
    });

    box.querySelector(".lightbox-close").addEventListener("click", close);
    box.querySelector(".lightbox-prev").addEventListener("click", () => render(current - 1));
    box.querySelector(".lightbox-next").addEventListener("click", () => render(current + 1));
    box.addEventListener("click", (e) => { if (e.target === box) close(); });
    document.addEventListener("keydown", (e) => {
      if (box.hidden) return;
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "ArrowRight") { e.preventDefault(); render(current + (rtl ? -1 : 1)); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); render(current + (rtl ? 1 : -1)); }
    });
  }

  // ---- Formulaires publics : envoi par e-mail (FormSubmit)
  $$("form[data-email-form]").forEach((form) => {
    const status = document.createElement("p");
    status.className = "form-status";
    status.hidden = true;
    form.appendChild(status);

    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      if (form.querySelector(".invalid")) return;
      const button = form.querySelector('button[type="submit"]');
      const label = button ? button.innerHTML : "";
      const data = new FormData(form);
      ["csrf_token", "_honey"].forEach((k) => data.delete(k));
      data.set("_subject", form.dataset.subject || "Nouveau message — site NADA");
      data.set("_template", "table");
      data.set("_captcha", "false");

      status.hidden = false;
      status.className = "form-status";
      status.textContent = form.dataset.msgSending || "Envoi en cours…";
      if (button) { button.disabled = true; form.setAttribute("data-sending", ""); }

      try {
        const res = await fetch("https://formsubmit.co/ajax/souadkassem605@gmail.com", {
          method: "POST",
          headers: { Accept: "application/json" },
          body: data
        });
        if (!res.ok) throw new Error("HTTP " + res.status);
        const json = await res.json().catch(() => ({}));
        if (json && String(json.success) === "false") throw new Error(json.message || "error");
        form.reset();
        status.className = "form-status ok";
        status.textContent = form.dataset.msgOk || "Votre message a bien été envoyé. Merci !";
      } catch (err) {
        status.className = "form-status err";
        status.textContent = (form.dataset.msgErr || "L'envoi a échoué. Merci de réessayer ou d'écrire à Associationada2013@gmail.com.") + " ";
        // Repli : proposer l'envoi du même contenu par e-mail, sans dépendre du relais.
        const lines = [];
        for (const [key, value] of data.entries()) {
          if (key.startsWith("_") || key === "csrf_token") continue;
          const text = String(value).trim();
          if (text) lines.push(key + " : " + text);
        }
        const subject = form.dataset.subject || "Nouveau message — site NADA";
        const mailto = "mailto:souadkassem605@gmail.com?subject=" +
          encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n").slice(0, 1500));
        const link = document.createElement("a");
        link.href = mailto;
        link.textContent = document.documentElement.lang === "ar" ? "إرسال عبر البريد الإلكتروني" : "Envoyer par e-mail";
        link.style.cssText = "margin-inline-start:6px;text-decoration:underline;font-weight:700;color:inherit";
        status.append(link);
      } finally {
        if (button) { button.disabled = false; button.innerHTML = label; }
        form.removeAttribute("data-sending");
        status.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    });
  });
});

// Confirmation avant les actions irréversibles (suppression, changement de rôle…)
document.addEventListener("submit", (ev) => {
  const msg = ev.target.dataset && ev.target.dataset.confirm;
  if (msg && !ev.defaultPrevented && !window.confirm(msg)) ev.preventDefault();
});
