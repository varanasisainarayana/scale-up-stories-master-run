"""Platform adapters for publishing. Standard library only; the network is injected so tests can use a fake one.

STATUS: written from the official YouTube Data API v3 and Instagram (Meta) content-publishing docs; NOT yet run against a live account.
Treat the first real post as a test (private/unlisted YouTube, a test Instagram account) before any scheduled run.

Every adapter has publish(task, meta, video_path, account, now) -> {"post_id","url"}. Raise NotStarted when nothing reached the platform yet
(safe to retry); raise any other exception once an upload may have started (the runner then refuses to retry blindly and asks the user to check).
"""
from __future__ import annotations

import json, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path


class NotStarted(Exception):
    """Nothing was sent to the platform, so retrying cannot create a duplicate."""


def real_http(method, url, headers=None, data=None, timeout=300):
    """HTTPS request that keeps header names exactly as written. urllib capitalises them ("file_size" -> "File_size"), and Meta's
    resumable-upload host (rupload.facebook.com) then answers 400 ProcessingFailedError. No `Expect: 100-continue` is sent either."""
    import http.client
    u = urllib.parse.urlsplit(url)
    conn = (http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection)(u.netloc, timeout=timeout)
    try:
        conn.putrequest(method, (u.path or "/") + (("?" + u.query) if u.query else ""), skip_accept_encoding=True)
        h = dict(headers or {})
        if data is not None and not any(k.lower() == "content-length" for k in h): h["Content-Length"] = str(len(data))
        for k, v in h.items(): conn.putheader(k, v)
        conn.endheaders(data)
        r = conn.getresponse()
        return r.status, dict(r.getheaders()), r.read()
    finally:
        conn.close()


def _json(body):
    try: return json.loads(body or b"{}")
    except Exception: return {}


class DryRun:
    """Does nothing but say what it would do. The default until the user turns on live publishing."""
    def publish(self, task, meta, video_path, account, now):
        if not Path(video_path).is_file(): raise NotStarted(f"video missing: {video_path}")
        return {"post_id": f"dryrun-{task['task_id']}", "url": f"dry-run://{task['platform']}/{task['task_id']}", "dry_run": True}


class YouTube:
    def __init__(self, secret, http=real_http):
        self.secret, self.http = secret, http

    def _token(self, account):
        k = account["auth"]["keychain"]
        try:
            form = urllib.parse.urlencode({"client_id": self.secret(k["client_id"]), "client_secret": self.secret(k["client_secret"]),
                                           "refresh_token": self.secret(k["refresh_token"]), "grant_type": "refresh_token"}).encode()
        except Exception as e:
            raise NotStarted(f"YouTube secrets missing for {account['account_id']}: {e}")
        st, _, body = self.http("POST", "https://oauth2.googleapis.com/token", {"Content-Type": "application/x-www-form-urlencoded"}, form)
        tok = _json(body).get("access_token")
        if st != 200 or not tok: raise NotStarted(f"Google refused the login ({st}): reconnect the channel")
        return tok

    def publish(self, task, meta, video_path, account, now):
        p = Path(video_path)
        if not p.is_file(): raise NotStarted(f"video missing: {p}")
        tok = self._token(account)
        ps = account.get("platform_settings", {}).get("youtube", {})
        status = {"privacyStatus": meta.get("visibility", ps.get("default_visibility", "public")), "selfDeclaredMadeForKids": bool(ps.get("made_for_kids", False))}
        if task.get("publish_at") and task["publish_at"] > now:      # native scheduling: upload now, YouTube publishes later (must be private until then)
            status["privacyStatus"], status["publishAt"] = "private", task["publish_at"]
        body = {"snippet": {"title": meta["title"][:100], "description": meta.get("description", ""), "categoryId": str(ps.get("category_id", "27")), "tags": meta.get("tags", [])},
                "status": status}
        data = p.read_bytes()
        st, hd, rb = self.http("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                               {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Length": str(len(data)), "X-Upload-Content-Type": "video/mp4"},
                               json.dumps(body).encode())
        loc = next((v for k, v in hd.items() if k.lower() == "location"), None)
        if st != 200 or not loc: raise NotStarted(f"YouTube refused to start the upload ({st}): {rb[:200]!r}")
        st, _, rb = self.http("PUT", loc, {"Content-Length": str(len(data)), "Content-Type": "video/mp4"}, data, timeout=1800)
        j = _json(rb)
        if st not in (200, 201) or "id" not in j: raise RuntimeError(f"YouTube upload did not confirm ({st}): {rb[:200]!r}. Check the channel before retrying.")
        return {"post_id": j["id"], "url": f"https://www.youtube.com/shorts/{j['id']}", "scheduled_for": status.get("publishAt")}


class Instagram:
    def __init__(self, secret, http=real_http, sleep=time.sleep):
        self.secret, self.http, self.sleep = secret, http, sleep

    def publish(self, task, meta, video_path, account, now):
        p = Path(video_path)
        if not p.is_file(): raise NotStarted(f"video missing: {p}")
        a = account["auth"]; ver = a.get("api_version", "v21.0"); uid = a.get("ig_user_id")
        if not uid: raise NotStarted("account file has no ig_user_id")
        try: tok = self.secret(a["keychain"]["access_token"])
        except Exception as e: raise NotStarted(f"Instagram token missing: {e}")
        base = f"https://graph.facebook.com/{ver}"
        q = urllib.parse.urlencode({"media_type": "REELS", "upload_type": "resumable", "caption": meta.get("caption", ""),
                                    "share_to_feed": str(account.get("platform_settings", {}).get("instagram", {}).get("share_to_feed", True)).lower(), "access_token": tok})
        st, _, rb = self.http("POST", f"{base}/{uid}/media?{q}")
        cid = _json(rb).get("id")
        if st != 200 or not cid: raise NotStarted(f"Instagram refused the container ({st}): {rb[:200]!r}")
        data = p.read_bytes()
        st, _, rb = self.http("POST", f"https://rupload.facebook.com/ig-api-upload/{ver}/{cid}", {"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(data))}, data, timeout=1800)
        if st != 200: raise RuntimeError(f"Instagram upload did not confirm ({st}): {rb[:200]!r}. Check the account before retrying.")
        for _ in range(60):
            st, _, rb = self.http("GET", f"{base}/{cid}?fields=status_code,status&access_token={urllib.parse.quote(tok)}")
            code = _json(rb).get("status_code")
            if code == "FINISHED": break
            if code in ("ERROR", "EXPIRED"): raise RuntimeError(f"Instagram processing failed: {_json(rb)}")
            self.sleep(5)
        else:
            raise RuntimeError("Instagram is still processing after 5 minutes; the container is kept, check before retrying")
        st, _, rb = self.http("POST", f"{base}/{uid}/media_publish?" + urllib.parse.urlencode({"creation_id": cid, "access_token": tok}))
        mid = _json(rb).get("id")
        if st != 200 or not mid: raise RuntimeError(f"Instagram publish did not confirm ({st}): {rb[:200]!r}. Check the account before retrying.")
        st, _, rb = self.http("GET", f"{base}/{mid}?fields=permalink&access_token={urllib.parse.quote(tok)}")
        return {"post_id": mid, "url": _json(rb).get("permalink", "")}
