#!/usr/bin/env python3
"""Connect a YouTube channel: the user signs in in their browser; the refresh token goes to the Keychain, never to a file or the chat.

  connect_youtube.py <account_id>

Needs the Google OAuth *Desktop* client JSON first: put it at Publishing/Credentials/youtube_client_secret.json, or set YOUTUBE_CLIENT_SECRET_FILE
in .env (see .env.example). The channel's login (refresh token) is saved in .env as YOUTUBE_REFRESH_TOKEN_<ACCOUNT>.
Scopes: youtube.upload, youtube.readonly, yt-analytics.readonly. NOT yet run against Google on this Mac.
"""
import base64, hashlib, http.server, json, os, secrets, subprocess, sys, threading, urllib.parse, urllib.request, webbrowser
from pathlib import Path
ROOT = Path(os.environ.get("MASTERRUN_ROOT") or Path(__file__).resolve().parents[3]); MR = ROOT / "Integrations/Tools/mr.py"
acct = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
get = lambda n: subprocess.run([sys.executable, str(MR), "secret", "get", n], capture_output=True, text=True)
cid, cs = get(f"youtube:{acct}:client-id"), get(f"youtube:{acct}:client-secret")
if cid.returncode or cs.returncode: sys.exit("no YouTube client found: put the Google client JSON at Publishing/Credentials/youtube_client_secret.json (see .env.example)")
cid, cs = cid.stdout.strip(), cs.stdout.strip()
verifier = secrets.token_urlsafe(64); challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode(); state = secrets.token_urlsafe(16)
box = {}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query); box.update({k: v[0] for k, v in q.items()})
        self.send_response(200); self.send_header("Content-Type", "text/plain"); self.end_headers(); self.wfile.write(b"Signed in. Close this tab: the result (connected or not, and which channel) is shown in the terminal / to Claude.")
    def log_message(self, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]; redirect = f"http://127.0.0.1:{port}"
scopes = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly"
url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({"client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": scopes, "code_challenge": challenge,
      "code_challenge_method": "S256", "access_type": "offline", "prompt": "consent", "state": state})
if "--print-url" in sys.argv:                       # for a browser driven by the agent: print the sign-in address instead of opening one
    print("SIGN-IN URL: " + url, flush=True)
else:
    print("Opening your browser to sign in. Choose the channel's Google account."); webbrowser.open(url)
threading.Thread(target=srv.handle_request).start(); srv.timeout = 300
import time
for _ in range(300):
    if box: break
    time.sleep(1)
if box.get("state") != state or "code" not in box: sys.exit(f"sign-in did not complete: {box.get('error', 'no code received')}")
data = urllib.parse.urlencode({"code": box["code"], "client_id": cid, "client_secret": cs, "redirect_uri": redirect, "grant_type": "authorization_code", "code_verifier": verifier}).encode()
tok = json.load(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data)))
if "refresh_token" not in tok: sys.exit("Google returned no refresh token; remove the app's access at myaccount.google.com/permissions and try again")
import importlib.util
_spec = importlib.util.spec_from_file_location("mr", MR); _mr = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mr)
# make sure the channel picked in the browser is this account's channel (17 channels share one Google login)
want = json.loads((ROOT / f"Publishing/Accounts/{acct}.json").read_text()).get("youtube", {}).get("channel_id", "")
ch = json.load(urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                                                             headers={"Authorization": f"Bearer {tok['access_token']}"}), timeout=30)).get("items", [])
got = [(c["id"], c["snippet"]["title"]) for c in ch]
if want and want not in [g[0] for g in got]:
    sys.exit(f"NOT saved: you signed in to {', '.join(f'{t} ({i})' for i, t in got) or 'no channel'}, but {acct} is channel {want}. Run again and pick the right channel.")
key = "YOUTUBE_REFRESH_TOKEN_" + _mr.env_key(acct)
_mr.env_write(key, tok["refresh_token"])            # private .env (git-ignored, owner-only); the value is never printed
if _mr.dotenv().get(key) != tok["refresh_token"]: sys.exit(f"could not save {key} in .env (is .env open in an editor? close it and run again)")
print(f"connected {acct} ({', '.join(t for _, t in got)}): its login is saved in .env as {key}")
