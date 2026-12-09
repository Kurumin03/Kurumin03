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
import datetime
import http.server
import json
import secrets
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

REDIRECT = "http://127.0.0.1:8888/callback"
SCOPES = "user-read-currently-playing user-read-recently-played user-top-read"


def ask(label):
    """Visible prompt (a hidden prompt on Windows often ignores Ctrl+V). Checks the 32-character format."""
    while True:
        value = input(label).strip().strip('"').strip("'")
        if len(value) == 32 and all(c in "0123456789abcdef" for c in value.lower()):
            return value
        print("  That doesn't look right (got %d characters; Spotify's are 32 letters/numbers). Try again.\n" % len(value))


def main():
    print("Paste with right-click or Ctrl+V. The secret only stays in this terminal.\n")
    client_id = ask("Spotify Client ID: ")
    client_secret = ask("Spotify Client Secret: ")
    print("  OK, secret ending in ...%s\n" % client_secret[-4:])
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
            elif "error" in qs:
                result["error"] = qs["error"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            msg = "All set! You can close this tab." if ok else "Something went wrong; check the terminal."
            self.wfile.write(("<h2 style='font-family:sans-serif'>%s</h2>" % msg).encode())

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 8888), Handler)
    print("\nOpening Spotify in your browser. If it does not open, visit:\n" + url + "\n")
    webbrowser.open(url)
    while "code" not in result and "error" not in result:
        server.handle_request()
    if "error" in result:
        print("Spotify did not grant access (%s). Run this again and click Agree." % result["error"])
        return

    auth = base64.b64encode(("%s:%s" % (client_id, client_secret)).encode()).decode()
    data = urllib.parse.urlencode({
        "grant_type": "authorization_code", "code": result["code"], "redirect_uri": REDIRECT,
    }).encode()
    req = urllib.request.Request("https://accounts.spotify.com/api/token", data=data, headers={
        "Authorization": "Basic " + auth, "Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req) as resp:
            token = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        print("\nSpotify refused the token request (%d): %s\n" % (exc.code, detail))
        if "invalid_client" in detail:
            print("The Client Secret doesn't match this Client ID. In the dashboard, open the app's")
            print("Settings, click 'View client secret', copy it again and rerun this script.")
        elif "invalid_grant" in detail:
            print("The login code expired or the redirect URI doesn't match. Check the dashboard has")
            print("exactly http://127.0.0.1:8888/callback, then rerun this script.")
        return
    print("SPOTIFY_REFRESH_TOKEN =\n\n" + token["refresh_token"] + "\n")
    renew = datetime.date.today() + datetime.timedelta(days=180)
    print("Add it as a repository secret, together with the Client ID and Client Secret.")
    print("Spotify refresh tokens expire after 6 months: run this again before %s." % renew.isoformat())


if __name__ == "__main__":
    main()
