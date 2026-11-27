// Génère les images de partage (Open Graph, 1200×630) de chaque page : assets/img/og/<page>.jpg
// Usage : cd tools/geo && npm install playwright  (ou tout dossier où « playwright » est installé)  puis  node ../make-og.mjs
// Les polices et photos viennent du dossier assets/ ; aucune requête réseau.
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, resolve } from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const A = (p) => pathToFileURL(resolve(ROOT, "assets", p)).href;

const PAGES = [
  { slug: "index", eyebrow: "Chartres · 23 rue de la Pie", title: "Godot & Fils Chartres", sub: "Or d'investissement, rachat de bijoux en or et change de devises", img: "img/devanture.webp", pos: "62% 50%" },
  { slug: "acheter-or", eyebrow: "Or d'investissement", title: "Acheter ou revendre de l'or d'investissement", sub: "Pièces, lingotins et lingots d'or à Chartres", img: "img/or-lingots-pieces.webp", pos: "50% 50%" },
  { slug: "vendre-or", eyebrow: "Rachat à Chartres", title: "Rachat de bijoux en or", sub: "Contrôle de la teneur en or et pesée devant vous", img: "img/agence-accueil.webp", pos: "50% 50%" },
  { slug: "change", eyebrow: "Bureau de change", title: "Changer vos devises à Chartres", sub: "Achat et revente de devises en espèces", img: "img/change-billets-devises.webp", pos: "50% 50%" },
  { slug: "comprendre-or-physique", eyebrow: "Information", title: "Comprendre l'or physique", sub: "Poids d'or fin, prime, écart achat-revente, justificatifs", img: "img/or-lingots-gros-plan.webp", pos: "50% 50%" },
  { slug: "la-maison", eyebrow: "L'agence", title: "L'agence Godot & Fils de Chartres", sub: "Accueil, pesée devant vous et réseau", img: "img/agence-facade.webp", pos: "50% 50%" },
  { slug: "faq", eyebrow: "Questions fréquentes", title: "Vous vous posez des questions ?", sub: "Venir à l'agence, bijoux, or, change", img: "img/agence-accueil.webp", pos: "50% 50%" },
  { slug: "contact", eyebrow: "Contact et accès", title: "Venir à l'agence de Chartres", sub: "23 rue de la Pie · 02 37 83 49 77", img: "img/agence-facade.webp", pos: "50% 50%" },
];

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");

const html = (p) => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@font-face { font-family: JS; font-weight: 400; src: url("${A("fonts/josefin-sans-latin-400-normal.woff2")}") format("woff2"); }
@font-face { font-family: JS; font-weight: 700; src: url("${A("fonts/josefin-sans-latin-700-normal.woff2")}") format("woff2"); }
* { box-sizing: border-box; margin: 0; }
body { width: 1200px; height: 630px; background: #000; font-family: JS, sans-serif; color: #fff; position: relative; overflow: hidden; }
.photo { position: absolute; top: 0; right: 0; bottom: 0; width: 720px; background: url("${A(p.img)}") ${p.pos} / cover; }
.fade { position: absolute; inset: 0; background: linear-gradient(90deg, #000 0%, #000 34%, rgba(0,0,0,.86) 50%, rgba(0,0,0,.35) 78%, rgba(0,0,0,.25) 100%); }
.frame { position: absolute; inset: 24px; border: 1px solid rgba(226,171,69,.55); }
.logo { position: absolute; left: 72px; top: 64px; width: 250px; }
.copy { position: absolute; left: 72px; top: 196px; width: 640px; }
.eyebrow { font-size: 19px; font-weight: 700; letter-spacing: .2em; text-transform: uppercase; color: #e2ab45; margin-bottom: 22px; }
h1 { font-size: 66px; font-weight: 400; line-height: 1.06; letter-spacing: -0.05em; }
.rule { width: 72px; height: 3px; background: #e2ab45; margin: 30px 0 22px; }
.sub { font-size: 25px; line-height: 1.4; color: rgba(255,255,255,.78); max-width: 560px; }
.url { position: absolute; left: 72px; bottom: 56px; font-size: 18px; letter-spacing: .08em; color: rgba(255,255,255,.6); }
</style></head><body>
<div class="photo"></div><div class="fade"></div><div class="frame"></div>
<img class="logo" src="${A("img/logo-blanc.png")}" alt="">
<div class="copy"><div class="eyebrow">${esc(p.eyebrow)}</div><h1>${esc(p.title)}</h1><div class="rule"></div><div class="sub">${esc(p.sub)}</div></div>
<div class="url">godotetfils-chartres.fr</div>
</body></html>`;

mkdirSync(resolve(ROOT, "assets/img/og"), { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
for (const p of PAGES) {
  const tmp = resolve(tmpdir(), `og-${p.slug}.html`);
  writeFileSync(tmp, html(p));
  await page.goto(pathToFileURL(tmp).href, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(150);
  await page.screenshot({ path: resolve(ROOT, `assets/img/og/${p.slug}.jpg`), type: "jpeg", quality: 86 });
  console.log("OK", p.slug);
}
await browser.close();
