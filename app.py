from flask import Flask, redirect, render_template
import json
import re
from urllib.parse import quote_plus
from urllib.request import Request, urlopen
try:
    import yt_dlp
except Exception:
    yt_dlp = None

app = Flask(__name__)

def charger_films():

    with open("data_films.json", "r", encoding="utf-8") as f:
        films = json.load(f)

    return films


def youtube_search_url(title):
    query = quote_plus(f"{title} bande annonce officielle")
    # sp=EgIQAQ%253D%253D => YouTube filter "Type: Video"
    return f"https://www.youtube.com/results?search_query={query}&sp=EgIQAQ%253D%253D"


def youtube_first_video_url_google_lucky(title):
    query = quote_plus(f"site:youtube.com/watch {title} bande annonce officielle")
    lucky_url = f"https://www.google.com/search?btnI=1&q={query}"
    request = Request(
        lucky_url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
        },
    )
    try:
        with urlopen(request, timeout=8) as response:
            final_url = response.geturl()
        if "youtube.com/watch" in final_url:
            return final_url
    except Exception:
        pass
    return None


def youtube_first_video_id_from_api(query):
    base_request = Request(
        "https://www.youtube.com",
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
            "Cookie": "CONSENT=YES+cb.20220419-17-p0.fr+FX+917",
        },
    )
    with urlopen(base_request, timeout=8) as response:
        home_html = response.read().decode("utf-8", errors="ignore")

    api_key_match = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', home_html)
    client_version_match = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', home_html)
    if not api_key_match or not client_version_match:
        return None

    api_key = api_key_match.group(1)
    client_version = client_version_match.group(1)
    payload = json.dumps(
        {
            "context": {
                "client": {
                    "clientName": "WEB",
                    "clientVersion": client_version,
                    "hl": "fr",
                    "gl": "FR",
                }
            },
            "query": query,
        }
    ).encode("utf-8")

    api_request = Request(
        f"https://www.youtube.com/youtubei/v1/search?key={api_key}",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
            "Cookie": "CONSENT=YES+cb.20220419-17-p0.fr+FX+917",
        },
    )
    with urlopen(api_request, timeout=8) as response:
        response_json = response.read().decode("utf-8", errors="ignore")
    ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', response_json)
    return ids[0] if ids else None


def youtube_first_video_url(title):
    lucky_url = youtube_first_video_url_google_lucky(title)
    if lucky_url:
        return lucky_url

    # Most reliable method: ask yt-dlp for first YouTube result.
    if yt_dlp is not None:
        try:
            with yt_dlp.YoutubeDL(
                {
                    "quiet": True,
                    "skip_download": True,
                    "extract_flat": True,
                    "default_search": "ytsearch1",
                }
            ) as ydl:
                data = ydl.extract_info(f"{title} bande annonce officielle", download=False)
            entries = data.get("entries") if isinstance(data, dict) else None
            first = entries[0] if entries else None
            video_id = first.get("id") if isinstance(first, dict) else None
            if video_id:
                return f"https://www.youtube.com/watch?v={video_id}"
        except Exception:
            pass

    query = f"{title} bande annonce officielle"
    search_url = youtube_search_url(title)
    try:
        video_id = youtube_first_video_id_from_api(query)
        if video_id:
            return f"https://www.youtube.com/watch?v={video_id}"
    except Exception:
        pass

    request = Request(
        search_url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
            "Cookie": "CONSENT=YES+cb.20220419-17-p0.fr+FX+917",
        },
    )
    try:
        with urlopen(request, timeout=8) as response:
            html = response.read().decode("utf-8", errors="ignore")
        # 1) Standard payload pattern
        matches = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if matches:
            return f"https://www.youtube.com/watch?v={matches[0]}"
        # 2) Fallback on classic watch links in markup
        watch_matches = re.findall(r'\/watch\?v=([a-zA-Z0-9_-]{11})', html)
        if watch_matches:
            return f"https://www.youtube.com/watch?v={watch_matches[0]}"
    except Exception:
        pass
    return None


@app.route("/")
def index():

    films = charger_films()

    return render_template("index.html", films=films)


@app.route("/film/<int:id>")
def film_detail(id):

    films = charger_films()
    if id < 0 or id >= len(films):
        return render_template("film.html", film=None, film_id=-1, prev_id=None, next_id=None)
    film = films[id]
    prev_id = id - 1 if id > 0 else None
    next_id = id + 1 if id < len(films) - 1 else None
    return render_template(
        "film.html",
        film=film,
        film_id=id,
        prev_id=prev_id,
        next_id=next_id,
    )


@app.route("/film/<int:id>/trailer")
def film_trailer(id):
    films = charger_films()
    if id < 0 or id >= len(films):
        return redirect("/")
    title = films[id].get("titre", "")
    video_url = youtube_first_video_url(title)
    if video_url:
        return redirect(video_url)
    # If no direct video is found, stay on YouTube (never Google / never app reload loop).
    return redirect(youtube_search_url(title))


if __name__ == "__main__":
    app.run(debug=True)