HTML = """
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ortak Ag Kurucu</title>
<style>
:root {
    --bg-1: #f7f7f2;
    --bg-2: #e8ebdf;
    --ink: #1f2a1f;
    --muted: #4f5e50;
    --card: #ffffff;
    --line: #d7decf;
    --accent: #0b7a4b;
    --accent-2: #0e5d8a;
    --danger: #8a2f2f;
    --table-header-bg: #f6f8f3;
}
* { box-sizing: border-box; }
body {
    margin: 0;
    font-family: "Segoe UI", "Trebuchet MS", sans-serif;
    color: var(--ink);
    background:
        radial-gradient(circle at 15% 15%, #ffffff 0%, transparent 35%),
        radial-gradient(circle at 90% 0%, #e4efe8 0%, transparent 40%),
        linear-gradient(135deg, var(--bg-1), var(--bg-2));
    min-height: 100vh;
}
.container {
    max-width: 1080px;
    margin: 28px auto;
    padding: 0 16px 28px;
}
.hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 16px;
}
.brand {
    display: flex;
    gap: 14px;
    align-items: center;
}
.logo {
    width: 52px;
    height: 52px;
    border-radius: 12px;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    position: relative;
    box-shadow: 0 10px 22px rgba(0, 0, 0, 0.16);
}
.logo::before,
.logo::after {
    content: "";
    position: absolute;
    border: 2px solid #dff4e8;
    border-radius: 8px;
}
.logo::before {
    width: 20px;
    height: 20px;
    left: 8px;
    top: 8px;
}
.logo::after {
    width: 20px;
    height: 20px;
    right: 8px;
    bottom: 8px;
}
h1 {
    margin: 0;
    font-size: 26px;
    letter-spacing: 0.4px;
}
.sub {
    margin: 4px 0 0;
    color: var(--muted);
    font-size: 14px;
}
.logout {
    text-decoration: none;
    color: #fff;
    background: linear-gradient(135deg, #434343, #1c1c1c);
    border-radius: 9px;
    padding: 8px 12px;
    font-size: 13px;
}
.grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
}
.card {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 14px;
    box-shadow: 0 8px 20px rgba(12, 22, 10, 0.08);
}
.full { grid-column: 1 / -1; }
h3 {
    margin: 0 0 10px;
    font-size: 16px;
}
label {
    display: block;
    margin: 8px 0 5px;
    font-size: 13px;
    color: var(--muted);
}
input, select {
    width: 100%;
    border: 1px solid #bac8b8;
    border-radius: 10px;
    padding: 10px 11px;
    font-size: 14px;
    background: #fcfffb;
}
input:focus, select:focus {
    outline: none;
    border-color: #66a387;
    box-shadow: 0 0 0 3px rgba(11, 122, 75, 0.15);
}
button {
    margin-top: 11px;
    border: none;
    border-radius: 10px;
    padding: 10px 14px;
    color: #fff;
    background: linear-gradient(135deg, var(--accent), #0a6b40);
    cursor: pointer;
    font-weight: 600;
}
.btn-secondary {
    background: linear-gradient(135deg, var(--accent-2), #11476a);
}
.muted {
    color: var(--muted);
    font-size: 13px;
}
pre {
    margin: 0;
    padding: 12px;
    background: #f6f8f3;
    border: 1px solid var(--line);
    border-radius: 10px;
    max-height: 240px;
    overflow: auto;
}
.status {
    border-left: 4px solid var(--accent);
}
.status.error {
    border-left-color: var(--danger);
}
@media (max-width: 840px) {
    .grid { grid-template-columns: 1fr; }
}
.activity-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}
.activity-table th,
.activity-table td {
    text-align: left;
    padding: 7px 10px;
    border-bottom: 1px solid var(--line);
}
.activity-table thead th {
    color: var(--muted);
    font-weight: 600;
    background: var(--table-header-bg);
}
.activity-table tbody tr:last-child td { border-bottom: none; }
.cell-ts { white-space: nowrap; color: var(--muted); }
.cell-level { font-weight: 600; }
.row-error .cell-level { color: var(--danger); }
.row-warn .cell-level { color: #7a5a0b; }
.row-info .cell-level { color: var(--accent); }
</style>
</head>
<body>
<main class="container">
    <section class="hero">
        <div class="brand">
            <div class="logo"></div>
            <div>
                <h1>Ortak Ag Kurucu</h1>
                <p class="sub">Mini NAS kontrol paneli</p>
            </div>
        </div>
        <a class="logout" href="/logout">Cikis</a>
    </section>

    <section class="grid">
        <article class="card">
            <h3>Ag ve Paylasim Ayarlari</h3>
            <form action="/ayar" method="post">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <label>Paylasim Adi</label>
                <input name="paylasim" value="{{ayar.paylasim}}" required>

                <label>IP Adresi</label>
                <input name="ip" value="{{ayar.ip}}" required>

                <label>Subnet Mask</label>
                <input name="subnet" value="{{ayar.subnet}}" required>

                <label>Ag Adaptoru</label>
                <input name="adapter" value="{{ayar.adapter}}" required>

                <button class="btn-secondary" name="aksiyon" value="kaydet">Sadece Kaydet</button>
                <button name="aksiyon" value="uygula">Kaydet ve Agi Uygula</button>
            </form>
            <p class="muted">Not: Modem arayuzun 192.168.2.1 ise PC IP icin 192.168.2.10 gibi DHCP disi bir adres kullan. Bu sistem internet gerektirmeden yerel agda calisir.</p>
        </article>

        <article class="card">
            <h3>Klasor Paylas</h3>
            <form action="/klasor" method="post">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <label>Klasor Yolu</label>
                <input name="klasor" placeholder="C:\\Paylasim" required>
                <button>Paylas</button>
            </form>
        </article>

        <article class="card">
            <h3>Kullanici Yetkisi</h3>
            <form action="/yetki" method="post">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <label>Kullanici</label>
                <input name="kullanici" placeholder="Bilgisayar\\kullanici" required>

                <label>Yetki</label>
                <select name="yetki">
                    <option>READ</option>
                    <option>CHANGE</option>
                    <option>FULL</option>
                </select>

                <button>Yetki Ver</button>
            </form>
        </article>

        <article class="card">
            <h3>Panel Sifresi Degistir</h3>
            <form action="/sifre" method="post">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <label>Mevcut Sifre</label>
                <input type="password" name="eski_sifre" required>
                <label>Yeni Sifre</label>
                <input type="password" name="yeni_sifre" minlength="6" required>
                <button>Sifreyi Guncelle</button>
            </form>
        </article>

        <article class="card full">
            <h3>Paylasimlar</h3>
            <pre>{{paylasim}}</pre>
        </article>

        <article class="card full status {{durum_sinifi}}">
            <h3>Durum</h3>
            <pre>{{mesaj}}</pre>
        </article>

        <article class="card full">
            <h3>Son Aktiviteler</h3>
            <table class="activity-table">
                <thead>
                    <tr>
                        <th>Zaman</th>
                        <th>Seviye</th>
                        <th>Olay</th>
                        <th>Detay</th>
                    </tr>
                </thead>
                <tbody>
                    {% for row in son_aktiviteler %}
                    <tr class="row-{{ row.level | lower }}">
                        <td class="cell-ts">{{ row.ts }}</td>
                        <td class="cell-level">{{ row.level }}</td>
                        <td>{{ row.event }}</td>
                        <td class="muted">{{ row.details }}</td>
                    </tr>
                    {% else %}
                    <tr><td colspan="4" class="muted">Henuz kayit yok.</td></tr>
                    {% endfor %}
                </tbody>
            </table>
        </article>
    </section>
</main>
</body>
</html>
"""

LOGIN_HTML = """
<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Panel Giris</title>
<style>
body {
    margin: 0;
    min-height: 100vh;
    display: grid;
    place-items: center;
    background: linear-gradient(140deg, #eef3e9, #dbe8df);
    font-family: "Segoe UI", sans-serif;
}
.card {
    width: 340px;
    background: #fff;
    border-radius: 14px;
    border: 1px solid #dbe2d5;
    padding: 18px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.11);
}
h2 { margin: 0 0 10px; }
input {
    width: 100%;
    border: 1px solid #b7c8bc;
    border-radius: 10px;
    padding: 10px;
    margin-top: 6px;
}
button {
    margin-top: 12px;
    width: 100%;
    border: none;
    border-radius: 10px;
    color: #fff;
    padding: 10px;
    background: linear-gradient(135deg, #0b7a4b, #0e5d8a);
}
.err { color: #8a2f2f; font-size: 13px; }
</style>
</head>
<body>
<form class="card" action="/login" method="post">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <h2>Panel Girisi</h2>
    <div class="err">{{hata}}</div>
    <label>Sifre</label>
    <input type="password" name="sifre" autofocus required>
    <button>Giris</button>
</form>
</body>
</html>
"""
