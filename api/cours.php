<?php
// Cours de l'or et de l'argent en euros, avec historique : version PHP de api/cours.js pour l'hébergement Apache / LiteSpeed (Hostinger).
// Appelé par le site sur /api/cours?range=1d|7d|1m|1y|5y (réécrit vers ce fichier par .htaccess).
// Le navigateur ne contacte que ce site ; les sources sont interrogées côté serveur, sans clé :
//   - cours instantané : gold-api.com (XAU et XAG en dollars)
//   - taux dollar → euro : Frankfurter (BCE), secours open.er-api.com
//   - historique : Yahoo Finance (contrats à terme « GC=F » or et « SI=F » argent, en dollars)
// Réponse mise en cache 60 secondes (fichier temporaire) pour ne pas solliciter les sources à chaque visite.

const OZ = 31.1034768;       // grammes dans une once troy
const MAX_POINTS = 120;
const CACHE_TTL = 60;        // secondes
const STALE_TTL = 6 * 3600;  // on ressert une ancienne réponse si les sources sont indisponibles

$RANGES = ['1d' => 1, '7d' => 7, '1m' => 31, '1y' => 366, '5y' => 1827];
$range = isset($_GET['range']) && isset($RANGES[$_GET['range']]) ? $_GET['range'] : '1m';

header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');

$dir = sys_get_temp_dir() . '/godot-cours';
if (!is_dir($dir)) { @mkdir($dir, 0700, true); }
$cache = $dir . '/' . $range . '.json';

function out($json, $code = 200, $cacheControl = 'public, max-age=60') {
    http_response_code($code);
    header('Cache-Control: ' . $cacheControl);
    echo $json;
    exit;
}

if (is_file($cache) && time() - filemtime($cache) < CACHE_TTL) {
    out(file_get_contents($cache));
}

function http_get($url, $timeout = 7) {
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_TIMEOUT => $timeout, CURLOPT_CONNECTTIMEOUT => 4,
        CURLOPT_HTTPHEADER => ['Accept: application/json'], CURLOPT_USERAGENT => 'Mozilla/5.0 (compatible; godot-cours/1.0)',
    ]);
    $body = curl_exec($ch);
    $code = curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
    curl_close($ch);
    return ($body !== false && $code >= 200 && $code < 300) ? json_decode($body, true) : null;
}

function usd_eur() {
    $d = http_get('https://api.frankfurter.dev/v1/latest?base=USD&symbols=EUR');
    if (isset($d['rates']['EUR']) && $d['rates']['EUR'] > 0) return (float)$d['rates']['EUR'];
    $d = http_get('https://open.er-api.com/v6/latest/USD');
    if (isset($d['rates']['EUR']) && $d['rates']['EUR'] > 0) return (float)$d['rates']['EUR'];
    return null;
}

// Taux dollar → euro quotidiens, reportés sur les week-ends et jours fériés : retourne une fonction date → taux.
function fx_series($fromTs, $toTs) {
    $d = http_get('https://api.frankfurter.dev/v1/' . gmdate('Y-m-d', $fromTs) . '..' . gmdate('Y-m-d', $toTs) . '?base=USD&symbols=EUR', 9);
    if (empty($d['rates'])) return null;
    $map = [];
    foreach ($d['rates'] as $day => $r) { if (isset($r['EUR'])) $map[$day] = (float)$r['EUR']; }
    ksort($map);
    if (!$map) return null;
    $first = reset($map);
    return function ($ts) use ($map, $first) {
        $t = $ts;
        for ($i = 0; $i < 12; $i++) {
            $k = gmdate('Y-m-d', $t);
            if (isset($map[$k])) return $map[$k];
            $t -= 86400;
        }
        return $first;
    };
}

function sample_points($pts) {
    $n = count($pts);
    if ($n <= MAX_POINTS) return $pts;
    $out = [];
    $step = ($n - 1) / (MAX_POINTS - 1);
    for ($i = 0; $i < MAX_POINTS; $i++) { $out[] = $pts[(int)round($i * $step)]; }
    return $out;
}

// Historique Yahoo Finance : [[timestamp, prix_usd_once], ...]
function yahoo_history($sym, $range, $now) {
    switch ($range) {
        case '1d': $q = 'range=1d&interval=5m'; break;
        case '7d': $q = 'period1=' . ($now - 7 * 86400) . '&period2=' . $now . '&interval=60m'; break;
        case '1m': $q = 'period1=' . ($now - 31 * 86400) . '&period2=' . $now . '&interval=1d'; break;
        case '1y': $q = 'period1=' . ($now - 366 * 86400) . '&period2=' . $now . '&interval=1d'; break;
        default:   $q = 'period1=' . ($now - 1827 * 86400) . '&period2=' . $now . '&interval=1wk';
    }
    $y = http_get('https://query1.finance.yahoo.com/v8/finance/chart/' . $sym . '?' . $q, 9);
    $r = $y['chart']['result'][0] ?? null;
    if (!$r || empty($r['timestamp']) || empty($r['indicators']['quote'][0]['close'])) return null;
    $out = [];
    foreach ($r['timestamp'] as $i => $t) {
        $c = $r['indicators']['quote'][0]['close'][$i] ?? null;
        if ($c !== null && $c > 0) $out[] = [(int)$t, (float)$c];
    }
    return $out;
}

$now = time();
$liveAu = http_get('https://api.gold-api.com/price/XAU');
$liveAg = http_get('https://api.gold-api.com/price/XAG');
$rate = usd_eur();
if (!isset($liveAu['price']) || $liveAu['price'] <= 0 || !$rate) {
    if (is_file($cache) && $now - filemtime($cache) < STALE_TTL) out(file_get_contents($cache), 200, 'no-store');
    out(json_encode(['error' => 'Cours momentanément indisponibles']), 502, 'no-store');
}

$intraday = ($range === '1d' || $range === '7d');
$fx = $intraday ? null : fx_series($now - $RANGES[$range] * 86400, $now);

// Un métal : cours instantané converti en euros + historique (facultatif : s'il échoue, le prix s'affiche quand même).
function metal($live, $sym, $range, $now, $rate, $fx, $intraday) {
    if (!isset($live['price']) || $live['price'] <= 0) return [null, null];
    $usd = (float)$live['price'];
    $eurOz = $usd * $rate;
    $eurG = $eurOz / OZ;
    $hist = null;
    $usdPts = yahoo_history($sym, $range, $now);
    if ($usdPts) {
        $pts = [];
        foreach ($usdPts as [$t, $p]) {
            $r = $intraday ? $rate : ($fx ? $fx($t) : $rate);
            $v = $p * $r / OZ;
            if ($v > 0) $pts[] = [$t, round($v, 4)];
        }
        $pts = sample_points($pts);
        if ($pts) { $pts[count($pts) - 1] = [$now, round($eurG, 4)]; $hist = $pts; }  // la courbe se termine sur le cours instantané
    }
    return [['usd_oz' => $usd, 'eur_oz' => $eurOz, 'eur_g' => $eurG], $hist];
}

[$au, $histAu] = metal($liveAu, 'GC=F', $range, $now, $rate, $fx, $intraday);
[$ag, $histAg] = metal($liveAg, 'SI=F', $range, $now, $rate, $fx, $intraday);

$payload = ['updatedAt' => gmdate('c', $now), 'range' => $range, 'eur_usd' => $rate, 'or' => $au, 'history' => ['or' => $histAu]];
if ($ag) { $payload['argent'] = $ag; $payload['history']['argent'] = $histAg; }
$json = json_encode($payload, JSON_UNESCAPED_UNICODE);
@file_put_contents($cache, $json, LOCK_EX);
out($json);
