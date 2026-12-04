# Godot & Fils Chartres — refonte du site

Site vitrine statique (HTML/CSS/JS, sans dépendance) pour l'agence Godot & Fils de Chartres,
en remplacement de https://www.godotetfils-chartres.fr/.

Design system : voir [`DESIGN.md`](DESIGN.md) (canvas noir, surfaces blanches, or `#e2ab45`, CTA or, Josefin Sans, rayon 5px, aplats).

## Pages
| Fichier | Contenu |
|---|---|
| `index.html` | Accueil : services, étapes, la maison, FAQ |
| `vendre-or.html` | Rachat d'or : objets acceptés, calcul du prix, titres de l'or |
| `acheter-or.html` | Or d'investissement : pièces, lingots, fiches des références |
| `pourquoi-investir-or.html` | Pourquoi investir dans l'or : graphique 2000-2025, or vs inflation, risques, sources |
| `comparer.html` | Comparateur : courbes or / S&P 500 / CAC 40 / immobilier / Livret A, inflation déduite (interrupteur) + simulateur de capital |
| `numismatique.html` | Pièces de collection : ce qui fait la valeur, grades, conservation |
| `argent-bijoux.html` | Argent, platine et bijoux |
| `change.html` | Bureau de change |
| `la-maison.html` | Histoire et engagements (depuis 1933) |
| `faq.html` | Questions fréquentes (données structurées FAQPage) |
| `contact.html` | Adresse, horaires, statut ouvert/fermé, carte |
| `mentions-legales.html` | Mentions légales (champs à compléter) |

Les pages sont **générées** par `tools/build.py` (en-tête, pied de page, navigation, SEO communs).
Pour modifier un texte ou ajouter une page : éditer `tools/build.py`, puis lancer
```bash
python3 tools/build.py
```
`sitemap.xml` et `robots.txt` sont régénérés au passage. Styles : `assets/css/style.css`, script : `assets/js/main.js`.

Fonctionnalités : responsive (méga menu « Nos services » sur ordinateur, panneau plein écran sous 1220px, bouton d'appel flottant), indicateur « ouvert / fermé » à l'heure de Paris,
données structurées schema.org, animations respectant `prefers-reduced-motion`.

## Données du comparateur
Rendements annuels 2001-2025 dans `CMP_SERIES` (`tools/build.py`). Or, S&P 500 et inflation : sources citées en bas de page. **CAC 40 : 2002-2007 estimés (cours + dividende ≈ 3 %). Immobilier et Livret A : valeurs arrondies, à affiner avec les séries officielles (Insee-Notaires, Banque de France)**. À mettre à jour chaque année puis `python3 tools/build.py`.

## Données de la page « Pourquoi investir dans l'or »
Prix moyens annuels dans `GOLD_AVG` et événements dans `EVENTS` (`tools/build.py`) ; sources listées en bas de la page (LBMA, NMA, INSEE, World Gold Council). À mettre à jour chaque année, puis `python3 tools/build.py`.

## Avis Google (accueil)
La section est alimentée par `tools/avis.json` (format dans `tools/avis.exemple.json`) : prénom/nom, note, date et texte **réels** copiés depuis Google. Tant que `avis` est vide, rien ne s'affiche. Après modification : `python3 tools/build.py`. Ne jamais inventer d'avis.

## Frise « Notre histoire »
Les dates de la page « La maison » sont dans `TIMELINE` (`tools/build.py`). Elles viennent de sources publiques : à valider avec l'agence (1933, 2017, 2020).

## Cookies et vie privée
Le site n'utilise aucun cookie de suivi et héberge sa police (`assets/fonts/`). Seul le plan Google Maps de la page Contact est soumis à consentement : bannière dans `assets/js/consent.js`, choix mémorisé 6 mois dans le navigateur, réouvrable via « Gérer les cookies » en bas de page.

## Animations
Apparitions au défilement, barre de progression, bandeau défilant, carte animée : `assets/js/main.js` + fin de `assets/css/style.css`. Tout est désactivé si l'utilisateur a demandé « réduire les animations ».

## Icônes
[Phosphor Icons](https://phosphoricons.com) (licence MIT, copiée dans `assets/icons/LICENSE-phosphor-icons.txt`), graisses **Light** (par défaut) et **Thin** (grands pictogrammes). Dans `tools/build.py`, écrire `[[icon:nom]]` (ou `[[icon:nom:thin]]`) ; `nom` est un nom sémantique associé à un pictogramme Phosphor dans `ICON_ALIAS`. Pour en ajouter un : copier ses SVG `-light` et `-thin` dans `assets/icons/` et l'ajouter à `ICON_ALIAS`.

## Photos
`assets/img/devanture.webp` : photo du hero de l'accueil, sous un dégradé horizontal plus sombre côté texte (`.hero-photo` dans le CSS). `agence-facade.webp`, `agence-accueil.webp`, `agence-salon.webp` : galerie « L'agence » (pages La maison et Contact, visionneuse au clic) et section « La maison » de l'accueil ; liste et légendes dans `PHOTOS` (`tools/build.py`).

## Carte des agences
La carte de la page « La maison » est générée depuis `tools/geo/agences.json` (liste des villes, coordonnées, adresses) :
```bash
cd tools/geo && npm install && node make-map.mjs && cd ../.. && python3 tools/build.py
```

## Aperçu local
```bash
python3 -m http.server 8000
```
puis ouvrir http://localhost:8000

## À valider / compléter
- Horaires : lundi–vendredi 9h30–18h00 (samedi indiqué fermé — à confirmer)
- Adresse e-mail de l'agence (non affichée pour l'instant)
- Logo officiel et photos réelles de l'agence (le « G » doré est provisoire)
- Liste exacte des pièces et lingots proposés, devises disponibles au change
- Mentions légales : raison sociale, SIRET, hébergeur, directeur de la publication


## Cours de l'or et de l'argent en direct (accueil)

- Le bloc « Cours en direct » de l'accueil lit `/api/cours`, une fonction serverless Vercel (`api/cours.js`).
- La fonction interroge côté serveur gold-api.com (cours XAU / XAG en dollars, sans clé) et Frankfurter / BCE (taux USD→EUR, avec open.er-api.com en secours), puis renvoie les prix en euros par once et par gramme. Réponse mise en cache 60 s.
- Le navigateur ne contacte donc aucun service tiers : pas de consentement nécessaire, aucune clé exposée.
- Si l'API est indisponible (ou hors Vercel, par exemple en local), le bloc reste simplement masqué.
- Les cours affichés sont des cours spot indicatifs, pas les prix de l'agence ; la mention figure sous le bloc.

## Réseau d'agences (carte de l'accueil)

- Les agences viennent de la liste officielle https://www.achat-or-et-argent.fr/agences-liste (125 agences : nom, adresse, téléphone, GPS).
- Pour la mettre à jour : `python3 tools/geo/import-agences.py`, puis `cd tools/geo && npm install && node make-map.mjs`, puis `python3 tools/build.py`.
- Les agences proches (moins de 20 km) partagent un point de la carte ; l'Île-de-France forme un seul point. Monaco, la Suisse, le Luxembourg et l'outre-mer sont listés sans point sur la carte.

## Indexation

Le site est **indexable** (`INDEXABLE = True` dans `tools/build.py`) : balises `index, follow`, adresses canoniques, `sitemap.xml`, `robots.txt` autorisant l'exploration, données structurées (agence, services, fil d'Ariane, FAQ, site).
Pour repasser en mode test (aucune indexation) : `INDEXABLE = False`, puis `python3 tools/build.py`.

## Hébergement Hostinger

`python3 tools/build.py` génère aussi un fichier `.htaccess` (Apache / LiteSpeed) : redirection HTTPS et vers `www.godotetfils-chartres.fr`, redirections 301 des anciennes adresses du site vers les nouvelles pages, page 404, compression, cache (1 an pour CSS/JS versionnés, 1 mois pour les images) et en-têtes de sécurité.
Envoyer à la racine du site : tous les fichiers du dépôt sauf `tools/`, `node_modules/`, `vercel.json` et `api/cours.js` (réservés à Vercel) ; **garder `api/cours.php`**, qui alimente le bloc « Cours de référence » : `.htaccess` redirige `/api/cours` vers lui. Il interroge gold-api.com, Frankfurter (BCE) et Yahoo Finance côté serveur (cURL requis, activé par défaut chez Hostinger) et met la réponse en cache 60 s dans le dossier temporaire du serveur ; si les sources sont indisponibles, il ressert la dernière réponse (jusqu'à 6 h), sinon le bloc affiche « Cours indisponible ».

## Mode maintenance (accès par mot de passe)

Tant que `MAINTENANCE = True` dans `tools/build.py`, `python3 tools/build.py` génère `maintenance.php` et une règle dans `.htaccess` : tout visiteur sans le cookie d'accès reçoit la page « Site en maintenance » (HTTP 503, `noindex`), et le mot de passe saisi sur cette page donne accès au site pendant 30 jours.
- Changer le mot de passe : `python3 tools/set-maintenance-password.py` (n'enregistre qu'une empreinte PBKDF2 dans `tools/maintenance.json`), puis `python3 tools/build.py`.
- Ouvrir le site au public : `MAINTENANCE = False`, relancer `python3 tools/build.py`, puis envoyer le nouveau `.htaccess` et supprimer `maintenance.php` du serveur.
- Fonctionne sur un hébergement Apache / LiteSpeed avec PHP (Hostinger). Un déploiement Vercel n'applique pas cette protection.

## Branche « sans maintenance » (hébergement temporaire)

Cette branche a `MAINTENANCE = False` (aucun mot de passe), `INDEXABLE = False` (noindex, `robots.txt` en `Disallow: /`, pas de sitemap : pour ne pas faire indexer l'adresse temporaire) et `FORCE_DOMAIN = False` (pas de redirection vers godotetfils-chartres.fr). Pour le passage en production sur le vrai domaine : `FORCE_DOMAIN = True` et `INDEXABLE = True`, puis `python3 tools/build.py`.

## Refonte éditoriale (branche sans maintenance)

Cette branche applique le rapport éditorial du 26 novembre 2026 : trois métiers (or d'investissement, rachat de bijoux en or, bureau de change), une page « Comprendre l'or physique », et le retrait de l'argent, de la numismatique, du comparateur et de la page « Pourquoi investir » (redirections 301/410 dans `.htaccess` et `vercel.json`).
- Les prix (or d'investissement, rachat de bijoux) sont communiqués à l'agence : le site n'affiche pas de tarifs.
