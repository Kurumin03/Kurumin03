"""Render the live cards: player stats (GitHub) and the turntable (Spotify).

Runs in GitHub Actions with only the standard library.

  python scripts/update_cards.py --out dist          # real data from env vars
  python scripts/update_cards.py --out dist --demo   # sample data, no network

Env: GITHUB_TOKEN, GH_LOGIN, SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REFRESH_TOKEN
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from art import (  # noqa: E402
    BROWN, BROWN_DARK, FOREST, INK, INK_SOFT, MONO, NIGHT, PAPER, PAPER_DEEP, RED, SERIF, SUN,
    SUN_DEEP, WOOD, WOOD_GRAIN, chip, clip, esc, svg, window,
)
from pixelfont import text_path  # noqa: E402

UA = {"User-Agent": "profile-cards-script"}


def http(url, data=None, headers=None, raw=False):
    req = urllib.request.Request(url, data=data, headers=dict(UA, **(headers or {})))
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = resp.read()
        if raw:
            return body, resp.headers.get("Content-Type", "image/jpeg")
        return json.loads(body) if body else None


# ================================================================ GitHub stats

def gql(token, query, variables=None):
    payload = json.dumps({"query": query, "variables": variables or {}}).encode()
    res = http("https://api.github.com/graphql", payload,
               {"Authorization": "bearer " + token, "Content-Type": "application/json"})
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    return res["data"]


def fetch_stats(token, login):
    q = """
    query($login:String!){ user(login:$login){
      createdAt
      followers{totalCount}
      pullRequests{totalCount}
      issues{totalCount}
      repositories(ownerAffiliations:OWNER,isFork:false,first:100,orderBy:{field:UPDATED_AT,direction:DESC}){
        totalCount
        nodes{ stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } }
      }
      contributionsCollection{ contributionYears totalCommitContributions }
    }}"""
    user = gql(token, q, {"login": login})["user"]
    years = user["contributionsCollection"]["contributionYears"]
    parts = []
    for y in years:
        parts.append(
            'y%d: contributionsCollection(from:"%d-01-01T00:00:00Z", to:"%d-12-31T23:59:59Z")'
            "{ contributionCalendar{ totalContributions } }" % (y, y, y))
    lifetime = 0
    if parts:
        data = gql(token, "query($login:String!){ user(login:$login){ %s } }" % " ".join(parts), {"login": login})
        lifetime = sum(v["contributionCalendar"]["totalContributions"] for v in data["user"].values())
    langs = {}
    stars = 0
    for repo in user["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            entry = langs.setdefault(name, [0, edge["node"]["color"] or SUN_DEEP])
            entry[0] += edge["size"]
    total = float(sum(v[0] for v in langs.values())) or 1.0
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:5]
    return {
        "lifetime": lifetime,
        "commits_year": user["contributionsCollection"]["totalCommitContributions"],
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "stars": stars,
        "repos": user["repositories"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "since": user["createdAt"][:4],
        "langs": [(name, size / total, color) for name, (size, color) in top],
    }


def demo_stats():
    return {
        "lifetime": 642, "commits_year": 211, "prs": 14, "issues": 9, "stars": 23, "repos": 18,
        "followers": 12, "since": "2021",
        "langs": [("Python", .38, "#3572A5"), ("C++", .24, "#f34b7d"), ("JavaScript", .18, "#f1e05a"),
                  ("C", .12, "#555555"), ("HTML", .08, "#e34c26")],
    }


def level_of(xp):
    """Level grows with the square root of lifetime contributions: Lv = floor(sqrt(xp/5)) + 1."""
    lvl = int(math.sqrt(xp / 5.0)) + 1
    lo, hi = 5 * (lvl - 1) ** 2, 5 * lvl ** 2
    return lvl, xp - lo, hi - lo


def stats_card(s, note=""):
    W, H = 840, 260
    body = window(0, 0, W, H)
    lvl, have, need = level_of(s["lifetime"])
    # level emblem
    body += '<rect x="26" y="26" width="200" height="208" rx="8" fill="%s"/>' % NIGHT
    body += text_path("LEVEL", 126, 42, 3, fill=SUN_DEEP, anchor="middle")
    body += text_path(str(lvl), 126, 74, 9, fill=SUN, shadow="#000000", anchor="middle")
    body += '<rect x="42" y="158" width="168" height="16" rx="3" fill="#33366b"/>'
    body += '<rect class="xp" x="42" y="158" width="%.1f" height="16" rx="3" fill="%s"/>' % (
        max(6, 168.0 * have / max(need, 1)), SUN)
    for i in range(1, 8):
        body += '<rect x="%d" y="158" width="2" height="16" fill="%s" opacity=".55"/>' % (42 + i * 21, NIGHT)
    body += text_path("XP", 42, 182, 2, fill=PAPER)
    body += '<text x="210" y="195" text-anchor="end" font-family="%s" font-size="12" fill="%s">%d / %d</text>' % (
        MONO, PAPER, have, need)
    body += '<text x="126" y="220" text-anchor="middle" font-family="%s" font-size="11" fill="#b9bce0">adventuring since %s</text>' % (
        MONO, s["since"])
    # attributes
    x0 = 252
    c, w = chip(x0, 24, "CLASS: ROBOTICS ENGINEER · GAME DEV", fill=SUN, color=INK, size=10)
    body += c
    rows = [
        ("Lifetime contributions", s["lifetime"]),
        ("Commits this year", s["commits_year"]),
        ("Pull requests", s["prs"]),
        ("Issues opened", s["issues"]),
        ("Stars earned", s["stars"]),
        ("Public repos", s["repos"]),
    ]
    for i, (label, value) in enumerate(rows):
        y = 74 + i * 27
        body += '<rect x="%d" y="%d" width="8" height="8" fill="%s"/>' % (x0, y - 9, (SUN_DEEP, RED, FOREST)[i % 3])
        body += '<text x="%d" y="%d" font-family="%s" font-size="14" fill="%s">%s</text>' % (
            x0 + 16, y, SERIF, INK, esc(label))
        body += '<path d="M%d %dH%d" stroke="%s" stroke-width="2" stroke-dasharray="2 4"/>' % (
            x0 + 182, y - 4, 506, INK_SOFT)
        body += '<text x="%d" y="%d" text-anchor="end" font-family="%s" font-size="15" font-weight="700" fill="%s">%s</text>' % (
            540, y, MONO, INK, "{:,}".format(value))
    # skill tree
    x1 = 574
    body += text_path("SKILL TREE", x1, 28, 2, fill=INK)
    for i, (name, share, color) in enumerate(s["langs"][:5]):
        y = 62 + i * 34
        body += '<text x="%d" y="%d" font-family="%s" font-size="13" fill="%s">%s</text>' % (
            x1, y, SERIF, INK, esc(clip(name, 16)))
        body += '<text x="%d" y="%d" text-anchor="end" font-family="%s" font-size="12" fill="%s">%.0f%%</text>' % (
            806, y, MONO, INK_SOFT, share * 100)
        body += '<rect x="%d" y="%d" width="232" height="10" rx="3" fill="%s"/>' % (x1, y + 6, PAPER_DEEP)
        body += '<rect class="bar" x="%d" y="%d" width="%.1f" height="10" rx="3" fill="%s" stroke="%s" stroke-width="1"/>' % (
            x1, y + 6, max(8, 232 * share), color, INK)
    if not s["langs"]:
        body += '<text x="%d" y="70" font-family="%s" font-size="12" fill="%s">skills load on the next run</text>' % (
            x1, MONO, INK_SOFT)
    if note:
        body += '<text x="814" y="236" text-anchor="end" font-family="%s" font-size="10" fill="%s">%s</text>' % (
            MONO, INK_SOFT, esc(note))
    style = (
        ".xp{animation:grow 1.6s ease-out both}.bar{animation:grow 1.2s ease-out both}"
        "@keyframes grow{from{transform:scaleX(0)}}.xp,.bar{transform-box:fill-box;transform-origin:left}"
    )
    return svg(W, H, body, "Player stats: level %d, %d lifetime contributions" % (lvl, s["lifetime"]), style)


# ================================================================ Spotify

class ReconnectNeeded(Exception):
    """The refresh token expired (6 months), was revoked, or was replaced."""


def spotify_token():
    cid, secret, refresh = (os.environ.get(k) for k in (
        "SPOTIFY_CLIENT_ID", "SPOTIFY_CLIENT_SECRET", "SPOTIFY_REFRESH_TOKEN"))
    if not (cid and secret and refresh):
        return None
    auth = base64.b64encode(("%s:%s" % (cid, secret)).encode()).decode()
    data = urllib.parse.urlencode({"grant_type": "refresh_token", "refresh_token": refresh}).encode()
    try:
        res = http("https://accounts.spotify.com/api/token", data, {
            "Authorization": "Basic " + auth, "Content-Type": "application/x-www-form-urlencoded"})
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        if "invalid_grant" in detail:
            raise ReconnectNeeded(detail)
        raise RuntimeError("token refresh failed: %s %s" % (exc.code, detail))
    # Spotify may rotate the refresh token; the old one stops working at once,
    # so hand the new one to the workflow, which saves it as the repo secret.
    new = res.get("refresh_token")
    out = os.environ.get("SPOTIFY_NEW_TOKEN_FILE")
    if new and new != refresh and out:
        print("::add-mask::" + new)
        with open(out, "w") as fh:
            fh.write(new)
        print("Spotify issued a new refresh token; the workflow will save it.")
    return res["access_token"]


def image_uri(images, want):
    """Download the album image closest to `want` px and inline it, so the SVG has no outside links."""
    if not images:
        return None
    best = min(images, key=lambda im: abs((im.get("width") or want) - want))
    try:
        body, ctype = http(best["url"], raw=True)
        return "data:%s;base64,%s" % (ctype.split(";")[0], base64.b64encode(body).decode())
    except Exception as exc:
        print("album art skipped:", exc)
        return None


def track_info(track, art_px):
    return {
        "title": track["name"],
        "artist": ", ".join(a["name"] for a in track["artists"]),
        "art": image_uri(track["album"]["images"], art_px),
    }


def fetch_spotify():
    token = spotify_token()
    if not token:
        return None
    h = {"Authorization": "Bearer " + token}
    now, playing = None, False
    try:
        cur = http("https://api.spotify.com/v1/me/player/currently-playing", headers=h)
        if cur and cur.get("item") and cur.get("currently_playing_type") == "track":
            now, playing = cur["item"], bool(cur.get("is_playing"))
    except urllib.error.HTTPError as exc:
        print("currently-playing:", exc)
    if not now:
        recent = http("https://api.spotify.com/v1/me/player/recently-played?limit=1", headers=h)
        if recent.get("items"):
            now = recent["items"][0]["track"]
    top = http("https://api.spotify.com/v1/me/top/tracks?time_range=short_term&limit=5", headers=h)
    return {
        "now": track_info(now, 300) if now else None,
        "playing": playing,
        "top": [track_info(t, 64) for t in top.get("items", [])],
    }


def demo_spotify():
    def art(c1, c2):
        s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10" fill="%s"/>'
             '<circle cx="5" cy="5" r="3" fill="%s"/></svg>' % (c1, c2))
        return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()
    names = [("Sample Song Title", "Sample Artist"), ("Another Favourite", "Some Band"),
             ("Late Night Track", "Producer Name"), ("A Rather Long Song Title That Needs Clipping", "Artist"),
             ("Short", "Duo Name"), ("Fifth Track", "Singer")]
    cols = [("#6b8fd6", "#f2b935"), ("#d9483b", "#fbf1dc"), ("#5e7b5a", "#e8893a"),
            ("#2b2d5c", "#f3e2bd"), ("#e0952b", "#2b2d5c"), ("#9a6bd6", "#fbf1dc")]
    tracks = [{"title": t, "artist": a, "art": art(*c)} for (t, a), c in zip(names, cols)]
    return {"now": tracks[0], "playing": True, "top": tracks[1:]}


def wood_grain(x, y, w, h, seed=7):
    rnd = random.Random(seed)
    out = ""
    for i in range(14):
        gy = y + 12 + i * (h - 24) / 13.0
        d = "M%g %g" % (x + 6, gy)
        steps = 8
        for k in range(1, steps + 1):
            px = x + 6 + (w - 12) * k / steps
            d += " Q%g %g %g %g" % (px - (w - 12) / steps / 2, gy + rnd.uniform(-3, 3), px, gy + rnd.uniform(-1.5, 1.5))
        out += '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" opacity=".7"/>' % (
            d, WOOD_GRAIN, rnd.uniform(1, 2.2))
    return out


def turntable(now, playing):
    cx, cy, r = 164, 152, 110
    out = "<defs>"
    out += ('<radialGradient id="vinyl" cx=".5" cy=".5" r=".5"><stop offset=".3" stop-color="#3a3a3e"/>'
            '<stop offset="1" stop-color="#17171a"/></radialGradient>')
    out += '<clipPath id="label"><circle cx="%d" cy="%d" r="40"/></clipPath>' % (cx, cy)
    out += '<clipPath id="deck"><rect x="26" y="26" width="324" height="252" rx="18"/></clipPath>'
    out += "</defs>"
    # wooden deck
    out += '<rect x="30" y="32" width="324" height="252" rx="18" fill="%s" opacity=".35"/>' % BROWN_DARK
    out += '<rect x="26" y="26" width="324" height="252" rx="18" fill="%s"/>' % WOOD
    out += '<g clip-path="url(#deck)">%s</g>' % wood_grain(26, 26, 324, 252)
    out += '<rect x="26" y="26" width="324" height="252" rx="18" fill="none" stroke="%s" stroke-width="3"/>' % BROWN
    # record shadow + spinning disc
    out += '<circle cx="%d" cy="%d" r="%d" fill="#000" opacity=".22"/>' % (cx + 5, cy + 6, r)
    out += '<g class="disc">'
    out += '<circle cx="%d" cy="%d" r="%d" fill="url(#vinyl)"/>' % (cx, cy, r)
    for gr in range(48, r - 3, 7):
        out += '<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#4a4a50" stroke-width=".8" opacity=".8"/>' % (cx, cy, gr)
    out += '<circle cx="%d" cy="%d" r="44" fill="%s"/>' % (cx, cy, "#1c1c1f")
    if now and now.get("art"):
        out += '<image href="%s" xlink:href="%s" x="%d" y="%d" width="80" height="80" clip-path="url(#label)" preserveAspectRatio="xMidYMid slice"/>' % (
            now["art"], now["art"], cx - 40, cy - 40)
    else:
        out += '<circle cx="%d" cy="%d" r="40" fill="%s"/>' % (cx, cy, RED)
        out += '<path d="M%d %dA30 30 0 0 1 %d %d" fill="none" stroke="%s" stroke-width="3" opacity=".5"/>' % (
            cx - 26, cy - 14, cx + 26, cy - 14, PAPER)
    out += '<circle cx="%d" cy="%d" r="7" fill="#1c1c1f"/>' % (cx, cy)
    out += "</g>"
    # light sheen (does not spin)
    out += '<path d="M%d %dA%d %d 0 0 1 %d %dL%d %dz" fill="#fff" opacity=".07"/>' % (
        cx - 70, cy - 85, r, r, cx + 40, cy - 103, cx, cy)
    out += '<circle cx="%d" cy="%d" r="3" fill="%s"/>' % (cx, cy, PAPER)
    # tonearm
    out += '<rect x="318" y="38" width="16" height="24" rx="3" fill="%s" transform="rotate(28 326 50)"/>' % BROWN
    out += '<path d="M314 68L320 150L244 198" fill="none" stroke="#000" stroke-opacity=".18" stroke-width="6" transform="translate(4 5)" stroke-linejoin="round"/>'
    out += '<path d="M314 68L320 150L244 198" fill="none" stroke="#e6e7ee" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
    out += '<circle cx="314" cy="72" r="19" fill="%s"/><circle cx="314" cy="72" r="5" fill="%s"/>' % (BROWN, PAPER_DEEP)
    out += '<rect x="224" y="188" width="30" height="18" rx="2" fill="%s" transform="rotate(-32 239 197)"/>' % BROWN
    # pitch sliders and the little sun knob
    for sx, cls in ((292, "sl1"), (322, "sl2")):
        out += '<rect x="%d" y="212" width="5" height="56" rx="2" fill="%s"/>' % (sx, BROWN_DARK)
        for ty in range(214, 266, 6):
            out += '<rect x="%d" y="%d" width="5" height="1.5" fill="%s" opacity=".6"/>' % (sx - 8, ty, BROWN)
            out += '<rect x="%d" y="%d" width="5" height="1.5" fill="%s" opacity=".6"/>' % (sx + 8, ty, BROWN)
        out += '<rect class="%s" x="%d" y="226" width="17" height="20" rx="3" fill="%s" stroke="%s" stroke-width="2"/>' % (
            cls, sx - 6, "#a87346", BROWN_DARK)
    out += '<circle cx="56" cy="248" r="11" fill="#d6a76a" stroke="%s" stroke-width="2"/>' % BROWN
    for k in range(12):
        a = math.radians(k * 30)
        out += '<circle cx="%.1f" cy="%.1f" r="1.7" fill="%s"/>' % (56 + 16 * math.cos(a), 248 + 16 * math.sin(a), BROWN)
    return out


def music_card(sp, state="ok"):
    W, H = 840, 310
    body = window(0, 0, W, H)
    now = sp["now"] if sp else None
    body += turntable(now, sp["playing"] if sp else False)
    x = 380
    if state == "reconnect":
        label, color = "RECORD NEEDS RECONNECTING", RED
    elif sp is None:
        label, color = "RECORD NOT CONNECTED", INK_SOFT
    elif sp["playing"]:
        label, color = "NOW PLAYING", RED
    else:
        label, color = "LAST PLAYED", FOREST
    c, w = chip(x, 26, label, fill=color, color=PAPER, size=10)
    body += c
    if sp and sp["playing"]:
        for i in range(5):
            body += '<rect class="eq eq%d" x="%d" y="28" width="4" height="16" fill="%s"/>' % (i, x + w + 12 + i * 7, RED)
    if now:
        title, artist = now["title"], now["artist"]
    elif state == "reconnect":
        title, artist = "The needle slipped", "Spotify needs reconnecting (see scripts/spotify_auth.py)"
    else:
        title, artist = "Insert a record", "Spotify will appear here once it is connected"
    body += '<text x="%d" y="80" font-family="%s" font-size="23" font-weight="700" fill="%s">%s</text>' % (
        x, SERIF, INK, esc(clip(title, 30)))
    body += '<text x="%d" y="104" font-family="%s" font-size="15" font-style="italic" fill="%s">%s</text>' % (
        x, SERIF, INK_SOFT, esc(clip(artist, 44)))
    for px in range(x, 816, 8):
        body += '<rect x="%d" y="120" width="4" height="4" fill="%s"/>' % (px, SUN_DEEP)
    body += text_path("ON REPEAT", x, 136, 2, fill=INK)
    body += '<text x="%d" y="148" text-anchor="end" font-family="%s" font-size="11" fill="%s">most played · last 4 weeks</text>' % (
        814, MONO, INK_SOFT)
    top = sp["top"] if sp else []
    for i in range(5):
        y = 160 + i * 26
        if i % 2 == 0:
            body += '<rect x="%d" y="%d" width="%d" height="24" rx="4" fill="%s"/>' % (x - 6, y, 816 - x + 6, PAPER_DEEP)
        body += text_path(str(i + 1), x + 2, y + 5, 2, fill=SUN_DEEP)
        if i < len(top):
            t = top[i]
            if t.get("art"):
                body += '<image href="%s" xlink:href="%s" x="%d" y="%d" width="20" height="20"/>' % (
                    t["art"], t["art"], x + 20, y + 2)
            else:
                body += '<rect x="%d" y="%d" width="20" height="20" fill="%s"/>' % (x + 20, y + 2, RED)
            body += '<text x="%d" y="%d" font-family="%s" font-size="13" fill="%s"><tspan font-weight="700">%s</tspan>' \
                    '<tspan fill="%s">  %s</tspan></text>' % (
                        x + 50, y + 17, SERIF, INK, esc(clip(t["title"], 30)), INK_SOFT,
                        esc(clip(t["artist"], max(8, 52 - min(len(t["title"]), 30)))))
        else:
            body += '<text x="%d" y="%d" font-family="%s" font-size="12" fill="%s">- insert coin -</text>' % (
                x + 50, y + 17, MONO, INK_SOFT)
    style = (
        ".disc{transform-origin:164px 152px;animation:spin 4s linear infinite}"
        "@keyframes spin{to{transform:rotate(360deg)}}"
        ".sl1{animation:sl 3s ease-in-out infinite alternate}.sl2{animation:sl 2.2s ease-in-out infinite alternate-reverse}"
        "@keyframes sl{to{transform:translateY(16px)}}"
        ".eq{transform-box:fill-box;transform-origin:bottom;animation:eq .9s ease-in-out infinite alternate}"
        ".eq1{animation-delay:-.3s}.eq2{animation-delay:-.6s}.eq3{animation-delay:-.15s}.eq4{animation-delay:-.45s}"
        "@keyframes eq{from{transform:scaleY(.25)}}"
    )
    title = "Turntable: %s by %s" % (title, artist)
    return svg(W, H, body, title, style)


# ================================================================ main

def write(out_dir, name, content):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as fh:
        fh.write(content)
    print("wrote %s/%s (%.1f KB)" % (out_dir, name, len(content.encode()) / 1024))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--demo", action="store_true", help="sample data, no network")
    args = ap.parse_args()
    stamp = "updated " + dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

    if args.demo:
        stats, sp, state = demo_stats(), demo_spotify(), "ok"
        stamp = "sample data"
    else:
        token, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_LOGIN", "Kurumin03")
        stats = None
        if token:
            try:
                stats = fetch_stats(token, login)
            except Exception as exc:
                print("GitHub stats failed:", exc)
        if stats is None:
            stats = dict(demo_stats(), lifetime=0, commits_year=0, prs=0, issues=0, stars=0, repos=0, langs=[])
            stamp = "stats offline"
        sp, state = None, "ok"
        try:
            sp = fetch_spotify()
        except ReconnectNeeded as exc:
            print("::warning::Spotify refresh token no longer works; run scripts/spotify_auth.py again.", exc)
            state = "reconnect"
        except Exception as exc:
            print("::warning::Spotify failed this run:", exc)
            state = "error"

    # On a failed run, keep the last good card (the workflow restores it into --out).
    if stamp == "stats offline" and os.path.exists(os.path.join(args.out, "player-stats.svg")):
        print("keeping previous player-stats.svg")
    else:
        write(args.out, "player-stats.svg", stats_card(stats, stamp))
    if args.demo:
        write(args.out, "now-spinning.svg", music_card(sp))
    elif state == "error" and os.path.exists(os.path.join(args.out, "now-spinning.svg")):
        print("keeping previous now-spinning.svg")
    else:
        write(args.out, "now-spinning.svg", music_card(sp, state))


if __name__ == "__main__":
    main()
