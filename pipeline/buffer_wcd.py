#!/usr/bin/env python3
"""Publication WorldCut Daily via l'API Buffer (compte Buffer WorldCut Daily).

Le connecteur Buffer de Claude est relié à un autre compte (Retiens Ce Nom) :
pour WorldCut Daily on passe par l'API publique de Buffer avec une clé
personnelle du compte WorldCut Daily.

Clé : secret réseau de l'environnement cloud (en-tête Authorization ajouté
automatiquement sur api.buffer.com et uploads.buffer.com), ou variable
d'environnement BUFFER_WCD_KEY. Jamais dans le dépôt.

Commandes :
  python3 -I pipeline/buffer_wcd.py chaines
  python3 -I pipeline/buffer_wcd.py posts 2026-12-14
  python3 -I pipeline/buffer_wcd.py envoyer <url publique> <nom.mp4>
  python3 -I pipeline/buffer_wcd.py video <dossier> <AAAA-MM-JJTHH:MM> "<hook>" [--maintenant] [--essai]
      <dossier> doit contenir reel.mp4 (déjà poussé sur main) et legende.txt.
      Crée un post par chaîne WorldCut Daily (Instagram reel, TikTok, YouTube short).
      --essai : tout vérifier et envoyer la vidéo, mais ne créer aucun post.
      --sans-youtube : pas de post YouTube (Buffer gratuit = 1 Short par jour, réservé au Focus en semaine).
  python3 -I pipeline/buffer_wcd.py carrousel <dossier> <AAAA-MM-JJTHH:MM> [--essai]
      <dossier> doit contenir 01.png, 02.png… (déjà poussés sur main) et legende.txt.
      Crée UN post carrousel sur la chaîne Instagram WorldCut Daily (2 à 10 slides).
      BLOQUÉ depuis le 18/12/2026 (carrousels supprimés par Yohann) : --force requis.
  python3 -I pipeline/buffer_wcd.py story <dossier> <AAAA-MM-JJTHH:MM> [--essai]
      <dossier> doit contenir story.png (pipeline/story.py, déjà poussée sur main).
      Crée UNE story Instagram (publication automatique, sans sticker).
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

API = "https://api.buffer.com"
UPLOAD_URL = "https://uploads.buffer.com/uploads/url"
RAW = "https://raw.githubusercontent.com/Sephylol/worldcut-daily-visuels/main/"
PARIS = ZoneInfo("Europe/Paris")
INTERDITS = ("retiens", "vyral", "momentum")


def _headers():
    h = {"Content-Type": "application/json", "User-Agent": "worldcut-daily-pipeline"}
    cle = os.environ.get("BUFFER_WCD_KEY")
    if cle:
        h["Authorization"] = "Bearer " + cle
    return h


def _post(url, body, extra=None, timeout=90):
    h = _headers()
    h.update(extra or {})
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        texte = e.read().decode(errors="replace")[:500]
        sys.exit(f"[buffer] HTTP {e.code} sur {url} : {texte}")


def gql(query, variables=None):
    _, data = _post(API, {"query": query, "variables": variables or {}})
    if data.get("errors"):
        sys.exit("[buffer] erreur GraphQL : " + json.dumps(data["errors"], ensure_ascii=False)[:800])
    return data["data"]


def organisation():
    orgs = gql("query { account { organizations { id name } } }")["account"]["organizations"]
    if len(orgs) != 1:
        print("[buffer] organisations :", orgs, file=sys.stderr)
    return orgs[0]["id"]


def chaines(org):
    q = """query($input: ChannelsInput!) { channels(input: $input) {
        id name displayName service isQueuePaused isDisconnected } }"""
    res = gql(q, {"input": {"organizationId": org}})["channels"]
    wcd = {}
    for c in res:
        nom = f"{c.get('name','')} {c.get('displayName','')}".lower()
        if any(m in nom for m in INTERDITS) or "worldcut" not in nom.replace(" ", "").replace("_", ""):
            continue
        if c.get("isDisconnected"):
            print(f"[buffer] chaîne {c['service']} déconnectée : {c['name']}", file=sys.stderr)
            continue
        wcd[c["service"]] = c
    return res, wcd


def envoyer(org, url, nom):
    statut, asset = _post(UPLOAD_URL, {"url": url, "metadata": {"name": nom, "organizationId": org}},
                          {"Prefer": "wait=55"}, timeout=120)
    attente = 5
    while asset.get("status") == "processing":
        time.sleep(attente)
        attente = min(attente * 2, 60)
        q = """query($input: AssetsInput!) { assets(input: $input) {
            edges { node { id status type } } } }"""
        edges = gql(q, {"input": {"organizationId": org, "ids": [asset["id"]]}})["assets"]["edges"]
        asset = edges[0]["node"] if edges else {"id": asset["id"], "status": "failed"}
    if asset.get("status") != "ready":
        sys.exit(f"[buffer] envoi refusé : {asset}")
    return asset["id"]


def posts_du_jour(org, jour, ids_chaines):
    debut = datetime.fromisoformat(jour).replace(tzinfo=PARIS)
    fin = debut + timedelta(days=1) - timedelta(seconds=1)
    q = """query($input: PostsInput!) { posts(input: $input, first: 100) {
        edges { node { id status dueAt channelId text } } } }"""
    inp = {"organizationId": org,
           "filter": {"channelIds": ids_chaines,
                      "dueAt": {"start": debut.isoformat(), "end": fin.isoformat()}},
           "sort": [{"field": "dueAt", "direction": "asc"}]}
    return [e["node"] for e in gql(q, {"input": inp})["posts"]["edges"]]


def creer_post(inp):
    q = """mutation($input: CreatePostInput!) { createPost(input: $input) {
        ... on PostActionSuccess { post { id status dueAt channelId } }
        ... on MutationError { message } } }"""
    return gql(q, {"input": inp})["createPost"]


def video(dossier, quand, hook, maintenant=False, essai=False, sans_youtube=False):
    dossier = dossier.rstrip("/")
    nom_dossier = os.path.basename(dossier)
    legende = open(os.path.join(dossier, "legende.txt"), encoding="utf-8").read().strip()
    org = organisation()
    _, wcd = chaines(org)
    manquantes = [s for s in ("instagram", "tiktok", "youtube") if s not in wcd]
    if manquantes:
        print("[buffer] chaînes WorldCut Daily absentes :", ", ".join(manquantes))
    if not wcd:
        sys.exit("[buffer] aucune chaîne WorldCut Daily : rien publié")
    due = datetime.fromisoformat(quand).replace(tzinfo=PARIS)
    if not maintenant and due <= datetime.now(PARIS) + timedelta(minutes=2):
        due = datetime.now(PARIS).replace(second=0, microsecond=0) + timedelta(minutes=10)
        print("[buffer] heure passée : programmé à", due.strftime("%H:%M"))
    deja = posts_du_jour(org, due.date().isoformat(), [c["id"] for c in wcd.values()])
    asset = envoyer(org, RAW + nom_dossier + "/reel.mp4", nom_dossier + ".mp4")
    print("[buffer] vidéo prête, asset", asset)
    titre_yt = (hook[:88] + " #shorts") if len(hook) <= 88 else (hook[:85].rstrip() + "… #shorts")
    meta = {
        "instagram": {"instagram": {"type": "reel", "shouldShareToFeed": True}},
        "tiktok": {"tiktok": {"title": hook}},
        "youtube": {"youtube": {"type": "short", "title": titre_yt, "categoryId": "25",
                                "privacy": "public", "madeForKids": False}},
    }
    if sans_youtube:
        meta.pop("youtube")
        print("[buffer] youtube laissé libre (--sans-youtube) : créneau YouTube du jour réservé à une autre vidéo")
    resultats = {}
    for service, c in wcd.items():
        if service not in meta:
            continue
        doublon = [p for p in deja if p["channelId"] == c["id"] and p.get("dueAt")
                   and abs(datetime.fromisoformat(p["dueAt"].replace("Z", "+00:00")) - due) < timedelta(minutes=20)]
        if doublon:
            print(f"[buffer] {service} : déjà un post à cette heure ({doublon[0]['id']}), ignoré")
            continue
        inp = {"channelId": c["id"], "text": legende, "schedulingType": "automatic",
               "assets": [{"video": {"id": asset}}], "metadata": meta[service]}
        if maintenant:
            inp["mode"] = "shareNow"
        else:
            inp["mode"] = "customScheduled"
            inp["dueAt"] = due.isoformat()
        if essai:
            print(f"[buffer] essai, pas de post : {service} -> {c['name']} à {due:%d/%m %H:%M}")
            continue
        r = creer_post(inp)
        if "message" in r:
            print(f"[buffer] {service} : refus ({r['message']}), nouvel essai")
            time.sleep(5)
            r = creer_post(inp)
        resultats[service] = r
        print(f"[buffer] {service} :", json.dumps(r, ensure_ascii=False))
    return resultats


def carrousel(dossier, quand, essai=False):
    if "--force" not in sys.argv:
        sys.exit("[buffer] carrousels Instagram supprimés par Yohann le 18/12/2026 : rien publié "
                 "(seule la vidéo récap part). --force pour passer outre, seulement sur sa demande explicite.")
    dossier = dossier.rstrip("/")
    nom_dossier = os.path.basename(dossier)
    legende = open(os.path.join(dossier, "legende.txt"), encoding="utf-8").read().strip()
    slides = sorted(f for f in os.listdir(dossier)
                    if len(f) == 6 and f[:2].isdigit() and f.endswith(".png"))
    if not 2 <= len(slides) <= 10:
        sys.exit(f"[buffer] carrousel : {len(slides)} slides dans {dossier} (2 à 10 attendues)")
    org = organisation()
    _, wcd = chaines(org)
    ig = wcd.get("instagram")
    if not ig:
        sys.exit("[buffer] chaîne Instagram WorldCut Daily absente : carrousel non publié")
    due = datetime.fromisoformat(quand).replace(tzinfo=PARIS)
    if due <= datetime.now(PARIS) + timedelta(minutes=2):
        due = datetime.now(PARIS).replace(second=0, microsecond=0) + timedelta(minutes=10)
        print("[buffer] heure passée : programmé à", due.strftime("%H:%M"))
    deja = [p for p in posts_du_jour(org, due.date().isoformat(), [ig["id"]]) if p.get("dueAt")
            and abs(datetime.fromisoformat(p["dueAt"].replace("Z", "+00:00")) - due) < timedelta(minutes=20)]
    if deja:
        print(f"[buffer] instagram : déjà un post à cette heure ({deja[0]['id']}), carrousel ignoré")
        return None
    assets = []
    for i, f in enumerate(slides, 1):
        aid = envoyer(org, RAW + nom_dossier + "/" + f, f"{nom_dossier}-{f}")
        assets.append({"image": {"id": aid, "metadata": {
            "altText": f"WorldCut Daily, slide {i} sur {len(slides)}"}}})
    print(f"[buffer] {len(assets)} slides prêtes")
    inp = {"channelId": ig["id"], "text": legende, "schedulingType": "automatic",
           "mode": "customScheduled", "dueAt": due.isoformat(), "assets": assets,
           "metadata": {"instagram": {"type": "post", "shouldShareToFeed": True}}}
    if essai:
        print(f"[buffer] essai, pas de post : carrousel instagram -> {ig['name']} à {due:%d/%m %H:%M}")
        return None
    r = creer_post(inp)
    if "message" in r:
        print(f"[buffer] carrousel : refus ({r['message']}), nouvel essai")
        time.sleep(5)
        r = creer_post(inp)
    print("[buffer] carrousel instagram :", json.dumps(r, ensure_ascii=False))
    return r


def story(dossier, quand, essai=False):
    """Story Instagram (une image 1080x1920, story.png poussée sur main) : publication automatique par Buffer."""
    dossier = dossier.rstrip("/")
    nom_dossier = os.path.basename(dossier)
    if not os.path.exists(os.path.join(dossier, "story.png")):
        sys.exit(f"[buffer] story : {dossier}/story.png absent (python3 -I pipeline/story.py <json> <dossier>/story.png)")
    org = organisation()
    _, wcd = chaines(org)
    ig = wcd.get("instagram")
    if not ig:
        sys.exit("[buffer] chaîne Instagram WorldCut Daily absente : story non publiée")
    due = datetime.fromisoformat(quand).replace(tzinfo=PARIS)
    if due <= datetime.now(PARIS) + timedelta(minutes=2):
        due = datetime.now(PARIS).replace(second=0, microsecond=0) + timedelta(minutes=10)
        print("[buffer] heure passée : programmé à", due.strftime("%H:%M"))
    aid = envoyer(org, RAW + nom_dossier + "/story.png", f"{nom_dossier}-story.png")
    inp = {"channelId": ig["id"], "text": "", "schedulingType": "automatic",
           "mode": "customScheduled", "dueAt": due.isoformat(),
           "assets": [{"image": {"id": aid, "metadata": {"altText": "Story WorldCut Daily"}}}],
           "metadata": {"instagram": {"type": "story", "shouldShareToFeed": False}}}
    if essai:
        print(f"[buffer] essai, pas de post : story instagram -> {ig['name']} à {due:%d/%m %H:%M}")
        return None
    r = creer_post(inp)
    if "message" in r:
        print(f"[buffer] story : refus ({r['message']}), nouvel essai")
        time.sleep(5)
        r = creer_post(inp)
    print("[buffer] story instagram :", json.dumps(r, ensure_ascii=False))
    return r


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd = argv[1]
    if cmd == "chaines":
        org = organisation()
        tout, wcd = chaines(org)
        print("organisation", org)
        for c in tout:
            marque = "WCD" if c in wcd.values() else "   "
            print(marque, c["service"], c["id"], c["name"], "(déconnectée)" if c.get("isDisconnected") else "")
    elif cmd == "posts":
        org = organisation()
        _, wcd = chaines(org)
        for p in posts_du_jour(org, argv[2], [c["id"] for c in wcd.values()]):
            print(p["dueAt"], p["status"], p["channelId"], p["id"], (p.get("text") or "")[:60].replace("\n", " "))
    elif cmd == "envoyer":
        print(envoyer(organisation(), argv[2], argv[3]))
    elif cmd == "video":
        video(argv[2], argv[3], argv[4], "--maintenant" in argv, "--essai" in argv, "--sans-youtube" in argv)
    elif cmd == "carrousel":
        carrousel(argv[2], argv[3], "--essai" in argv)
    elif cmd == "story":
        story(argv[2], argv[3], "--essai" in argv)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
