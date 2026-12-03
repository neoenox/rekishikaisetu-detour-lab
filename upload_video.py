"""Upload a finished Short with the YouTube Data API (videos.insert).

usage:
  python upload_video.py auth
  python upload_video.py whoami
  python upload_video.py upload moon --title "Why the Moon looks white #Shorts" --dry-run
  python upload_video.py upload moon --title "Why the Moon looks white #Shorts" \
      --schedule "2026-11-30 21:30"
  python upload_video.py schedule jT_c7yoGSgU "2026-12-11 21:30"

OAuth client and token paths come from YOUTUBE_CLIENT_SECRET / YOUTUBE_TOKEN.
The default token is private to this project and gitignored. Uploads are
private unless --publish or --schedule is given. The API channel check
refuses to upload to any channel other than the one in channel.toml.
"""
import argparse
import json
import os
import shutil
import socket
import tempfile
import time
import tomllib
from datetime import datetime, timedelta, timezone
from pathlib import Path

# This machine sometimes reaches YouTube only when IPv6 is tried first.
_original_getaddrinfo = socket.getaddrinfo


def _ipv6_first(*args, **kwargs):
    return sorted(_original_getaddrinfo(*args, **kwargs),
                  key=lambda item: 0 if item[0] == socket.AF_INET6 else 1)


socket.getaddrinfo = _ipv6_first

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out_en"
IDS = OUT / "upload_ids.json"
CLIENT = Path(os.environ.get("YOUTUBE_CLIENT_SECRET", ROOT / "secrets" / "client_secret.json"))
TOKEN = Path(os.environ.get("YOUTUBE_TOKEN", ROOT / "secrets" / "youtube_token.json"))
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.force-ssl"]
CATEGORY_ID = "27"  # Education, SPEC §6
JST = timezone(timedelta(hours=9))
os.environ.setdefault("PYTHONIOENCODING", "utf8")


def load_settings(root=None):
    """Read the upload target and hashtags from the project config."""
    root = ROOT if root is None else root
    with (root / "channel.toml").open("rb") as fh:
        config = tomllib.load(fh)
    try:
        channel_id = config["youtube"]["channel_id"]
    except KeyError as exc:
        raise ValueError("channel.toml needs [youtube] channel_id") from exc
    return channel_id, config.get("hashtags", {}).get("shorts", "")


def description_body(path):
    """Turn a description draft into uploadable text."""
    lines = path.read_text(encoding="utf8").splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    body = "\n".join(lines).strip()
    if "[VIDEO URL]" in body:
        raise ValueError(f"{path} still has a [VIDEO URL] placeholder")
    if len(body) < 20:
        raise ValueError(f"{path} is too short for a description")
    return body + "\n"


def parse_tags(text):
    """Split '#Shorts #CuriousFacts' into YouTube tag values."""
    return [part.lstrip("#") for part in text.replace(",", " ").split() if part.lstrip("#")]


def build_pack(slug, title, tags="", video=None, description=None, out=None):
    """Copy project artifacts into the stable pack directory."""
    out = OUT if out is None else out
    video = Path(video) if video else out / f"{slug}_fv.mp4"
    description = Path(description) if description else out / f"{slug}_description.md"
    if not video.is_file():
        raise FileNotFoundError(f"video not found: {video}")
    if not description.is_file():
        raise FileNotFoundError(f"description not found: {description}")

    body = description_body(description).strip()
    pack_dir = out / "upload_packs" / slug
    pack_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(video, pack_dir / "video.mp4")
    (pack_dir / "title.txt").write_text(title.strip() + "\n", encoding="utf8")
    (pack_dir / "description.txt").write_text(body + "\n", encoding="utf8")
    # SPEC §2: the SRT is an accessibility transcript, never a visible track.
    srt = pack_dir / "subtitles.srt"
    if srt.exists():
        srt.unlink()
    return {
        "slug": slug,
        "dir": pack_dir,
        "video": pack_dir / "video.mp4",
        "title": title.strip(),
        "description": body,
        "tags": parse_tags(tags),
    }


def parse_schedule(when):
    """Convert a JST 'YYYY-MM-DD HH:MM' schedule to an API UTC timestamp."""
    local = datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=JST)
    if local <= datetime.now(JST):
        now = datetime.now(JST).strftime("%Y-%m-%d %H:%M")
        raise ValueError(f"--schedule must be a future JST time (got {when} JST; now {now} JST — check the year)")
    return local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def build_body(pack, publish=False, publish_at=None):
    """Build the snippet/status body for videos.insert."""
    status = {
        "privacyStatus": "public" if publish else "private",
        "selfDeclaredMadeForKids": False,
        "embeddable": True,
        "license": "youtube",
        "containsSyntheticMedia": True,  # SPEC §6: synthetic voice and visuals
    }
    if publish_at:
        if publish:
            raise ValueError("--publish and --schedule cannot be used together")
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at
    return {
        "snippet": {
            "title": pack["title"],
            "description": pack["description"],
            "tags": pack["tags"],
            "categoryId": CATEGORY_ID,
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status,
    }


def validate(pack, publish=False, schedule=None):
    """Check API field limits before a resumable upload starts."""
    if not pack["title"] or len(pack["title"]) > 100:
        raise ValueError("title must be 1-100 characters")
    if len(pack["description"].encode("utf8")) > 5000:
        raise ValueError("description exceeds 5000 bytes")
    if sum(len(tag) for tag in pack["tags"]) > 480:
        raise ValueError("tags exceed 480 characters")
    if "<" in pack["title"] + pack["description"] or ">" in pack["title"] + pack["description"]:
        raise ValueError("title and description cannot contain < or >")
    return parse_schedule(schedule) if schedule else None


def credentials():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    if not TOKEN.is_file():
        raise RuntimeError(f"no OAuth token at {TOKEN}; run: python upload_video.py auth")
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN.write_text(creds.to_json(), encoding="utf8")
    if not creds.valid:
        raise RuntimeError("OAuth token is invalid; run: python upload_video.py auth")
    return creds


def service():
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=credentials())


def assert_channel(yt, channel_id):
    items = yt.channels().list(part="id,snippet", mine=True).execute().get("items", [])
    found = [item["id"] for item in items]
    if channel_id not in found:
        raise RuntimeError(f"authenticated channels {found} do not include {channel_id}; re-run auth")
    return items

def schedule_video(video_id, when, channel_id):
    """Schedule an uploaded private video via videos.update(part='status')."""
    publish_at = parse_schedule(when)
    body = {"id": video_id, "status": {"privacyStatus": "private", "publishAt": publish_at}}
    yt = service()
    assert_channel(yt, channel_id)
    yt.videos().update(part="status", body=body).execute()
    print(json.dumps({"video_id": video_id, "privacy": "private",
                      "publish_at": publish_at}, ensure_ascii=False))
    return publish_at


def cmd_auth(channel_id):
    from google_auth_oauthlib.flow import InstalledAppFlow

    if not CLIENT.is_file():
        raise FileNotFoundError(f"OAuth client file not found: {CLIENT}; set YOUTUBE_CLIENT_SECRET")
    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT), SCOPES)
    creds = flow.run_local_server(
        port=0, prompt="consent",
        authorization_prompt_message="Choose the Google account that owns The Detour Lab and approve",
    )
    TOKEN.parent.mkdir(parents=True, exist_ok=True)
    TOKEN.write_text(creds.to_json(), encoding="utf8")
    try:
        TOKEN.chmod(0o600)
    except OSError:
        pass
    print("token saved:", TOKEN)
    cmd_whoami(channel_id)


def cmd_whoami(channel_id):
    for item in assert_channel(service(), channel_id):
        print(item["id"], item["snippet"]["title"])


def load_ids():
    return json.loads(IDS.read_text(encoding="utf8")) if IDS.is_file() else {}


def save_ids_atomic(ids):
    """Never leave a half-written ledger after an interrupted upload."""
    IDS.parent.mkdir(parents=True, exist_ok=True)
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=IDS.parent,
                                         prefix=IDS.name + ".", suffix=".tmp",
                                         delete=False) as fh:
            temp_name = fh.name
            json.dump(ids, fh, ensure_ascii=False, indent=1)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(temp_name, IDS)
    finally:
        if temp_name is not None:
            Path(temp_name).unlink(missing_ok=True)


def upload_video(pack, channel_id, publish=False, schedule=None, dry_run=False, replace=False):
    """Upload with a resumable videos.insert request and record the video ID."""
    publish_at = validate(pack, publish, schedule)
    body = build_body(pack, publish, publish_at)
    if dry_run:
        print(json.dumps({"video": str(pack["video"]), "body": body}, ensure_ascii=False, indent=1))
        return {"dry_run": True}

    ids = load_ids()
    previous = ids.get(pack["slug"])
    if previous and not replace:
        raise RuntimeError(f"{pack['slug']} already uploaded as {previous['video_id']}; use --replace")

    from googleapiclient.http import MediaFileUpload

    yt = service()
    assert_channel(yt, channel_id)
    media = MediaFileUpload(str(pack["video"]), chunksize=8 * 1024 * 1024, resumable=True)
    request = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    response, failures = None, 0
    while response is None:
        try:
            progress, response = request.next_chunk(num_retries=5)
        except Exception as exc:
            if "quota" in str(exc).lower():
                raise
            failures += 1
            if failures > 30:
                raise
            print(f"  retry {failures}: {type(exc).__name__}", flush=True)
            time.sleep(min(60, 5 * failures))
            continue
        if progress:
            print(f"  upload {int(progress.progress() * 100)}%", flush=True)

    video_id = response["id"]
    entry = {
        "video_id": video_id,
        "title": pack["title"],
        "privacy": response["status"]["privacyStatus"],
        "publish_at": publish_at,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
        "via": "youtube-data-api",
    }
    if previous:
        entry["superseded"] = previous.get("superseded", []) + [previous["video_id"]]
    ids[pack["slug"]] = entry
    save_ids_atomic(ids)
    print(json.dumps({"slug": pack["slug"], "video_id": video_id,
                      "url": f"https://www.youtube.com/shorts/{video_id}",
                      "privacy": entry["privacy"]}, ensure_ascii=False))
    return entry


def main(argv=None):
    ap = argparse.ArgumentParser(description="Upload a Short via the YouTube Data API")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("auth", help="authorize the OAuth client and save a local token")
    sub.add_parser("whoami", help="show authenticated channels and check channel.toml")
    up = sub.add_parser("upload", help="upload a finished Short")
    up.add_argument("slug")
    up.add_argument("--title", required=True)
    up.add_argument("--video", help="default: out_en/<slug>_fv.mp4")
    up.add_argument("--description", help="default: out_en/<slug>_description.md")
    up.add_argument("--publish", action="store_true", help="publish now; default is private")
    up.add_argument("--schedule", help="JST 'YYYY-MM-DD HH:MM'; keeps the video private until then")
    up.add_argument("--replace", action="store_true", help="allow a second upload for this slug")
    up.add_argument("--dry-run", action="store_true", help="print the API body without uploading")
    sc = sub.add_parser("schedule", help="schedule an uploaded private video (JST)")
    sc.add_argument("video_id")
    sc.add_argument("when", help="JST 'YYYY-MM-DD HH:MM'")
    args = ap.parse_args(argv)

    channel_id, tags = load_settings()
    if args.cmd == "auth":
        cmd_auth(channel_id)
        return 0
    if args.cmd == "whoami":
        cmd_whoami(channel_id)
        return 0

    if args.cmd == "schedule":
        schedule_video(args.video_id, args.when, channel_id)
        return 0
    pack = build_pack(args.slug, args.title, tags, args.video, args.description)
    upload_video(pack, channel_id, publish=args.publish, schedule=args.schedule,
                 dry_run=args.dry_run, replace=args.replace)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
