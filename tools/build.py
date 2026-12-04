#!/usr/bin/env python3
"""Génère les pages statiques du site (python3 tools/build.py).
Édite le contenu ici, puis relance le script : en-tête, pied de page et navigation restent cohérents."""
import datetime, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.godotetfils-chartres.fr"
# Mode test : tant que INDEXABLE est False, aucune page n'est indexable (meta noindex, robots.txt, en-tête X-Robots-Tag, pas de sitemap).
# Pour ouvrir le site aux moteurs de recherche : passer INDEXABLE à True et relancer python3 tools/build.py.
INDEXABLE = False
# Mode maintenance : tant que MAINTENANCE est True, les visiteurs voient une page « site en maintenance » (HTTP 503) et seule la
# saisie du mot de passe (voir tools/set-maintenance-password.py) donne accès au site. Nécessite Apache/LiteSpeed + PHP (Hostinger).
MAINTENANCE = False
# Redirection forcée vers le domaine officiel (HTTPS + www). À mettre à True une fois le site sur godotetfils-chartres.fr.
FORCE_DOMAIN = False

import hashlib
def _asset_version():
    h = hashlib.md5()
    for rel in ("assets/css/style.css", "assets/js/main.js", "assets/js/consent.js"):
        h.update(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel), "rb").read())
    return h.hexdigest()[:8]

ASSET_V = _asset_version()

MAIL_REV = "moc.sliftetodog@sertrahc"   # adresse écrite à l'envers dans le HTML, reconstituée par JavaScript : protège contre les robots de collecte
TEL, TEL_HREF = "02 37 83 49 77", "+33237834977"

SERVICES = [
    ("acheter-or.html", "Or d'investissement", "coins", "Achetez ou revendez des pièces, des lingotins et des lingots d'or."),
    ("vendre-or.html", "Rachat de bijoux en or", "diamond", "Faites estimer vos bijoux en or, même cassés ou dépareillés, avant de décider de les vendre."),
    ("change.html", "Bureau de change", "exchange", "Achetez des devises en espèces avant votre départ ou revendez vos billets à votre retour."),
]
NAV = [(h, t) for h, t, _, _ in SERVICES] + [("la-maison.html", "La maison"), ("contact.html", "Contact")]

LD_STORE = {
    "@context": "https://schema.org", "@type": "LocalBusiness", "@id": SITE + "/#agence",
    "name": "Godot & Fils Chartres", "legalName": "WINTHORPE STRATTON", "vatID": "FR09891686370", "image": SITE + "/assets/img/og/index.jpg",
    "geo": {"@type": "GeoCoordinates", "latitude": 48.4456, "longitude": 1.4884},
    "hasMap": "https://www.google.com/maps/search/?api=1&query=Godot+et+Fils+Chartres+23+rue+de+la+Pie",
    "areaServed": {"@type": "City", "name": "Chartres"},
    "sameAs": ["https://www.facebook.com/profile.php?id=100063818612511", "https://www.instagram.com/godot.chartres/",
               "https://www.youtube.com/channel/UCN-FwhVlacmvbK8Yno6wCug", "https://www.achat-or-et-argent.fr/agence-chartres"],
    "contactPoint": {"@type": "ContactPoint", "telephone": "+33237834977", "contactType": "customer service", "areaServed": "FR", "availableLanguage": "French"},
    "description": "Agence de Chartres : pièces et lingots d'or, rachat de bijoux en or et bureau de change.",
    "url": SITE + "/", "telephone": TEL_HREF,
    "logo": SITE + "/assets/img/logo-noir.png",
    "address": {"@type": "PostalAddress", "streetAddress": "23 rue de la Pie", "postalCode": "28000",
                "addressLocality": "Chartres", "addressCountry": "FR"},
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:30", "closes": "18:00"}],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services de l'agence", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Achat et revente d'or d'investissement (pièces, lingotins, lingots)"}},
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Rachat de bijoux en or"}},
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Bureau de change"}}]},
}

# Réponses communes : un seul texte source, réutilisé sur les pages métiers, l'accueil et la FAQ.
FAQ_G = {
 "venir": [
  ("Puis-je venir sans rendez-vous ?", "Oui, du lundi au vendredi de 9h30 à 18h00. Le samedi matin, l'agence reçoit sur rendez-vous : appelez le 02 37 83 49 77. L'agence est fermée les jours fériés."),
  ("Que dois-je apporter ?", "Selon votre démarche : pour des bijoux, vos bijoux et une pièce d'identité en cours de validité ; pour des pièces ou des lingots, leurs factures ou justificatifs si vous en avez ; pour un change, indiquez la devise, le sens de l'échange et le montant approximatif si vous appelez avant."),
  ("Combien coûte l'estimation ?", "L'estimation de rachat est gratuite. Vous décidez si vous souhaitez accepter l'offre."),
 ],
 "bijoux": [
  ("Comment calculez-vous le montant de rachat ?", "Nous vérifions la teneur en or, pesons votre bijou et vous expliquons le tarif appliqué au poids de métal retenu. Vous connaissez le montant net avant de décider."),
  ("Puis-je venir avec un bijou sans poinçon ?", "Oui. Nous vérifions sur place la teneur en or avant de vous proposer un prix."),
  ("Comment suis-je réglé ?", "Si vous acceptez l'offre, nous établissons un contrat de rachat et vous en remettons un exemplaire. Le règlement est effectué par chèque barré ou par virement sur un compte à votre nom, conformément à la réglementation."),
  ("Puis-je me rétracter ?", "Après signature du contrat de rachat de vos bijoux, vous disposez de 48 heures pour vous rétracter. Les modalités figurent sur le formulaire joint au contrat."),
 ],
 "or": [
  ("Quelle différence entre une pièce et un lingot ?", "Une pièce a un poids défini et plusieurs pièces permettent de fractionner un lot ; un lingot, plus lourd, se vend en bloc. La prime, et donc le prix par gramme d'or fin, peut différer d'un format à l'autre : nous vous indiquons le prix de chaque référence."),
  ("Comment connaître le prix ?", "Le prix d'achat et le prix de reprise de chaque référence sont communiqués à l'agence, avant toute transaction. Le cours de l'or fluctue : le prix est confirmé au moment de l'échange."),
  ("Puis-je revendre des pièces ou des lingots ?", "Oui. Apportez-les à l'agence avec leurs factures ou justificatifs si vous les avez. Nous vous indiquons le prix de reprise de la référence et le montant net après taxes et frais éventuels."),
  ("Quels justificatifs conserver ?", "Conservez vos factures et les documents qui permettent d'établir l'origine, la date et le prix d'acquisition de vos pièces ou lingots : ils peuvent être utiles à la revente, notamment pour la fiscalité applicable."),
 ],
 "comprendre": [
  ("Quelle différence entre carats et titre ?", "Aucune sur le fond : les deux expriment la part d'or pur d'un alliage. Le carat la donne sur 24 parts (18 carats = 75 % d'or pur) et le titre en millièmes (750 ‰). Le carat de l'or n'a rien à voir avec celui des diamants, qui mesure un poids."),
  ("Pourquoi le prix de l'or change-t-il d'un jour à l'autre ?", "Le cours de l'or est fixé en continu sur les marchés internationaux, en dollars, par l'offre et la demande mondiales. Il varie aussi en euros selon le taux de change. Il peut donc changer au cours d'une même journée, et personne ne peut le prédire."),
  ("Pourquoi le prix de reprise est-il inférieur au prix d'achat ?", "Le prix d'achat d'une pièce ou d'un lingot comprend une prime, et le prix de reprise est établi séparément : l'écart achat-revente existe même si le cours de l'or n'a pas bougé. Le prix payé à l'achat peut donc être supérieur au montant obtenu à la revente."),
  ("Mon bijou a un poinçon : cela suffit-il à connaître sa valeur ?", "Non. Le poinçon renseigne sur le titre de l'or, pas sur le poids d'or d'un bijou qui comporte des pierres ou d'autres éléments. Nous contrôlons la teneur en or et pesons le bijou avant de vous indiquer le prix."),
 ],
 "change": [
  ("Quelles devises sont disponibles ?", "Les devises disponibles varient. Appelez-nous avant de venir pour confirmer la devise et la coupure dont vous avez besoin, au 02 37 83 49 77."),
  ("Quel montant vais-je recevoir ?", "Indiquez-nous la devise, le sens de l'échange et le montant souhaité. Nous vous communiquons le taux appliqué et le montant final avant votre accord."),
  ("Faut-il présenter une pièce d'identité ?", "Oui, une pièce d'identité est à présenter au guichet."),
 ],
}
FAQ = [
    ("Venir à l'agence", FAQ_G["venir"]),
    ("Rachat de bijoux", FAQ_G["bijoux"]),
    ("Or d'investissement", FAQ_G["or"]),
    ("Bureau de change", FAQ_G["change"]),
]

def esc_json(o): return json.dumps(o, ensure_ascii=False, indent=2)

def header(active):
    cur = lambda h: ' aria-current="page"' if h == active else ""
    in_svc = active in [h for h, _, _, _ in SERVICES]
    items = "".join(
        f'<a href="{h}"{cur(h)}>[[icon:{ico}]]<span><strong>{t}</strong><small>{d}</small></span></a>' for h, t, ico, d in SERVICES)
    panel = (
        '<div class="container mega-inner">'
        f'<div class="mega-list"><p class="mega-title">Nos services</p><div class="mega-grid">{items}</div></div>'
        '<aside class="mega-aside"><p class="mega-title">À l\'agence</p>'
        '<p>Sans rendez-vous du lundi au vendredi, de 9h30 à 18h00. Le samedi matin, sur rendez-vous.</p>'
        f'<a class="btn btn-gold btn-sm" href="tel:{TEL_HREF}"><span>{TEL}</span></a>'
        '<a class="link-more" href="contact.html">Contact et accès</a></aside>'
        '</div>')
    dd_cls = " is-current" if in_svc else ""
    return f'''  <a class="skip" href="#contenu">Aller au contenu</a>
  <header class="site-header" id="haut">
    <div class="container header-inner">
      <a class="brand" href="index.html" aria-label="Godot &amp; Fils Chartres, accueil">
        <img src="assets/img/logo-blanc.png" width="650" height="133" alt="Godot &amp; Fils">
      </a>
      <button class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="Ouvrir le menu">
        <span></span><span></span>
      </button>
      <nav id="nav" class="menu" aria-label="Navigation principale">
        <div class="menu-links">
          <span class="menu-glide" aria-hidden="true"></span>
          <div class="menu-dd">
            <button type="button" class="menu-dd-btn{dd_cls}" aria-expanded="false" aria-haspopup="true" aria-controls="menu-panel"><span>Nos services</span>[[icon:chevron-down]]</button>
            <div class="menu-panel" id="menu-panel" role="group" aria-label="Nos services">{panel}</div>
          </div>
          <a href="comprendre-or-physique.html"{cur("comprendre-or-physique.html")}>[[icon:scale]]<span>Comprendre l'or</span></a>
          <a href="la-maison.html"{cur("la-maison.html")}>[[icon:building-store]]<span>La maison</span></a>
          <a href="contact.html"{cur("contact.html")}>[[icon:map-pin]]<span>Contact</span></a>
        </div>
        <span class="menu-status" data-open-status data-short><span class="dot"></span><span class="status-text">Horaires d'ouverture</span></span>
        <a class="btn btn-gold btn-sm menu-cta" href="tel:{TEL_HREF}"><span>{TEL}</span></a>
        <div class="menu-foot">
          <p>[[icon:map-pin]]<span>23 rue de la Pie, 28000 Chartres</span></p>
          <p>[[icon:clock]]<span>Lun – Ven · 9h30 – 18h00<br>Samedi matin sur rendez-vous</span></p>
        </div>
      </nav>
    </div>
  </header>'''

def cta_band():
    return f'''    <section class="cta-band">
      <div class="container cta-inner">
        <div>
          <h2>Venir à l'agence de Chartres</h2>
          <p>23 rue de la Pie, du lundi au vendredi de 9h30 à 18h00, sans rendez-vous. Samedi matin sur rendez-vous.</p>
        </div>
        <div class="cta-actions">
          <a class="btn btn-gold" href="contact.html">Contact et accès</a>
          <a class="btn btn-outline" href="tel:{TEL_HREF}">{TEL}</a>
        </div>
      </div>
    </section>'''

_ref_path = os.path.join(ROOT, "tools", "references.json")
REFERENCES = json.load(open(_ref_path, encoding="utf-8")) if os.path.exists(_ref_path) else []
SOCIAL = [("facebook", "Facebook", "https://www.facebook.com/profile.php?id=100063818612511"),
          ("instagram", "Instagram", "https://www.instagram.com/godot.chartres/"),
          ("youtube", "YouTube", "https://www.youtube.com/channel/UCN-FwhVlacmvbK8Yno6wCug")]

def footer():
    refs = ""
    if REFERENCES:
        tiles = "".join(f'<li><img src="assets/img/references/{r["file"]}.webp" width="350" height="250" loading="lazy" decoding="async" alt="{r["alt"]}"></li>' for r in REFERENCES)
        refs = f'''
    <div class="container footer-refs" aria-label="Monnaies, institutions et moyens de paiement">
      <h3>Monnaies, institutions et moyens de paiement</h3>
      <ul>{tiles}</ul>
      <p>Les logos et marques cités appartiennent à leurs titulaires respectifs.</p>
    </div>'''
    social = "".join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n} (nouvelle fenêtre)">[[icon:{i}]]</a></li>' for i, n, u in SOCIAL)
    svc = "\n".join(f'          <li><a href="{h}">{t}</a></li>' for h, t, _, _ in SERVICES)
    return f'''  <footer class="site-footer">
    <div class="container footer-grid">
      <div>
        <a class="brand brand-footer" href="index.html">
          <img src="assets/img/logo-blanc.png" width="650" height="133" alt="Godot &amp; Fils">
        </a>
        <p>Pièces et lingots d'or, rachat de bijoux en or et bureau de change à Chartres.</p>
        <ul class="social">{social}</ul>
      </div>
      <div>
        <h3>Agence</h3>
        <ul class="foot-lines">
          <li>[[icon:map-pin]]<span>23 rue de la Pie<br>28000 Chartres</span></li>
          <li>[[icon:phone-call]]<a href="tel:{TEL_HREF}">{TEL}</a></li>
          <li>[[icon:clock]]<span>Lun – Ven · 9h30 – 18h00<br>Samedi matin sur rendez-vous</span></li>
        </ul>
      </div>
      <div>
        <h3>Nos services</h3>
        <ul>
{svc}
        </ul>
      </div>
      <div>
        <h3>Informations</h3>
        <ul>
          <li><a href="la-maison.html">La maison</a></li>
          <li><a href="comprendre-or-physique.html">Comprendre l'or physique</a></li>
          <li><a href="faq.html">Questions fréquentes</a></li>
          <li><a href="contact.html">Contact &amp; accès</a></li>
          <li><a href="mentions-legales.html">Mentions légales</a></li>
          <li><button type="button" class="linklike" data-consent-open>Gérer les cookies</button></li>
        </ul>
      </div>
    </div>
    {refs}
    <div class="container footer-bottom">
      <p>© <span data-year>2026</span> Godot &amp; Fils Chartres. Tous droits réservés.</p>
      <p class="footer-legal">Les informations de ce site sont générales et ne constituent ni une recommandation d'investissement personnalisée ni un conseil fiscal.</p>
    </div>
    <div class="credit-band"><p>Site designé et développé par <a href="https://oswaldsolutions.fr" target="_blank" rel="noopener">oswaldsolutions.fr</a></p></div>
  </footer>
  <a class="call-fab" href="tel:{TEL_HREF}" aria-label="Appeler l'agence au {TEL}">Appeler</a>
  <script src="assets/js/consent.js?v={ASSET_V}" defer></script>
  <script src="assets/js/main.js?v={ASSET_V}" defer></script>'''

SEO = {   # titres et descriptions par page ; le 3e élément ajoute le balisage Service
    "index.html": ("Godot &amp; Fils Chartres | Or d'investissement, bijoux, change",
        "Godot &amp; Fils à Chartres, 23 rue de la Pie : pièces et lingots d'or, rachat de bijoux en or et bureau de change. Du lundi au vendredi, sans rendez-vous.", None),
    "acheter-or.html": ("Acheter ou revendre de l'or d'investissement à Chartres",
        "Pièces, lingotins et lingots d'or à Chartres : poids d'or fin, formats disponibles et prix de chaque référence, à l'achat comme à la revente.", "Achat et revente d'or d'investissement"),
    "vendre-or.html": ("Rachat de bijoux en or à Chartres | Godot &amp; Fils",
        "Faites estimer vos bijoux en or à Chartres, même cassés ou dépareillés : contrôle de la teneur en or, pesée devant vous et montant net avant de décider.", "Rachat de bijoux en or"),
    "change.html": ("Bureau de change à Chartres | Godot &amp; Fils",
        "Achetez vos devises en espèces avant votre départ ou revendez vos billets à votre retour à Chartres. Taux et montant final communiqués avant l'échange.", "Bureau de change"),
    "comprendre-or-physique.html": ("Comprendre l'or physique : prix, prime et justificatifs",
        "Poids d'or fin, cours, prime, écart achat-revente, risques et justificatifs : comprendre le prix d'une pièce ou d'un lingot d'or. Information générale.", None),
    "contact.html": ("Contact et accès | Godot &amp; Fils Chartres",
        "Venir à l'agence Godot &amp; Fils de Chartres, 23 rue de la Pie : horaires, téléphone 02 37 83 49 77 et plan d'accès. Ouvert du lundi au vendredi.", None),
    "la-maison.html": ("L'agence Godot &amp; Fils de Chartres et son réseau",
        "Découvrez l'agence Godot &amp; Fils de Chartres, 23 rue de la Pie : accueil, pesée devant vous et réseau d'agences Godot &amp; Fils.", None),
    "faq.html": ("Questions fréquentes | Godot &amp; Fils Chartres",
        "Venir à l'agence, rachat de bijoux, or d'investissement, bureau de change : les réponses aux questions les plus fréquentes à Chartres.", None),
}
CRUMB = {"acheter-or.html": "Or d'investissement", "vendre-or.html": "Rachat de bijoux en or", "change.html": "Bureau de change",
         "comprendre-or-physique.html": "Comprendre l'or physique", "la-maison.html": "L'agence", "contact.html": "Contact", "faq.html": "Questions fréquentes"}
OG_IMG = SITE + "/assets/img/og-agence.jpg"
# Anciennes adresses du site -> nouvelles pages (redirections 301 générées dans .htaccess et vercel.json)
REDIRECTS = {   # valeur None : page supprimée sans équivalent (HTTP 410)
    "/achat-vente-metaux-precieux-or-argent-28-chartres": "/acheter-or.html",
    "/achat-or-argent-bijoux-pieces-28-chartres": "/vendre-or.html",
    "/change-devises-internationales-coupures-28-chartres": "/change.html",
    "/numismatique-pieces-collection-28-chartres": None,
    "/agences-reseau-maps-adresse-28-chartres": "/la-maison.html",
    "/article_popup_3_1_achetez-et-vendez-de-or-et-de-argent-a-chartres-avec-godot-fils_fr.html": "/acheter-or.html",
    "/article_1_1_pourquoi-comment-acheter-de-or-_fr.html": "/comprendre-or-physique.html",
    "/avis-client-godot-et-fils-or-argent": "/",
    "/contact-agence-charte-godot-fils-28": "/contact.html",
    "/mentions-legales-site-godot-fils-chartre-": "/mentions-legales.html",
    "/conditions-generales-d-utilisation.html": "/mentions-legales.html",
    "/gestion_des_cookies.html": "/mentions-legales.html",
    "/pourquoi-investir-or.html": "/comprendre-or-physique.html",
    "/numismatique.html": None, "/argent-bijoux.html": None, "/comparer.html": None,
}

FAQ_PAGES = {
    "index.html": FAQ_G["venir"],
    "acheter-or.html": FAQ_G["or"] + FAQ_G["venir"][1:2],
    "vendre-or.html": FAQ_G["bijoux"] + FAQ_G["venir"][1:2],
    "change.html": FAQ_G["change"],
    "comprendre-or-physique.html": FAQ_G["comprendre"],
}

def page(slug, title, desc, body, ld=None, cta=True, noindex=False):
    active = slug
    service = None
    if slug in SEO:
        title, desc, service = SEO[slug]
    lds = [ld] if ld else []
    if not noindex and slug != "index.html" and slug in CRUMB:
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": CRUMB[slug], "item": f"{SITE}/{slug}"}]})
    if slug in FAQ_PAGES and not noindex:
        import html as _h
        lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": _h.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": _h.unescape(a)}} for q, a in FAQ_PAGES[slug]]})
    if slug == "index.html" and INDEXABLE:
        lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": "Godot & Fils Chartres", "url": SITE + "/",
                    "inLanguage": "fr-FR", "publisher": {"@id": SITE + "/#agence"}})
    if service:
        lds.append({"@context": "https://schema.org", "@type": "Service", "name": service, "serviceType": service,
                    "provider": {"@id": SITE + "/#agence"}, "areaServed": {"@type": "City", "name": "Chartres"},
                    "url": f"{SITE}/{slug}", "description": re.sub(r"&amp;", "&", desc)})
    _og = os.path.join(ROOT, "assets", "img", "og", slug.replace(".html", "") + ".jpg")
    og_img = f"{SITE}/assets/img/og/{slug.replace('.html', '')}.jpg" if os.path.exists(_og) else OG_IMG
    ld_tag = "".join(f'\n  <script type="application/ld+json">\n{esc_json(x)}\n  </script>' for x in lds)
    noindex = noindex or not INDEXABLE
    robots = ('\n  <meta name="robots" content="noindex, nofollow">' if noindex
              else '\n  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">')
    lcp = ('\n  <link rel="preload" as="image" href="assets/img/devanture.webp" imagesrcset="assets/img/devanture-1280.webp 1280w, assets/img/devanture.webp 1920w" imagesizes="100vw" fetchpriority="high">'
           if slug == "index.html" else "")
    canon = "" if noindex else f'\n  <link rel="canonical" href="{SITE}/{"" if slug == "index.html" else slug}">'
    html = f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">{canon}{robots}
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="Godot &amp; Fils Chartres">
  <meta property="og:url" content="{SITE}/{"" if slug == "index.html" else slug}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{title}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og_img}">
  <meta name="theme-color" content="#000000">
  <link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="assets/img/favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
  <link rel="manifest" href="site.webmanifest">{lcp}
  <link rel="preload" href="assets/fonts/josefin-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/fonts/josefin-sans-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
  <script>document.documentElement.className+=" js"</script>
  <link rel="stylesheet" href="assets/css/style.css?v={ASSET_V}">{ld_tag}
</head>
<body>
{header(active)}

  <main id="contenu">
{body}
{cta_band() if cta else ""}
  </main>

{footer()}
</body>
</html>
'''
    _wm = [0]
    def _wm_cls(m):
        _wm[0] += 1
        return f'<section class="{m.group(1)} wm-{"r" if _wm[0] % 2 else "l"}"'
    html = re.sub(r'<section class="([^"]*\bsection-dark\b[^"]*)"', _wm_cls, html)
    html = html.replace('href="index.html"', 'href="./"').replace('href="index.html#', 'href="./#')
    html = re.sub(r"\[\[icon:([a-z0-9-]+)(?::(thin))?\]\]", lambda m: ic(m.group(1), m.group(2) or "light"), html)
    with open(os.path.join(ROOT, slug), "w", encoding="utf-8") as f:
        f.write(html)
    print("écrit", slug)

def hero(crumb, eyebrow, h1, lead, actions=True):
    act = f'''
        <div class="hero-actions">
          <a class="btn btn-gold" href="contact.html">Venir à l'agence</a>
          <a class="btn btn-ghost" href="tel:{TEL_HREF}">Appeler l'agence</a>
        </div>''' if actions else ""
    return f'''    <section class="page-hero">
      <div class="container">
        <nav class="crumbs" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a> <span aria-hidden="true">/</span> <span>{crumb}</span></nav>
        <p class="eyebrow">{eyebrow}</p>
        <h1>{h1}</h1>
        <p class="lead">{lead}</p>{act}
      </div>
    </section>'''

def faq_block(items):
    return "\n".join(f"          <details>\n            <summary>{q}</summary>\n            <p>{a}</p>\n          </details>" for q, a in items)

STEPS_TIMELINE = '''        <ol class="tsteps">
          <li><span class="ts-label">Étape 1</span><h3>Vous passez à l'agence</h3><p>Sans rendez-vous, du lundi au vendredi, avec vos bijoux, pièces ou lingots.</p></li>
          <li><span class="ts-label">Étape 2</span><h3>Nous examinons devant vous</h3><p>Contrôle du titre et pesée de chaque objet, sous vos yeux.</p></li>
          <li><span class="ts-label">Étape 3</span><h3>Nous vous faisons une offre</h3><p>Une proposition détaillée, fondée sur le cours du jour. Vous restez libre de refuser.</p></li>
          <li><span class="ts-label">Étape 4</span><h3>Vous êtes payé</h3><p>Si vous acceptez, la transaction est finalisée avec un bordereau d'achat conforme à la réglementation.</p></li>
        </ol>'''

def steps_block(timeline=False):
    if timeline:
        return STEPS_TIMELINE
    return '''        <ol class="steps">
          <li><span class="step-head"><span class="step-num">1</span>[[icon:building-store:thin]]</span><h3>Vous passez à l'agence</h3><p>Sans rendez-vous, du lundi au vendredi, avec vos bijoux, pièces ou lingots.</p></li>
          <li><span class="step-head"><span class="step-num">2</span>[[icon:scale:thin]]</span><h3>Nous examinons devant vous</h3><p>Contrôle du titre et pesée de chaque objet, sous vos yeux.</p></li>
          <li><span class="step-head"><span class="step-num">3</span>[[icon:receipt-euro:thin]]</span><h3>Nous vous faisons une offre</h3><p>Une proposition détaillée, fondée sur le cours du jour. Vous restez libre de refuser.</p></li>
          <li><span class="step-head"><span class="step-num">4</span>[[icon:cash-banknote:thin]]</span><h3>Vous êtes payé</h3><p>Si vous acceptez, la transaction est finalisée avec un bordereau d'achat conforme à la réglementation.</p></li>
        </ol>'''

ICON_ALIAS = {'facebook': 'facebook-logo', 'instagram': 'instagram-logo', 'youtube': 'youtube-logo', 'coin-euro': 'currency-eur', 'coins': 'coins', 'diamond': 'sketch-logo', 'diamonds': 'diamonds-four', 'exchange': 'swap', 'medal': 'coin', 'building-store': 'storefront', 'map-pin': 'map-pin', 'phone-call': 'phone-call', 'clock': 'clock', 'id': 'identification-card', 'file-certificate': 'certificate', 'eye-check': 'eye', 'heart-handshake': 'handshake', 'shield-check': 'shield-check', 'scale': 'scales', 'receipt-euro': 'receipt', 'cash-banknote': 'money', 'chart-line': 'chart-line-up', 'plus': 'plus', 'equal': 'equals', 'x': 'x', 'chevron-down': 'caret-down', 'chevron-left': 'caret-left', 'chevron-right': 'caret-right', 'star': 'star', 'zoom-check': 'magnifying-glass', 'world': 'globe-hemisphere-west', 'hourglass': 'hourglass', 'dental': 'tooth', 'tools-kitchen-2': 'fork-knife', 'plane-departure': 'airplane-takeoff', 'plane-arrival': 'airplane-landing', 'star-fill': 'star-fill'}

def ic(name, weight="light", cls="ic"):
    """Inline un SVG Phosphor Icons (assets/icons/, licence MIT). weight : light (défaut) ou thin (grands pictogrammes)."""
    target = ICON_ALIAS[name]
    fname = "star-fill-fill" if target == "star-fill" else f"{target}-{weight}"
    raw = open(os.path.join(ROOT, "assets", "icons", fname + ".svg"), encoding="utf-8").read()
    inner = raw[raw.index(">", raw.index("<svg")) + 1: raw.rindex("</svg>")].strip()
    return f'<svg class="{cls}" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true">{inner}</svg>'

# Dans les gabarits, [[icon:nom]] est remplacé par le SVG correspondant (voir page())
ICON = {"or": "[[icon:coin-euro]]", "pieces": "[[icon:coins]]", "argent": "[[icon:diamond]]", "change": "[[icon:exchange]]"}

# ---------------------------------------------------------------- GALERIE DE L'AGENCE
PHOTOS = [
    ("agence-facade.webp", 819, 610, "Devanture de l'agence Godot & Fils au 23 rue de la Pie à Chartres, avec ses pièces et lingots en vitrine",
     "La devanture, 23 rue de la Pie"),
    ("agence-accueil.webp", 820, 610, "Hall d'accueil de l'agence Godot & Fils : guichet vitré, diplômes encadrés et plante verte",
     "Le hall d'accueil et son guichet vitré"),
    ("agence-salon.webp", 820, 610, "Espace d'attente de l'agence Godot & Fils avec fauteuils blancs et table basse",
     "L'espace d'attente"),
]

def agence_gallery(dark=True):
    esc = lambda t: t.replace("&", "&amp;")
    figs = "".join(
        f'<figure class="g-item{" g-main" if i == 0 else ""}"><button type="button" class="g-btn" data-lightbox="assets/img/{f}" '
        f'data-alt="{esc(alt)}" data-caption="{esc(cap)}" aria-label="Agrandir la photo : {esc(cap)}">'
        f'<img src="assets/img/{f}" width="{w}" height="{h}" alt="{esc(alt)}" loading="lazy" decoding="async"></button>'
        f'<figcaption>{esc(cap)}</figcaption></figure>'
        for i, (f, w, h, alt, cap) in enumerate(PHOTOS))
    return f'''    <section class="section{" section-dark" if dark else ""}" id="agence">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">L'agence</p>
          <h2>Une agence sécurisée, au cœur de Chartres</h2>
          <p>Du lundi au vendredi, sans rendez-vous : un hall d'accueil, un guichet vitré et un espace d'attente. Agence sécurisée et télésurveillée.</p>
        </header>
        <div class="gallery">{figs}</div>
      </div>
    </section>'''

# ---------------------------------------------------------------- AVIS GOOGLE
# Les avis viennent de tools/avis.json (à remplir avec de VRAIS avis : copier-coller depuis Google Business Profile).
# Tant que la liste est vide, la section n'est pas générée.
G_LOGO = ('<svg class="review-g" viewBox="0 0 48 48" role="img" aria-label="Google" width="22" height="22">'
          '<path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>'
          '<path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>'
          '<path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>'
          '<path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>')

def avis_section():
    path = os.environ.get("AVIS_FILE", os.path.join(ROOT, "tools", "avis.json"))
    if not os.path.exists(path):
        return ""
    data = json.load(open(path, encoding="utf-8"))
    avis = [a for a in data.get("avis", []) if a.get("texte") and a.get("auteur")]
    if not avis:
        return ""
    esc = lambda t: str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    stars = lambda n: "".join(f'<span class="star{" star-on" if i < n else ""}">[[icon:{"star-fill" if i < n else "star"}]]</span>' for i in range(5))
    cards = []
    for a in avis:
        n = max(1, min(5, int(a.get("note", 5))))
        initiale = esc(a["auteur"].strip()[:1].upper())
        meta = " · ".join(x for x in [esc(a["date"]) if a.get("date") else "", "Avis Google"] if x)
        cards.append(
            f'<article class="review"><div class="review-top"><div class="review-stars" role="img" aria-label="{n} sur 5">{stars(n)}</div>{G_LOGO}</div>'
            f'<blockquote><p>{esc(a["texte"])}</p></blockquote>'
            f'<footer><span class="review-avatar" aria-hidden="true">{initiale}</span>'
            f'<div><strong>{esc(a["auteur"])}</strong><span>{meta}</span></div></footer></article>')
    note, nb = data.get("note_moyenne"), data.get("nombre_avis")
    resume = ""
    if note:
        n_txt = str(note).replace(".", ",")
        total = f" · {nb} avis Google" if nb else " · avis Google"
        resume = (f'<div class="rating"><strong>{n_txt}</strong><div class="review-stars" role="img" aria-label="Note moyenne {n_txt} sur 5">{stars(round(float(note)))}</div>'
                  f'<span>sur 5{total}</span></div>')
    lien = data.get("lien_google", "https://www.google.com/maps/search/?api=1&query=Godot+et+Fils+Chartres+23+rue+de+la+Pie")
    return f'''    <section class="section" id="avis">
      <div class="container">
        <div class="reviews-head">
          <header class="section-head">
            <p class="eyebrow">Avis clients</p>
            <h2>Ils nous ont fait confiance</h2>
            <p>Une sélection d'avis publiés sur Google.</p>
          </header>
          {resume}
        </div>
        <div class="reviews" data-reviews>
          <div class="reviews-track" tabindex="0" role="region" aria-label="Avis clients, défilement horizontal">{"".join(cards)}</div>
          <div class="reviews-nav">
            <button type="button" class="round-btn" data-rev="prev" aria-label="Avis précédents">[[icon:chevron-left]]</button>
            <button type="button" class="round-btn" data-rev="next" aria-label="Avis suivants">[[icon:chevron-right]]</button>
            <a class="btn btn-outline btn-sm" href="{lien}" target="_blank" rel="noopener">Voir tous les avis sur Google</a>
          </div>
        </div>
      </div>
    </section>'''

# ---------------------------------------------------------------- RÉSEAU (carte de France)
import unicodedata
def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return "".join(c if c.isalnum() else "-" for c in t.lower()).strip("-")

GROUP_TITLES = {"Île-de-France": "Paris &amp; Île-de-France", "Hauts-de-France": "Hauts-de-France", "Savoie": "Savoie"}

def tel_href(t):
    d = re.sub(r"[^\d+]", "", t)
    if d.startswith("+"):
        return d
    if d.startswith("00"):
        return "+" + d[2:]
    if d.startswith(("0590", "0690", "0694", "0596", "0262", "0692")):   # outre-mer : numérotation nationale
        return d
    return "+33" + d[1:] if d.startswith("0") else d

def reseau_section():
    m = json.load(open(os.path.join(ROOT, "tools", "geo", "france-map.json"), encoding="utf-8"))
    groups = {}
    for v in m["villes"]:
        key = v.get("pin", v["ville"])
        g = groups.setdefault(key, {"titre": GROUP_TITLES.get(key, key).replace("&amp;", "&").replace("&", "&amp;"), "x": v.get("x"), "y": v.get("y"), "local": False, "agences": []})
        g["local"] = g["local"] or v.get("local", False)
        g["agences"] += v["agences"]
    n_ag = sum(len(g["agences"]) for g in groups.values())
    n_vi = len([v for v in m["villes"] if not v.get("nopin")])
    pins, chips, panels = [], [], []
    for key, g in sorted(groups.items(), key=lambda kv: kv[1]["titre"].replace("Î", "I")):
        sid, n = "p-" + slug(key), len(g["agences"])
        r = min(6 + (n - 1) * 1.1, 12)
        cls = "pin pin-local" if g["local"] else "pin"
        label = f'{g["titre"]}, {n} agence{"s" if n > 1 else ""}'.replace("&amp;", "et")
        if g["x"] is not None: pins.append(f'''          <g class="{cls}" data-target="{sid}" tabindex="0" role="button" aria-label="{label}" transform="translate({g["x"]} {g["y"]})">
            <circle class="pin-hit" r="18"/><circle class="pin-halo" r="{r + 5:.1f}"/><circle class="pin-dot" r="{r:.1f}"/>
            <title>{g["titre"]}</title>
          </g>''')
        chips.append(f'<li><button type="button" class="chip{" chip-local" if g["local"] else ""}" data-target="{sid}">{g["titre"]}</button></li>')
        items = []
        for a in g["agences"]:
            adr = a.get("adresse") or "Adresse à confirmer auprès de l'agence"
            adr = adr.replace("&", "&amp;")
            tel = f'<a href="tel:{tel_href(a["tel"])}">{a["tel"]}</a>' if a.get("tel") else ""
            ext = a.get("url")
            link = ""
            if ext:
                ext_attr = "" if ext.endswith(".html") and not ext.startswith("http") else ' target="_blank" rel="noopener"'
                link = f'<a class="text-link-light" href="{ext}"{ext_attr}>Voir l\'agence</a>'
            items.append(f'<li><strong>{a["nom"]}</strong><span>{adr}</span>{(" " + tel) if tel else ""}{link}</li>')
        badge = '<p class="panel-badge">Notre agence</p>' if g["local"] else ""
        panels.append(f'''        <div class="panel" id="{sid}">
          {badge}<h3>{g["titre"]}</h3>
          <p class="panel-count">{n} agence{"s" if n > 1 else ""}</p>
          <ul class="agences">{"".join(items)}</ul>
        </div>''')
    local_id = next("p-" + slug(k) for k, g in groups.items() if g["local"])
    return f'''    <section class="section section-dark" id="reseau" data-default="{local_id}">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Notre réseau</p>
          <h2>Le réseau Godot &amp; Fils</h2>
          <p>L'agence de Chartres fait partie du réseau Godot &amp; Fils. Cliquez sur une ville pour consulter les agences du réseau.</p>
        </header>
        <div class="network">
          <div class="map-france">
            <svg viewBox="{m["viewBox"]}" role="group" aria-label="Carte de France des agences Godot &amp; Fils">
              <path class="fr-land" d="{m["path"]}"/>
              <g class="pins">
{chr(10).join(pins)}
              </g>
            </svg>
            <p class="map-legend"><span class="legend-dot"></span> Agence &nbsp;·&nbsp; <span class="legend-dot legend-local"></span> Chartres, notre agence</p>
          </div>
          <div class="network-side">
            <div class="panels" aria-live="polite">
{chr(10).join(panels)}
            </div>
          </div>
        </div>
        <h3 class="chips-title">Toutes les villes</h3>
        <ul class="chips">
{chr(10).join(chips)}
        </ul>
        <p class="map-note">Agences référencées dans l'annuaire du réseau (liste consultée en novembre 2026). Consultez la <a class="text-link-light" href="{m["officielle"]}" target="_blank" rel="noopener">liste officielle des agences</a> pour les dernières évolutions.</p>
      </div>
    </section>'''

# ---------------------------------------------------------------- ACCUEIL
FAQ_CLS = "section"   # alternance des fonds selon la présence des avis
TICKER = "".join(f"<span>{w}</span>" for w in ["Or d'investissement", "Pièces et lingots", "Bijoux en or", "Bureau de change"] * 6)
home = f'''    <section class="hero hero-photo">
      <picture class="hero-bg" aria-hidden="true">
        <img src="assets/img/devanture.webp" srcset="assets/img/devanture-1280.webp 1280w, assets/img/devanture.webp 1920w" sizes="100vw" width="1920" height="800" alt="" fetchpriority="high" decoding="async">
      </picture>
      <div class="hero-shade" aria-hidden="true"></div>
      <div class="container hero-grid">
        <div class="hero-copy">
          <p class="eyebrow">Or d'investissement · Bijoux en or · Change</p>
          <h1>Votre or et votre argent estimés à leur <em>juste valeur</em>, au cœur de Chartres.</h1>
          <p class="lead">Achat et vente de pièces et lingots d'or, rachat de bijoux en or et change de devises. Retrouvez-nous au 23 rue de la Pie, dans le centre de Chartres.</p>
          <div class="hero-actions">
            <a class="btn btn-gold" href="contact.html">Venir à l'agence</a>
            <a class="btn btn-ghost" href="tel:{TEL_HREF}">Appeler l'agence</a>
          </div>
          <ul class="hero-proof" aria-label="À savoir">
            <li><strong>Sans RDV</strong><span>du lundi au vendredi</span></li>
            <li><strong>Gratuit</strong><span>estimation de rachat de bijoux</span></li>
          </ul>
        </div>
      </div>
    </section>

    <div class="ticker" aria-hidden="true"><div class="ticker-track">{TICKER}</div></div>

    <section class="strip" aria-label="Informations pratiques">
      <div class="container strip-grid">
        <div><span class="strip-label">[[icon:map-pin]]Adresse</span>23 rue de la Pie, 28000 Chartres</div>
        <div><span class="strip-label">[[icon:clock]]Horaires</span>Lun – Ven · 9h30 – 18h00<br>Sam. matin sur RDV</div>
        <div><span class="strip-label">[[icon:phone-call]]Téléphone</span><a href="tel:{TEL_HREF}">{TEL}</a></div>
        <div class="strip-status" data-open-status><span class="dot"></span><span class="status-text">Horaires d'ouverture</span></div>
      </div>
    </section>

    <section class="section" id="services">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Chartres</p>
          <h2>Nos services</h2>
          <p>Trois activités, au même guichet : l'or d'investissement, le rachat de bijoux en or et le change de devises.</p>
        </header>
        <div class="bento bento-3">
          <a class="bento-card bento-vendre" href="acheter-or.html">
            <img class="bento-img" src="assets/img/or-lingots-pieces.webp" alt="" width="1000" height="667" loading="lazy" decoding="async">
            <span class="bento-body">
              <span class="bento-top"><span class="bento-num" aria-hidden="true">01</span><span class="bento-ic" aria-hidden="true">{ICON["pieces"]}</span></span>
              <h3>Or d'investissement</h3>
              <p>Achetez ou revendez des pièces, des lingotins et des lingots d'or.</p>
              <span class="bento-more">Découvrir</span>
            </span>
          </a>
          <a class="bento-card" href="vendre-or.html">
            <img class="bento-img" src="assets/img/agence-accueil.webp" alt="" width="820" height="610" loading="lazy" decoding="async">
            <span class="bento-body">
              <span class="bento-top"><span class="bento-num" aria-hidden="true">02</span><span class="bento-ic" aria-hidden="true">{ICON["argent"]}</span></span>
              <h3>Rachat de bijoux en or</h3>
              <p>Faites estimer vos bijoux en or, même cassés ou dépareillés, avant de décider de les vendre.</p>
              <span class="bento-more">Découvrir</span>
            </span>
          </a>
          <a class="bento-card" href="change.html">
            <img class="bento-img" src="assets/img/change-billets-devises.webp" alt="" width="1000" height="667" loading="lazy" decoding="async">
            <span class="bento-body">
              <span class="bento-top"><span class="bento-num" aria-hidden="true">03</span><span class="bento-ic" aria-hidden="true">{ICON["change"]}</span></span>
              <h3>Bureau de change</h3>
              <p>Achetez des devises en espèces avant votre départ ou revendez vos billets à votre retour.</p>
              <span class="bento-more">Découvrir</span>
            </span>
          </a>
        </div>
      </div>
    </section>

    <section class="section section-dark" id="maison">
      <div class="container split">
        <figure class="split-photo"><img src="assets/img/agence-facade.webp" width="819" height="610" alt="Devanture de l'agence Godot &amp; Fils au 23 rue de la Pie à Chartres" loading="lazy" decoding="async"></figure>
        <div class="split-copy">
          <p class="eyebrow">L'agence</p>
          <h2>L'agence Godot &amp; Fils de Chartres</h2>
          <p>Notre agence vous accueille au 23 rue de la Pie, dans le centre de Chartres. Lors d'un rachat, vous assistez à la pesée. Nous vous expliquons les vérifications réalisées et le prix proposé.</p>
          <p>L'agence fait partie du réseau Godot &amp; Fils.</p>
          <p class="mt"><a class="btn btn-outline" href="la-maison.html">Découvrir l'agence et le réseau</a></p>
        </div>
      </div>
    </section>

{avis_section()}

    <section class="section section-dark prices" id="cours" aria-labelledby="cours-title" data-prices hidden>
      <div class="container">
        <header class="prices-head">
          <div>
            <p class="eyebrow">Cours de référence</p>
            <h2 id="cours-title">Cours de référence de l'or et de l'argent</h2>
            <p class="prices-live"><span class="dot" aria-hidden="true"></span><span data-prices-time>Mise à jour…</span></p>
          </div>
          <div class="seg" role="group" aria-label="Période de la courbe">
            <button type="button" data-range="1d" aria-pressed="false">1 j</button>
            <button type="button" data-range="7d" aria-pressed="false">7 j</button>
            <button type="button" data-range="1m" aria-pressed="false">1 mois</button>
            <button type="button" data-range="1y" aria-pressed="false">1 an</button>
            <button type="button" data-range="5y" class="is-on" aria-pressed="true">5 ans</button>
          </div>
        </header>
        <p class="prices-intro">Prix de marché de l'or fin et de l'argent fin en euros. Les tarifs d'achat et de rachat de l'agence sont communiqués à l'agence.</p>
        <p class="prices-error" data-prices-error hidden>Le cours de référence est momentanément indisponible. Les prix de l'agence sont communiqués à l'agence.</p>
        <div class="prices-grid" aria-live="polite" data-prices-grid>
          <article class="price-card" data-metal="or">
            <h3><span class="sw" style="--c:#e2ab45"></span>Or fin</h3>
            <p class="price-main"><strong data-p="or-g">—</strong><span>€ / gramme</span><em class="price-var" data-var="or"></em></p>
            <p class="price-sub"><span data-p="or-oz">—</span> € l'once troy</p>
            <div class="price-chart" data-pchart="or" role="img" aria-label="Évolution du cours de l'or"></div>
          </article>
          <article class="price-card" data-metal="argent">
            <h3><span class="sw" style="--c:#cfd3d8"></span>Argent fin</h3>
            <p class="price-main"><strong data-p="argent-g">—</strong><span>€ / gramme</span><em class="price-var" data-var="argent"></em></p>
            <p class="price-sub"><span data-p="argent-oz">—</span> € l'once troy</p>
            <div class="price-chart" data-pchart="argent" role="img" aria-label="Évolution du cours de l'argent"></div>
          </article>
        </div>
        <p class="price-source" data-source>Source : cours instantané gold-api.com · historique Yahoo Finance · taux de change BCE (Frankfurter).</p>
        <p class="note prices-note">Historique des cours de l'or et de l'argent en euros. Les performances passées ne préjugent pas des performances futures. Les prix de transaction incluent des éléments qui ne figurent pas dans ce cours. Les cours fluctuent : le prix obtenu à la revente peut être inférieur au prix payé à l'achat.</p>
        <p class="mt"><a class="btn btn-gold" href="acheter-or.html">Or d'investissement à l'agence</a></p>
      </div>
    </section>

    <section class="{FAQ_CLS}" id="faq">
      <div class="container narrow">
        <header class="section-head">
          <p class="eyebrow">Questions fréquentes</p>
          <h2>Vous vous posez des questions ?</h2>
        </header>
        <div class="faq">
{faq_block(FAQ_G["venir"])}
        </div>
        <p class="mt"><a class="btn btn-ghost" href="faq.html">Toutes les questions</a></p>
      </div>
    </section>'''
page("index.html", "Godot &amp; Fils Chartres", "Agence Godot & Fils à Chartres.", home, ld=LD_STORE)

# ================================================================ PAGES SERVICES

def subnav(active):
    items = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == active else ""}>[[icon:{ico}]]<span>{t}</span></a></li>'
        for h, t, ico, _ in SERVICES)
    return f'''    <div class="subnav" aria-label="Nos services">
      <div class="container"><ul>{items}</ul></div>
    </div>'''

HERO_IMG = {
    "Or d'investissement": ("or-lingots-pieces", "Tas de lingots d'or d'un kilo et de pièces d'investissement sur fond noir", "45% 55%"),
    "Rachat de bijoux en or": ("agence-accueil", "Hall d'accueil de l'agence Godot & Fils : guichet vitré où se déroule la pesée", "50% 50%"),
    "Bureau de change": ("change-billets-devises", "Billets de nombreuses devises étrangères : dollars, pesos, yuans, roupies", "50% 50%"),
    "Comprendre l'or physique": ("or-lingots-gros-plan", "Gros plan sur des lingots d'or fin 999,9", "50% 50%"),
}

def service_hero(crumb, eyebrow, h1, lead, icon, facts):
    fl = "".join(f'<li>[[icon:{i_}:thin]]<div><strong>{big}</strong><span>{small}</span></div></li>' for i_, big, small in facts)
    if crumb in HERO_IMG:
        f_, alt, pos = HERO_IMG[crumb]
        side = (f'<figure class="facts-photo" style="--pos:{pos}"><img src="assets/img/{f_}.webp" width="1000" height="667" alt="{alt}" decoding="async" fetchpriority="high">'
                f'<figcaption class="facts-over"><ul>{fl}</ul></figcaption></figure>')
    else:
        side = f'''<aside class="facts-card" aria-label="L'essentiel">
          <div class="facts-mark" aria-hidden="true">[[icon:{icon}:thin]]</div>
          <ul>{fl}</ul>
        </aside>'''
    return f'''    <section class="page-hero service-hero">
      <div class="container service-hero-grid">
        <div>
          <nav class="crumbs" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a> <span aria-hidden="true">/</span> <span>{crumb}</span></nav>
          <p class="eyebrow">{eyebrow}</p>
          <h1>{h1}</h1>
          <p class="lead">{lead}</p>
          <div class="hero-actions">
            <a class="btn btn-gold" href="contact.html">Venir à l'agence</a>
            <a class="btn btn-ghost" href="tel:{TEL_HREF}">Appeler l'agence</a>
          </div>
        </div>
        {side}
      </div>
    </section>'''

def others(active, cls=""):
    cards = "".join(
        f'<a class="other-card" href="{h}"><span class="card-icon" aria-hidden="true">[[icon:{ico}]]</span><h3>{t}</h3><p>{d}</p><span class="link-more">Découvrir</span></a>'
        for h, t, ico, d in SERVICES if h != active)
    return f'''    <section class="section {cls} others">
      <div class="container">
        <header class="section-head"><p class="eyebrow">Nos autres services</p><h2>Ce que nous pouvons aussi faire pour vous</h2></header>
        <div class="cards cards-auto">{cards}</div>
      </div>
    </section>'''

def feature(icon, title, text):
    return f'<article class="card-row"><span class="card-icon" aria-hidden="true">[[icon:{icon}]]</span><div><h3>{title}</h3><p>{text}</p></div></article>'

def faq_section(title, items, cls="section-soft"):
    return f'''    <section class="section {cls}">
      <div class="container narrow">
        <header class="section-head"><p class="eyebrow">Questions fréquentes</p><h2>{title}</h2></header>
        <div class="faq">
{faq_block(items)}
        </div>
      </div>
    </section>'''

FORMULA = '''        <div class="formula" role="img" aria-label="Poids multiplié par pureté multiplié par cours du jour égale votre offre">
          <div class="f-box">[[icon:scale:thin]]<strong>Poids</strong><span>pesée sur place</span></div>
          <span class="f-op" aria-hidden="true">[[icon:x]]</span>
          <div class="f-box">[[icon:diamond:thin]]<strong>Pureté</strong><span>titre du poinçon</span></div>
          <span class="f-op" aria-hidden="true">[[icon:x]]</span>
          <div class="f-box">[[icon:chart-line:thin]]<strong>Cours du jour</strong><span>au moment de la vente</span></div>
          <span class="f-op" aria-hidden="true">[[icon:equal]]</span>
          <div class="f-box f-result">[[icon:receipt-euro:thin]]<strong>Votre offre</strong><span>détaillée et expliquée</span></div>
        </div>'''

# ---------------------------------------------------------------- TARIFS (à renseigner par l'agence : tools/tarifs.json)
_tf = os.path.join(ROOT, "tools", "tarifs.json")
TARIFS = json.load(open(_tf, encoding="utf-8")) if os.path.exists(_tf) else {"maj": None, "pieces": [], "bijoux": []}

def prix(v, unit="€"):
    """Affiche un prix renseigné, sinon un repère visible « à renseigner » (valeur à fournir par l'agence)."""
    return f"{v}&nbsp;{unit}" if v not in (None, "") else '<span class="todo">à renseigner</span>'

def maj_tarifs():
    d = TARIFS.get("maj")
    return f"Prix relevés le {d}." if d else 'Date et heure de mise à jour : <span class="todo">à renseigner</span>.'

def tsteps(items):
    li = "".join(f'<li><span class="ts-label">Étape {i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(items, 1))
    return f'        <ol class="tsteps">{li}</ol>'

# ---------------------------------------------------------------- RACHAT DE BIJOUX EN OR (vendre-or.html)
JEWEL_ROWS = "".join(
    f'<tr><th scope="row">{r["titre"]}</th><td>{prix(r.get("gramme"), "€ / g")}</td></tr>' for r in TARIFS.get("bijoux", []))

vendre = service_hero("Rachat de bijoux en or", "Rachat à Chartres", "Faire estimer et vendre vos bijoux en or à Chartres",
    "Vous apportez vos bijoux en or, même cassés ou dépareillés. Nous contrôlons leur teneur en or et les pesons devant vous. Nous vous expliquons le calcul et vous indiquons le montant net que vous recevrez.",
    "diamond", [("coin-euro", "Estimation gratuite", "Vous restez libre de repartir"), ("building-store", "Sans RDV", "Du lundi au vendredi"), ("scale", "Pesée devant vous", "Teneur en or contrôlée")]) + "\n" + subnav("vendre-or.html") + f'''

    <section class="section">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Ce que vous pouvez présenter</p>
          <h2>Vos bijoux en or</h2>
          <p>Bagues, alliances, colliers, bracelets, gourmettes, chaînes, médailles, boucles d'oreilles : les bijoux cassés ou dépareillés peuvent être présentés.</p>
        </header>
      </div>
    </section>

    <section class="section section-dark">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Le déroulé</p>
          <h2>Quatre étapes, en face à face</h2>
          <p>Vous assistez au contrôle et à la pesée, puis nous vous présentons le montant net avant que vous décidiez.</p>
        </header>
{tsteps([("Vous apportez vos bijoux", "Du lundi au vendredi, sans rendez-vous, avec une pièce d'identité en cours de validité."),
          ("Nous contrôlons et pesons devant vous", "Nous examinons le poinçon lorsqu'il est présent et contrôlons la teneur en or."),
          ("Nous vous expliquons le calcul", "Nous vous indiquons le tarif appliqué au poids de métal retenu et le montant net que vous recevrez."),
          ("Vous décidez", "L'estimation est gratuite et vous restez libre de repartir avec vos bijoux. Si vous acceptez, nous établissons un contrat de rachat et vous en remettons un exemplaire.")])}
      </div>
    </section>

    <section class="section" id="prix">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Prix de reprise</p>
          <h2>Un prix expliqué avant de décider</h2>
          <p>Le prix de reprise dépend du titre de l'or et du poids de métal retenu. Il vous est communiqué à l'agence, avant votre décision, avec le montant net que vous recevrez. Lorsque le bijou comporte des pierres ou d'autres éléments, nous précisons le poids retenu.</p>
        </header>
        <div class="split split-top">
          <div class="split-copy">
            <p><strong>Comment nous examinons.</strong> Le poinçon est un indice : nous l'examinons lorsqu'il est présent, et nous contrôlons la teneur en or. Un bijou sans poinçon peut être présenté.</p>
            <p>Le cours de l'or fluctue. Le prix de reprise est communiqué avant votre décision et le montant net vous est indiqué avant toute signature.</p>
          </div>
          <div class="split-copy">
            <p>Carats, titre, poinçons : pour comprendre ce qui fait la valeur d'un bijou en or, consultez <a class="text-link" href="comprendre-or-physique.html">Comprendre l'or physique</a>.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-dark" id="reglement">
      <div class="container narrow">
        <header class="section-head">
          <p class="eyebrow">Règlement et rétractation</p>
          <h2>Contrat de rachat, paiement et délai de rétractation</h2>
        </header>
        <ul class="checks checks-lg">
          <li>Si vous acceptez l'offre, nous établissons un <strong>contrat de rachat</strong> et vous en remettons un exemplaire.</li>
          <li>Le règlement est effectué par <strong>chèque barré ou virement</strong> sur un compte à votre nom, conformément à la réglementation.</li>
          <li>Après signature du contrat de rachat de vos bijoux, vous disposez de <strong>48 heures pour vous rétracter</strong>. Les modalités figurent sur le formulaire joint au contrat.</li>
        </ul>
        <aside class="notice"><strong>À prévoir :</strong> une pièce d'identité en cours de validité.</aside>
      </div>
    </section>

{faq_section("Rachat de bijoux", FAQ_G["bijoux"] + FAQ_G["venir"][1:2], cls="")}

{others("vendre-or.html", "section-soft")}'''
page("vendre-or.html", "Rachat de bijoux en or à Chartres", "Rachat de bijoux en or à Chartres.", vendre)

# ---------------------------------------------------------------- OR D'INVESTISSEMENT (acheter-or.html)
COINS = [
    ("20 francs or Napoléon", "France", "900 ‰", "5,81"),
    ("Souverain", "Royaume-Uni", "916,7 ‰", "7,32"),
    ("Krugerrand (1 once)", "Afrique du Sud", "916,7 ‰", "31,1"),
    ("Maple Leaf (1 once)", "Canada", "999,9 ‰", "31,1"),
    ("Philharmonique (1 once)", "Autriche", "999,9 ‰", "31,1"),
]
COIN_IMG = {"20 francs or Napoléon": "napoleon-20-francs", "Souverain": "souverain", "Krugerrand (1 once)": "krugerrand",
            "Philharmonique (1 once)": "philharmonique", "Maple Leaf (1 once)": "maple-leaf"}
_cred_path = os.path.join(ROOT, "tools", "pieces-credits.json")
COIN_CREDITS = json.load(open(_cred_path, encoding="utf-8")) if os.path.exists(_cred_path) else {}

def coin_card(n, o, t, g):
    slug = COIN_IMG.get(n)
    if slug and os.path.exists(os.path.join(ROOT, "assets", "img", "pieces", slug + ".webp")):
        visual = (f'<div class="coin-photo"><img src="assets/img/pieces/{slug}.webp" width="360" height="360" loading="lazy" decoding="async" '
                  f'alt="Pièce {n}"></div>')
    else:
        visual = f'<div class="medal"><strong>{g}</strong><span>g d\'or fin</span></div>'
    return (f'          <article class="coin-card">{visual}<h3>{n}</h3><dl><div><dt>Origine</dt><dd>{o}</dd></div>'
            f'<div><dt>Titre</dt><dd>{t}</dd></div><div><dt>Or fin</dt><dd>{g} g</dd></div></dl></article>')

coin_cards = "\n".join(coin_card(*c) for c in COINS)

def coin_credits():
    if not COIN_CREDITS:
        return ""
    items = []
    for slug, c in COIN_CREDITS.items():
        lic = f'<a href="{c["licurl"]}" target="_blank" rel="noopener">{c["license"]}</a>' if c.get("licurl") else c["license"]
        artist = (c["artist"] or "auteur inconnu").replace("&", "&amp;")
        items.append(f'<li><a href="{c["page"]}" target="_blank" rel="noopener">{c["titre"].rsplit(".", 1)[0]}</a> : {artist}, {lic}</li>')
    return ('<details class="photo-credits"><summary>Crédits des photos</summary><ul>' + "".join(items) +
            '</ul><p>Photographies Wikimedia Commons, utilisées selon leurs licences ; certaines ont été recadrées.</p></details>')

COIN_ROWS = "".join(
    f'<tr><th scope="row">{r["ref"]}</th><td>{r.get("fin", "")}</td><td>{prix(r.get("achat"))}</td><td>{prix(r.get("reprise"))}</td></tr>'
    for r in TARIFS.get("pieces", []))

acheter = service_hero("Or d'investissement", "Pièces, lingotins et lingots", "Acheter ou revendre de l'or d'investissement à Chartres",
    "Nous achetons et vendons des pièces, des lingotins et des lingots d'or. Nous vous indiquons leur poids d'or fin, les formats disponibles et le prix de chaque référence.",
    "coins", [("coins", "Pièces et lingots", "Selon les disponibilités"), ("scale", "Poids d'or fin", "Indiqué pour chaque référence"), ("receipt-euro", "Achat et reprise", "Prix communiqués à l'agence")]) + "\n" + subnav("acheter-or.html") + f'''

    <section class="section">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">À l'agence</p>
          <h2>Acheter ou revendre de l'or d'investissement</h2>
          <p>Nous achetons et vendons des pièces, des lingotins et des lingots d'or. Nous vous indiquons leur poids d'or fin, les formats disponibles et le prix de chaque référence. Pour une revente, apportez vos pièces ou lingots et, si vous les avez, leurs factures et justificatifs. Nous vous présentons le prix de reprise et le montant net après taxes et frais éventuels avant votre décision.</p>
          <p><a class="text-link" href="comprendre-or-physique.html">Comprendre l'or physique : poids d'or fin, prime, écart achat-revente</a></p>
        </header>
      </div>
    </section>

    <section class="section section-dark">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Les références</p>
          <h2>Pièces et lingots traités</h2>
          <p>Quelques références représentatives, selon les disponibilités. Les caractéristiques sont indicatives.</p>
        </header>
        <div class="coin-grid">
{coin_cards}
          <article class="coin-card coin-card-text"><div class="coin-bar"><img src="assets/img/pieces/lingot-metalor-50g.webp" width="380" height="599" loading="lazy" decoding="async" alt="Lingotin d'or de 50 g sous blister, fondeur suisse Metalor"></div><h3>Lingots et lingotins</h3><dl><div><dt>Formats</dt><dd>5, 10, 20, 50, 100, 250, 500 g et 1 kg</dd></div><div><dt>Fondeurs</dt><dd>Suisses</dd></div></dl></article>
        </div>
        <p class="note-light">D'autres références peuvent être disponibles, par exemple la Croix Suisse, l'Union Latine ou les pièces de 20 et 10 dollars US : demandez-nous.</p>
        {coin_credits()}
      </div>
    </section>

    <section class="section" id="prix">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Prix</p>
          <h2>Les prix sont communiqués à l'agence</h2>
          <p>Le prix d'achat et le prix de reprise de chaque référence varient avec le cours de l'or. Ils vous sont indiqués à l'agence, avant toute transaction, et confirmés au moment de l'échange.</p>
        </header>
        <p class="note"><strong>Le cours de l'or fluctue. Le prix obtenu à la revente peut être inférieur au prix payé à l'achat. L'or physique ne verse ni intérêts ni dividendes.</strong></p>
        <div class="split split-top mt">
          <div class="split-copy">
            <h3>Justificatifs</h3>
            <p>Conservez vos factures : elles permettent d'établir l'origine, la date et le prix d'acquisition. Le régime fiscal applicable à la revente dépend notamment de ces justificatifs et de la durée de détention.</p>
          </div>
          <div class="split-copy">
            <p>Nous vous renseignons sur les produits et les conditions de transaction. Les informations du site sont générales et ne constituent ni une recommandation d'investissement personnalisée ni un conseil fiscal.</p>
            <p class="mt"><a class="btn btn-gold" href="contact.html">Venir à l'agence</a></p>
          </div>
        </div>
      </div>
    </section>

{faq_section("Or d'investissement", FAQ_G["or"] + FAQ_G["venir"][1:2])}

{others("acheter-or.html")}'''
page("acheter-or.html", "Or d'investissement à Chartres", "Or d'investissement à Chartres.", acheter)

# ---------------------------------------------------------------- BUREAU DE CHANGE
change = service_hero("Bureau de change", "Devises en espèces", "Bureau de change à Chartres",
    "Avant votre départ, achetez vos devises en espèces à l'agence. À votre retour, revendez les billets qu'il vous reste. Nous vous indiquons le taux appliqué et le montant que vous recevrez avant l'échange.",
    "exchange", [("exchange", "Achat et reprise", "Devises en espèces"), ("phone-call", "Devise précise ?", "Appelez avant de venir"), ("id", "Pièce d'identité", "À présenter au guichet")]) + "\n" + subnav("change.html") + f'''

    <section class="section">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Modalités</p>
          <h2>Comment ça se passe</h2>
          <p>Pour une devise moins courante, une coupure précise ou un montant important, appelez-nous au {TEL}. Les devises disponibles varient selon les périodes.</p>
        </header>
        <div class="cards-feature">
          {feature("plane-departure", "Vous achetez des devises", "Avant votre départ, achetez vos devises en espèces. Nous vous communiquons le taux appliqué et le montant final avant votre accord.")}
          {feature("plane-arrival", "Vous revendez vos billets", "À votre retour, revendez les billets qu'il vous reste. Nous vous indiquons le montant que vous recevrez avant l'échange.")}
          {feature("id", "Pièce d'identité", "Une pièce d'identité est à présenter au guichet.")}
        </div>
        <p class="mt"><a class="btn btn-gold" href="tel:{TEL_HREF}">Appeler pour une devise</a></p>
      </div>
    </section>

{faq_section("Bureau de change", FAQ_G["change"], cls="section-soft")}

{others("change.html")}'''
page("change.html", "Bureau de change à Chartres", "Bureau de change à Chartres.", change)

# ---------------------------------------------------------------- COMPRENDRE L'OR PHYSIQUE
comprendre = service_hero("Comprendre l'or physique", "Information", "Comprendre l'or physique",
    "Carats, titre, poinçons, cours, offre et demande : comment fonctionne le prix de l'or, et ce qui explique qu'il varie d'un jour à l'autre et d'un produit à l'autre.",
    "scale", [("scale", "Carats et titre", "La pureté de l'or"), ("shield-check", "Poinçons", "Ce qu'ils indiquent"), ("chart-line", "Prix qui varie", "Pourquoi et comment")]) + f'''

    <section class="section" id="carats">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Les carats et le titre</p>
          <h2>Or 18 carats, 14 carats, 9 carats : quelle différence ?</h2>
          <p>L'or pur (24 carats) est un métal mou. On l'allie à d'autres métaux (cuivre, argent, palladium…) pour le rendre plus résistant et lui donner sa couleur. Le <strong>carat</strong> indique la part d'or pur dans l'alliage, sur 24 parts. Le <strong>titre</strong> exprime la même chose en millièmes (‰). Ne le confondez pas avec le carat des diamants, qui mesure un poids.</p>
        </header>
        <div class="split split-top">
          <div>
            <div class="table-wrap">
              <table class="data-table">
                <caption>Carats, titre et teneur en or pur</caption>
                <thead><tr><th scope="col">Carats</th><th scope="col">Titre</th><th scope="col">Part d'or pur</th></tr></thead>
                <tbody>
                  <tr><th scope="row">24 carats</th><td>999 ‰</td><td>99,9 %</td></tr>
                  <tr><th scope="row">22 carats</th><td>916 ‰</td><td>91,6 %</td></tr>
                  <tr><th scope="row">18 carats</th><td>750 ‰</td><td>75 %</td></tr>
                  <tr><th scope="row">14 carats</th><td>585 ‰</td><td>58,5 %</td></tr>
                  <tr><th scope="row">9 carats</th><td>375 ‰</td><td>37,5 %</td></tr>
                </tbody>
              </table>
            </div>
            <p class="note">Les pièces ont aussi un titre : 900 ‰ pour le 20 francs or, 916,7 ‰ pour le Souverain et le Krugerrand, 999,9 ‰ pour le Maple Leaf et le Philharmonique.</p>
          </div>
          <div class="split-copy">
            <h3>Pourquoi cela change le prix</h3>
            <p>Plus le titre est élevé, plus l'objet contient d'or pur, donc plus il vaut pour son métal. C'est le <strong>poids d'or fin</strong> qui compte : le poids de l'objet multiplié par son titre.</p>
            <p><strong>Exemple.</strong> Un bijou de 10 g en or 18 carats (750 ‰) contient 10 × 0,750 = <strong>7,5 g d'or fin</strong>. Le même poids en or 14 carats (585 ‰) n'en contient que 10 × 0,585 = <strong>5,85 g</strong>. À poids égal, le premier vaut donc davantage pour son métal.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-dark" id="poincons">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Les poinçons</p>
          <h2>Ce que disent les petites marques sur un bijou</h2>
          <p>Un poinçon est une marque gravée qui renseigne sur l'objet. Il aide à lire un bijou, mais il n'est qu'un indice : nous contrôlons toujours la teneur en or.</p>
        </header>
        <div class="cards">
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:shield-check]]</div><h3>Le poinçon de garantie</h3><p>Il indique le titre de l'or. En France, la tête d'aigle correspond à l'or 750 ‰ (18 carats). D'autres poinçons existent selon le titre et l'époque.</p></article>
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:id]]</div><h3>Le poinçon de maître</h3><p>Il identifie le fabricant ou l'artisan (en France, une forme losange pour l'or, avec des initiales). Il renseigne sur l'origine, pas sur la quantité d'or.</p></article>
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:eye-check]]</div><h3>Chiffres et lettres</h3><p>Sur des bijoux étrangers ou récents, on lit souvent « 750 », « 585 » ou « 18K », « 14K ». Ce sont des indications de titre ou de carats, à vérifier.</p></article>
        </div>
        <p class="note-light">Un bijou ancien, usé ou sans poinçon peut être présenté : nous vérifions sur place la teneur en or avant de proposer un prix. Le poinçon indique un titre, il ne dit pas combien pèse l'or d'un objet qui comporte des pierres ou d'autres éléments.</p>
      </div>
    </section>

    <section class="section" id="prix">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">Pourquoi le prix varie</p>
          <h2>Le cours de l'or, l'offre et la demande</h2>
          <p>L'or ne cote pas un prix unique et fixe : son cours est établi en continu sur les marchés internationaux, en dollars, pour une once troy (31,1 g). Il change donc au fil des jours, et même de la journée.</p>
        </header>
        <div class="cards-feature">
          {feature("scale", "L'offre et la demande mondiales", "Quand les acheteurs sont plus nombreux que les vendeurs, le prix monte ; quand les vendeurs dominent, il baisse. La demande vient de la bijouterie, de l'investissement, de l'industrie et des banques centrales ; l'offre vient des mines et de l'or recyclé.")}
          {feature("exchange", "Le change euro-dollar", "Le cours est exprimé en dollars. Pour l'afficher en euros, on applique le taux de change du moment : même si le cours en dollars ne bouge pas, le prix en euros peut varier.")}
          {feature("chart-line", "Le contexte économique", "Les taux d'intérêt, l'inflation, la situation économique ou géopolitique modifient les anticipations des acheteurs et des vendeurs, donc l'offre et la demande. Personne ne peut prédire ces variations.")}
          {feature("receipt-euro", "La prime et l'écart achat-revente", "À l'agence, le prix d'un produit ne se limite pas au cours : la prime (frappe, fabrication, disponibilité, demande pour cette référence) s'y ajoute et peut elle-même varier. Le prix d'achat et le prix de reprise d'une même référence sont différents.")}
        </div>
        <aside class="notice notice-light">Le cours de l'or fluctue. Le prix obtenu à la revente peut être inférieur au prix payé à l'achat, même si le cours n'a pas changé. Le cours de référence est affiché sur la <a href="./#cours">page d'accueil</a> ; les tarifs de l'agence sont présentés séparément.</aside>
      </div>
    </section>

    <section class="section section-dark" id="calcul">
      <div class="container">
        <header class="section-head">
          <p class="eyebrow">En pratique</p>
          <h2>Comment est calculé le prix d'un bijou, d'une pièce, d'un lingot</h2>
        </header>
        <div class="cards">
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:diamond]]</div><h3>Un bijou en or</h3><p>Nous contrôlons la teneur, pesons le bijou, et appliquons le prix de reprise de son titre au poids de métal retenu. Les pierres et éléments non précieux sont déduits. Le montant net vous est indiqué avant de décider.</p></article>
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:coins]]</div><h3>Une pièce d'or</h3><p>Son prix dépend de son poids d'or fin, du cours du jour et de sa prime, qui varie selon la référence et la demande. Une même quantité d'or peut donc coûter plus ou moins cher selon la pièce.</p></article>
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:scale]]</div><h3>Un lingot ou un lingotin</h3><p>Son prix suit le poids d'or fin et le cours, avec une prime propre au format. Le prix par gramme d'or fin peut différer d'un format à l'autre : nous vous indiquons le prix de chaque référence.</p></article>
        </div>
      </div>
    </section>

    <section class="section" id="glossaire">
      <div class="container narrow">
        <header class="section-head"><p class="eyebrow">Les mots à connaître</p><h2>Petit lexique</h2></header>
        <dl class="glossaire">
          <div><dt>Carat</dt><dd>Part d'or pur sur 24 parts (18 carats = 18/24 = 75 %). Rien à voir avec le carat des diamants.</dd></div>
          <div><dt>Titre (‰)</dt><dd>Part d'or pur en millièmes : 750 ‰ signifie 750 g d'or pur pour 1 000 g d'alliage.</dd></div>
          <div><dt>Poinçon</dt><dd>Marque gravée sur un bijou : garantie du titre, signature du fabricant.</dd></div>
          <div><dt>Or fin</dt><dd>Quantité d'or pur contenue dans un objet : son poids multiplié par son titre.</dd></div>
          <div><dt>Once troy</dt><dd>Unité de poids des métaux précieux : 31,1035 g. Le cours de l'or est donné pour une once.</dd></div>
          <div><dt>Cours</dt><dd>Prix de marché de l'or pur, qui varie en continu avec l'offre et la demande.</dd></div>
          <div><dt>Prime</dt><dd>Supplément de prix d'une pièce ou d'un lingot par rapport à son or fin au cours du jour.</dd></div>
          <div><dt>Écart achat-revente</dt><dd>Différence entre le prix auquel on achète un produit et celui auquel on le revend.</dd></div>
        </dl>
      </div>
    </section>

    <section class="section section-dark" id="justificatifs">
      <div class="container narrow">
        <header class="section-head">
          <p class="eyebrow">À savoir</p>
          <h2>Risques et justificatifs</h2>
        </header>
        <ul class="checks checks-lg">
          <li>Le cours de l'or fluctue. Le prix obtenu à la revente peut être inférieur au prix payé à l'achat.</li>
          <li>L'or physique ne verse ni intérêts ni dividendes.</li>
          <li>Conservez vos factures et les documents qui permettent d'identifier vos pièces ou lingots : ils établissent l'origine, la date et le prix d'acquisition.</li>
          <li>La fiscalité de la revente dépend notamment de ces justificatifs et de la durée de détention : renseignez-vous auprès de l'administration fiscale ou d'un professionnel.</li>
        </ul>
        <aside class="notice">Ces explications sont générales. Nous vous renseignons sur les produits et les conditions de transaction ; les informations du site ne constituent ni une recommandation d'investissement personnalisée ni un conseil fiscal.</aside>
        <div class="hero-actions mt"><a class="btn btn-gold" href="acheter-or.html">Or d'investissement</a><a class="btn btn-ghost" href="vendre-or.html">Rachat de bijoux en or</a></div>
      </div>
    </section>

{faq_section("Questions sur le prix de l'or", FAQ_G["comprendre"], cls="")}'''
page("comprendre-or-physique.html", "Comprendre l'or physique", "Comprendre l'or physique.", comprendre)

# ---------------------------------------------------------------- LA MAISON
maison = hero("L'agence", "Godot & Fils Chartres", "L'agence Godot & Fils de Chartres",
              "Notre agence vous accueille au 23 rue de la Pie, dans le centre de Chartres. Lors d'un rachat, vous assistez à la pesée. Nous vous expliquons les vérifications réalisées et le prix proposé. L'agence fait partie du réseau Godot & Fils.", actions=False) + '''

''' + agence_gallery(False) + '''

''' + reseau_section() + '''

    <section class="section">
      <div class="container narrow">
        <header class="section-head"><p class="eyebrow">Nos services</p><h2>Ce que nous faisons à l'agence</h2></header>
        <ul class="checks checks-lg">
          <li><a class="text-link" href="acheter-or.html">Or d'investissement</a> : achat et revente de pièces, de lingotins et de lingots d'or</li>
          <li><a class="text-link" href="vendre-or.html">Rachat de bijoux en or</a> : estimation et rachat</li>
          <li><a class="text-link" href="change.html">Bureau de change</a> : devises en espèces</li>
        </ul>
      </div>
    </section>'''
page("la-maison.html", "L'agence de Chartres", "L'agence Godot & Fils de Chartres.", maison)

# ---------------------------------------------------------------- FAQ
faq_sections = "\n".join(f'''    <section class="section{" section-soft" if i % 2 else ""}">
      <div class="container narrow">
        <header class="section-head"><h2>{t}</h2></header>
        <div class="faq">
{faq_block(items)}
        </div>
      </div>
    </section>''' for i, (t, items) in enumerate(FAQ))
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, items in FAQ for q, a in items]}
page("faq.html", "Questions fréquentes — Godot &amp; Fils Chartres",
     "Questions fréquentes sur la venue à l'agence, le rachat de bijoux, l'or d'investissement et le bureau de change à Chartres.",
     hero("Questions fréquentes", "FAQ", "Vous vous posez des questions ?",
          "Venir à l'agence, rachat de bijoux, or d'investissement, change : les réponses les plus courantes.", actions=False) + "\n\n" + faq_sections,
     ld=faq_ld)

# ---------------------------------------------------------------- CONTACT
contact = hero("Contact", "Votre agence", "Venir à l'agence de Chartres",
               "23 rue de la Pie, 28000 Chartres. Du lundi au vendredi, de 9 h 30 à 18 h, sans rendez-vous. Samedi matin sur rendez-vous. Pour confirmer une devise, les documents utiles à une revente ou un rendez-vous, appelez le 02 37 83 49 77.", actions=False) + f'''

    <section class="section">
      <div class="container contact-grid">
        <div class="contact-card">
          <h2>Godot &amp; Fils Chartres</h2>
          <dl class="contact-list">
            <div><dt>[[icon:map-pin]]Adresse</dt><dd>23 rue de la Pie<br>28000 Chartres</dd></div>
            <div><dt>[[icon:phone-call]]Téléphone</dt><dd><a href="tel:{TEL_HREF}">{TEL}</a></dd></div>
            <div>
              <dt>[[icon:clock]]Horaires</dt>
              <dd>
                <p class="open-line" data-open-status><span class="dot"></span><span class="status-text">Horaires d'ouverture</span></p>
                <table class="hours"><tbody>
                  <tr data-day="1"><th scope="row">Lundi</th><td>9h30 – 18h00</td></tr>
                  <tr data-day="2"><th scope="row">Mardi</th><td>9h30 – 18h00</td></tr>
                  <tr data-day="3"><th scope="row">Mercredi</th><td>9h30 – 18h00</td></tr>
                  <tr data-day="4"><th scope="row">Jeudi</th><td>9h30 – 18h00</td></tr>
                  <tr data-day="5"><th scope="row">Vendredi</th><td>9h30 – 18h00</td></tr>
                  <tr data-day="6"><th scope="row">Samedi</th><td>Matin, sur rendez-vous</td></tr>
                  <tr data-day="0"><th scope="row">Dimanche</th><td>Fermé</td></tr>
                </tbody></table>
                <p class="note hours-note">L'agence est fermée les jours fériés.</p>
                <p class="note hours-note hours-today" data-holiday-note hidden></p>
              </dd>
            </div>
          </dl>
          <div class="hero-actions">
            <a class="btn btn-gold" href="tel:{TEL_HREF}">Appeler</a>
            <a class="btn btn-outline" href="https://www.google.com/maps/search/?api=1&amp;query=23+rue+de+la+Pie+28000+Chartres" target="_blank" rel="noopener">Itinéraire</a>
          </div>
        </div>
        <div class="map" data-map-consent>
          <iframe title="Plan d'accès à l'agence Godot &amp; Fils Chartres" data-src="https://maps.google.com/maps?q=23%20rue%20de%20la%20Pie%2C%2028000%20Chartres&amp;z=16&amp;output=embed" loading="lazy" hidden></iframe>
          <div class="map-placeholder">
            [[icon:map-pin:thin]]
            <h3>Plan d'accès</h3>
            <p>Le plan est fourni par Google Maps, qui peut déposer des cookies. Il ne s'affiche qu'avec votre accord.</p>
            <div class="hero-actions">
              <button type="button" class="btn btn-gold" data-consent-maps>Afficher le plan</button>
              <a class="btn btn-ghost" href="https://www.google.com/maps/search/?api=1&amp;query=23+rue+de+la+Pie+28000+Chartres" target="_blank" rel="noopener">Ouvrir dans Google Maps</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="ecrire">
      <div class="container narrow">
        <header class="section-head">
          <p class="eyebrow">Nous écrire</p>
          <h2>Vous préférez nous écrire ?</h2>
          <p>Vous pouvez nous envoyer dès à présent un mail pour nous poser n'importe quelle question. Si vous préférez nous écrire, veuillez vous adresser à cette adresse e-mail.</p>
        </header>
        <p class="mail-box"><a class="btn btn-gold" data-mail="{MAIL_REV}" href="#ecrire">Écrire à l'agence</a> <span class="mail-addr" data-mail-text="{MAIL_REV}">chartres (arobase) godotetfils (point) com</span></p>
        <noscript><p class="note">L'adresse s'affiche avec JavaScript, pour limiter les messages indésirables. Vous pouvez aussi nous appeler au {TEL}.</p></noscript>
      </div>
    </section>

    <section class="section section-dark">
      <div class="container">
        <header class="section-head"><p class="eyebrow">Avant de venir</p><h2>Ce qu'il faut apporter selon votre démarche</h2></header>
        <div class="cards">
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:diamond]]</div><h3>Bijoux</h3><p>Apportez les bijoux et une pièce d'identité pour la transaction.</p></article>
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:coins]]</div><h3>Pièces et lingots</h3><p>Apportez, si vous les avez, les factures et justificatifs permettant d'identifier votre or.</p></article>
          <article class="card card-dark"><div class="card-icon" aria-hidden="true">[[icon:exchange]]</div><h3>Change</h3><p>Indiquez la devise, le sens de l'échange et le montant approximatif si vous appelez. Une pièce d'identité est à présenter au guichet.</p></article>
        </div>
      </div>
    </section>'''
page("contact.html", "Contact et accès", "Contact et accès.", contact, ld=LD_STORE, cta=False)

# ---------------------------------------------------------------- MENTIONS LÉGALES
legal = '''    <section class="legal">
      <div class="container narrow">
        <h1>Mentions légales</h1>
        <h2>Éditeur du site</h2>
        <p>Le site godotetfils-chartres.fr est édité par la société <strong>WINTHORPE STRATTON</strong>, société par actions simplifiée (SAS), exploitant l'agence <strong>Godot &amp; Fils Chartres</strong>.<br>
        Siège social et agence : 23 rue de la Pie, 28000 Chartres — Tél. ''' + TEL + '''<br>
        SIREN : 891 686 370 · SIRET : 891 686 370 00018 · RCS Chartres 891 686 370<br>
        N° de TVA intracommunautaire : FR09 891686370<br>
        Directeur de la publication : Yann Hay, président.<br>
        Adresse électronique de contact : <span data-mail-text="moc.sliftetodog@sertrahc">chartres (arobase) godotetfils (point) com</span></p>
        <h2>Hébergement</h2>
        <p>Le site est hébergé par <strong>Hostinger International Ltd.</strong>, 61 Lordou Vironos Street, 6023 Larnaca, Chypre — <a href="https://www.hostinger.fr" target="_blank" rel="noopener">www.hostinger.fr</a>.</p>
        <h2>Informations de prix</h2>
        <p>Les cours de référence affichés sont des prix de marché indicatifs. Ils ne constituent pas les tarifs de l'agence, qui sont présentés séparément. Les informations du site sont générales et ne constituent ni une recommandation d'investissement personnalisée ni un conseil fiscal.</p>
        <h2>Propriété intellectuelle</h2>
        <p>Sauf mention contraire, les textes, visuels et logos de ce site sont protégés par le droit de la propriété intellectuelle et leur reproduction nécessite une autorisation préalable. Certaines photographies sont diffusées sous licence ouverte et leurs crédits sont indiqués sur la page concernée ; leur réutilisation suit les conditions de ces licences.</p>
        <h2>Données personnelles</h2>
        <p>Ce site ne comporte pas de formulaire de contact : si vous nous écrivez par e-mail, votre adresse et votre message sont utilisés uniquement pour vous répondre. Il n'utilise aucun cookie de mesure d'audience ni de publicité. Les polices sont hébergées sur le site. Le plan d'accès de la page Contact est fourni par Google Maps, qui peut déposer des cookies : il ne se charge qu'avec votre accord, que vous pouvez retirer à tout moment depuis « Gérer les cookies » en pied de page. Votre choix est conservé six mois dans le stockage de votre navigateur. Comme tout site, l'hébergeur enregistre des journaux techniques de connexion (adresse IP, date, page demandée), conservés pour la sécurité et le bon fonctionnement du site. Vous pouvez exercer vos droits d'accès, de rectification et d'effacement auprès de WINTHORPE STRATTON, 23 rue de la Pie, 28000 Chartres, et saisir la CNIL (cnil.fr) en cas de difficulté.</p>
      </div>
    </section>'''
page("mentions-legales.html", "Mentions légales — Godot &amp; Fils Chartres", "Mentions légales du site Godot & Fils Chartres.", legal, cta=False, noindex=True)

# ---------------------------------------------------------------- 404
page("404.html", "Page introuvable | Godot &amp; Fils Chartres", "Cette page n'existe pas ou a été déplacée.",
     hero("Page introuvable", "Erreur 404", "Cette page n'existe pas.",
          "Elle a peut-être été déplacée lors de la refonte du site. Retrouvez l'agence, nos services ou nos horaires depuis l'accueil.", actions=False) + '''
    <section class="section">
      <div class="container">
        <p class="hero-actions"><a class="btn btn-gold" href="index.html">Retour à l'accueil</a><a class="btn btn-outline" href="contact.html">Contact et accès</a></p>
      </div>
    </section>''', noindex=True)

# ---------------------------------------------------------------- manifeste
with open(os.path.join(ROOT, "site.webmanifest"), "w", encoding="utf-8") as f:
    json.dump({"name": "Godot & Fils Chartres", "short_name": "Godot & Fils", "lang": "fr", "start_url": "/", "display": "browser",
               "background_color": "#000000", "theme_color": "#000000",
               "icons": [{"src": "assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                         {"src": "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, f, ensure_ascii=False, indent=2)
    f.write("\n")

# ---------------------------------------------------------------- sitemap / robots
pages = ["index.html"] + [h for h, _ in NAV] + ["comprendre-or-physique.html", "faq.html"]
if INDEXABLE:
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for p in pages:
            f.write(f"  <url><loc>{SITE}/{'' if p == 'index.html' else p}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n")
        f.write("</urlset>\n")
    robots_txt = f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {SITE}/sitemap.xml\n"
else:
    if os.path.exists(os.path.join(ROOT, "sitemap.xml")):
        os.remove(os.path.join(ROOT, "sitemap.xml"))
    robots_txt = "User-agent: *\nDisallow: /\n"
with open(os.path.join(ROOT, "robots.txt"), "w") as f:
    f.write(robots_txt)

# En-têtes Vercel (sécurité + X-Robots-Tag tant que le site est en test)
headers = [{"key": "X-Content-Type-Options", "value": "nosniff"},
           {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
           {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
           {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"}]
if not INDEXABLE:
    headers.append({"key": "X-Robots-Tag", "value": "noindex, nofollow, noarchive"})
with open(os.path.join(ROOT, "vercel.json"), "w", encoding="utf-8") as f:
    json.dump({"redirects": [{"source": s, "destination": d, "permanent": True} for s, d in REDIRECTS.items() if d],
               "headers": [{"source": "/(.*)", "headers": headers},
                           {"source": "/assets/(css|js)/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=0, must-revalidate"}]},
                           {"source": "/assets/(img|fonts|icons)/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=604800"}]}]}, f, indent=2)
    f.write("\n")

# ---------------------------------------------------------------- .htaccess (Hostinger / Apache / LiteSpeed)
# ---------------------------------------------------------------- Mode maintenance (page PHP + règle d'accès dans .htaccess)
import hashlib
MAINT_PHP = r'''<?php
// Généré par tools/build.py : page de maintenance avec accès par mot de passe. Ne pas modifier à la main.
const SALT = '@@SALT@@';
const ITER = @@ITER@@;
const HASH = '@@HASH@@';
const TOKEN = '@@TOKEN@@';
const COOKIE = 'godot_access';

$back = '/';
if (isset($_GET['r']) || isset($_POST['r'])) {
    $r = (string)($_POST['r'] ?? $_GET['r']);
    if ($r !== '' && $r[0] === '/' && substr($r, 0, 2) !== '//' && strpos($r, "\\") === false && strpos($r, "\n") === false) { $back = $r; }
} elseif (!empty($_SERVER['REQUEST_URI']) && basename(parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH) ?? '') !== 'maintenance.php') {
    $u = $_SERVER['REQUEST_URI'];
    if ($u[0] === '/' && substr($u, 0, 2) !== '//') { $back = $u; }
}

$error = false;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $pwd = (string)($_POST['mdp'] ?? '');
    $calc = hash_pbkdf2('sha256', $pwd, SALT, ITER, 64);
    if (hash_equals(HASH, $calc)) {
        setcookie(COOKIE, TOKEN, ['expires' => time() + 30 * 86400, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax']);
        header('Location: ' . $back, true, 303);
        exit;
    }
    usleep(900000);
    $error = true;
}

http_response_code(503);
header('Retry-After: 3600');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow, noarchive');
?><!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Site en maintenance | Godot &amp; Fils Chartres</title>
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#000000">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<style>
@font-face { font-family: JS; font-weight: 400; src: url(/assets/fonts/josefin-sans-latin-400-normal.woff2) format("woff2"); font-display: swap; }
@font-face { font-family: JS; font-weight: 700; src: url(/assets/fonts/josefin-sans-latin-700-normal.woff2) format("woff2"); font-display: swap; }
* { box-sizing: border-box; margin: 0; }
body { min-height: 100vh; display: grid; place-items: center; padding: 24px 16px; background: #000; color: #fff; font-family: JS, system-ui, sans-serif; line-height: 1.55; }
main { width: min(560px, 100%); text-align: center; }
.logo { width: min(280px, 70%); height: auto; margin: 0 auto 2.4rem; display: block; }
.eyebrow { font-size: .8rem; font-weight: 700; letter-spacing: .2em; text-transform: uppercase; color: #e2ab45; margin-bottom: 1rem; }
h1 { font-size: clamp(2rem, 6vw, 2.8rem); font-weight: 400; line-height: 1.1; letter-spacing: -0.05em; margin-bottom: 1.1rem; }
p { color: rgba(255,255,255,.75); }
.rule { width: 64px; height: 2px; background: #e2ab45; margin: 1.8rem auto; }
.agence { padding: 1.2rem 1.4rem; border: 1px solid rgba(255,255,255,.18); border-radius: 12px; margin: 1.8rem 0; }
.agence strong { display: block; color: #fff; margin-bottom: .2rem; }
.agence a { color: #fff; font-weight: 700; text-decoration: none; border-bottom: 1px solid #e2ab45; }
form { margin-top: 2.2rem; }
label { display: block; font-size: .75rem; letter-spacing: .14em; text-transform: uppercase; color: rgba(255,255,255,.55); margin-bottom: .6rem; }
.row { display: flex; gap: .6rem; }
input { flex: 1; min-width: 0; font: inherit; color: #fff; background: #0d0d0d; border: 1px solid rgba(255,255,255,.28); border-radius: 999px; padding: .8em 1.2em; }
input:focus { outline: 2px solid #e2ab45; outline-offset: 2px; }
button { font: inherit; font-weight: 700; color: #2a1a05; background: #e2ab45; border: 0; border-radius: 999px; padding: .8em 1.6em; cursor: pointer; }
button:hover { background: #f0c46a; }
.err { color: #ff8a8a; font-size: .9rem; margin-top: .8rem; }
</style>
</head>
<body>
<main>
<img class="logo" src="/assets/img/logo-blanc.png" width="650" height="133" alt="Godot &amp; Fils Chartres">
<p class="eyebrow">Mise à jour en cours</p>
<h1>Notre site est en maintenance.</h1>
<p>Nous préparons une nouvelle version du site. Il sera bientôt de retour.</p>
<div class="rule" aria-hidden="true"></div>
<div class="agence"><strong>L'agence reste à votre service</strong>
23 rue de la Pie, 28000 Chartres<br>Du lundi au vendredi, 9h30 – 18h00 · samedi matin sur rendez-vous<br>
<a href="tel:+33237834977">02 37 83 49 77</a></div>
<form method="post" action="/maintenance.php" autocomplete="off">
<input type="hidden" name="r" value="<?= htmlspecialchars($back, ENT_QUOTES) ?>">
<label for="mdp">Accès réservé</label>
<div class="row"><input id="mdp" name="mdp" type="password" required autocomplete="current-password" placeholder="Mot de passe"<?= $error ? ' aria-invalid="true" autofocus' : '' ?>><button type="submit">Entrer</button></div>
<?php if ($error): ?><p class="err" role="alert">Mot de passe incorrect.</p><?php endif; ?>
</form>
</main>
</body>
</html>
'''
_mc = os.path.join(ROOT, "tools", "maintenance.json")
maint_gate = ""
if MAINTENANCE and os.path.exists(_mc):
    cfg = json.load(open(_mc, encoding="utf-8"))
    token = hashlib.sha256((cfg["hash"] + cfg["salt"] + "cookie").encode()).hexdigest()
    with open(os.path.join(ROOT, "maintenance.php"), "w", encoding="utf-8") as f:
        f.write(MAINT_PHP.replace("@@SALT@@", cfg["salt"]).replace("@@ITER@@", str(cfg["iterations"])).replace("@@HASH@@", cfg["hash"]).replace("@@TOKEN@@", token))
    maint_gate = (
        "# MODE MAINTENANCE : sans le cookie d'accès, tout est redirigé vers la page de maintenance (HTTP 503)\n"
        "RewriteCond %{REQUEST_URI} !^/(maintenance\\.php|robots\\.txt|site\\.webmanifest|assets/) [NC]\n"
        "RewriteCond %{HTTP_COOKIE} !(^|;\\s*)godot_access=" + token + "(;|$)\n"
        "RewriteRule ^ /maintenance.php [L]\n")
else:
    if os.path.exists(os.path.join(ROOT, "maintenance.php")):
        os.remove(os.path.join(ROOT, "maintenance.php"))

HOST = SITE.replace("https://", "")
domain_rules = (f"""RewriteCond %{{HTTPS}} !=on [OR]
RewriteCond %{{HTTP_HOST}} !^{HOST.replace('.', chr(92) + '.')}$ [NC]
RewriteRule ^ {SITE}%{{REQUEST_URI}} [L,R=301]""" if FORCE_DOMAIN else """RewriteCond %{HTTPS} !=on
RewriteCond %{HTTP:X-Forwarded-Proto} !https [NC]
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]""")
htaccess = f"""# Généré par tools/build.py : ne pas modifier à la main
DirectoryIndex index.html
ErrorDocument 404 /404.html
Options -Indexes

<IfModule mod_rewrite.c>
RewriteEngine On
# HTTPS + domaine canonique ({HOST})
{domain_rules}
# /index.html -> /
RewriteCond %{{THE_REQUEST}} \\s/index\\.html[\\s?]
RewriteRule ^index\\.html$ / [L,R=301]
# API du cours de l'or : /api/cours -> api/cours.php
RewriteRule ^api/cours/?$ api/cours.php [L,QSA]
{maint_gate}</IfModule>

# Anciennes adresses du site -> nouvelles pages
""" + "".join((f"RedirectMatch 301 ^{s}$ {d}\n" if d else f"RedirectMatch 410 ^{s}$\n") for s, d in REDIRECTS.items()) + """
<IfModule mod_headers.c>
Header always set X-Content-Type-Options "nosniff"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set X-Frame-Options "SAMEORIGIN"
Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
""" + ('' if INDEXABLE else 'Header always set X-Robots-Tag "noindex, nofollow, noarchive"\n') + """</IfModule>

<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json application/ld+json image/svg+xml application/xml text/plain
</IfModule>

<IfModule mod_expires.c>
ExpiresActive On
ExpiresDefault "access plus 1 hour"
ExpiresByType text/html "access plus 5 minutes"
ExpiresByType text/css "access plus 1 year"
ExpiresByType application/javascript "access plus 1 year"
ExpiresByType font/woff2 "access plus 1 year"
ExpiresByType image/webp "access plus 1 month"
ExpiresByType image/jpeg "access plus 1 month"
ExpiresByType image/png "access plus 1 month"
ExpiresByType image/svg+xml "access plus 1 month"
ExpiresByType application/xml "access plus 1 day"
ExpiresByType text/plain "access plus 1 day"
</IfModule>

AddType font/woff2 .woff2
AddType application/manifest+json .webmanifest
"""
with open(os.path.join(ROOT, ".htaccess"), "w", encoding="utf-8") as f:
    f.write(htaccess)
