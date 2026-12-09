"""One-time helper: get a Spotify refresh token for the turntable card.

1. Create an app at https://developer.spotify.com/dashboard
   - Redirect URI:  http://127.0.0.1:8888/callback
   - API:           Web API
2. Run:  python scripts/spotify_auth.py
   Paste the Client ID and Client Secret when asked, then log in to Spotify
   in the browser window that opens.
3. Add three repository secrets (Settings > Secrets and variables > Actions):
   SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REFRESH_TOKEN

Nothing is saved to disk; the refresh token is only printed in this terminal.
Spotify refresh tokens last 6 months from when you log in here, so run this
again about twice a year and update SPOTIFY_REFRESH_TOKEN.
"""
import base64
import getpass
import http.server
import json
import secrets
import urllib.parse
import urllib.request
import webbrowser

REDIRECT = "http://127.0.0.1:8888/callback"
SCOPES = "user-read-currently-playing user-read-recently-played user-top-read"


def main():
    client_id = input("Spotify Client ID: ").strip()
    client_secret = getpass.getpass("Spotify Client Secret (hidden): ").strip()
    state = secrets.token_urlsafe(16)
    url = "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode({
        "client_id": client_id, "response_type": "code", "redirect_uri": REDIRECT,
        "scope": SCOPES, "state": state,
    })
    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            ok = qs.get("state", [""])[0] == state and "code" in qs
            if ok:
                result["code"] = qs["code"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            msg = "All set! You can close this tab." if ok else "Something went wrong; check the terminal."
            self.wfile.write(("<h2 style='font-family:sans-serif'>%s</h2>" % msg).encode())

        def log_message(self, *args):
            pass

    print("\nOpening Spotify in your browser. If it does not open, visit:\n" + url + "\n")
    webbrowser.open(url)
    server = http.server.HTTPServer(("127.0.0.1", 8888), Handler)
    while "code" not in result:
        server.handle_request()

    auth = base64.b64encode(("%s:%s" % (client_id, client_secret)).encode()).decode()
    data = urllib.parse.urlencode({
        "grant_type": "authorization_code", "code": result["code"], "redirect_uri": REDIRECT,
    }).encode()
    req = urllib.request.Request("https://accounts.spotify.com/api/token", data=data, headers={
        "Authorization": "Basic " + auth, "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req) as resp:
        token = json.loads(resp.read())
    print("SPOTIFY_REFRESH_TOKEN =\n\n" + token["refresh_token"] + "\n")
    import datetime
    renew = datetime.date.today() + datetime.timedelta(days=180)
    print("Add it as a repository secret, together with the Client ID and Client Secret.")
    print("Spotify refresh tokens expire after 6 months: run this again before %s." % renew.isoformat())


if __name__ == "__main__":
    main()
