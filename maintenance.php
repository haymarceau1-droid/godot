<?php
// Généré par tools/build.py : page de maintenance avec accès par mot de passe. Ne pas modifier à la main.
const SALT = '6cbfee976d2d39bcc86fed147dbef1a6';
const ITER = 200000;
const HASH = '2baaa2b14ddc0594c420a2bdd0d2e67362ea07d07d91ad381231f5a28ed684c3';
const TOKEN = '74eef591878170d20b0dfa874a11cb1c37393cbbdbcc0f404671966b2a2b67f5';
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
