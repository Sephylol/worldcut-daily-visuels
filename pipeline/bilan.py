#!/usr/bin/env python3
"""Bilan des performances WorldCut Daily à partir de l'API Buffer (compte WorldCut Daily).

Buffer remonte les statistiques de TOUS les posts des 3 chaînes (même ceux publiés
avant le passage à Buffer, par Metricool ou Indiepost).

Usage :
  python3 -I pipeline/bilan.py [jours=7] [--json]
      jours : nombre de jours à analyser (posts publiés entre J-jours et J-1, heure de Paris ;
              les posts de moins de 24 h n'ont pas encore leurs vues et sont exclus).
Sortie : tableau Markdown (à coller dans bilans/<date>.md) ou JSON brut avec --json.
"""
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import buffer_wcd as b  # noqa: E402

METRIQUES = ("views", "reach", "likes", "comments", "shares", "saves", "follows")


def posts_envoyes(org, ids, debut, fin):
    q = """query($input: PostsInput!, $after: String) { posts(input: $input, first: 100, after: $after) {
        edges { node { id dueAt sentAt channelService text externalLink
                       assets { type }
                       metrics { type value } } }
        pageInfo { hasNextPage endCursor } } }"""
    inp = {"organizationId": org,
           "filter": {"channelIds": ids, "status": ["sent"],
                      "dueAt": {"start": debut.isoformat(), "end": fin.isoformat()}},
           "sort": [{"field": "dueAt", "direction": "asc"}]}
    res, apres = [], None
    for _ in range(20):
        d = b.gql(q, {"input": inp, "after": apres})["posts"]
        res += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        apres = d["pageInfo"]["endCursor"]
    return res


def format_du_post(p):
    t = (p.get("text") or "").lower()
    types = {a.get("type") for a in (p.get("assets") or [])}
    if p["channelService"] == "instagram" and "video" not in types and len(p.get("assets") or []) > 1:
        return "carrousel"
    if t.startswith("focus") or "focus ·" in t[:80]:
        return "focus"
    if "l'hebdo" in t[:300]:
        return "hebdo"
    if "journal" in t[:300] or "🟠 société" in t:
        return "journal"
    return "flash/alerte"


def creneau(h):
    return "matin (6-11h)" if h < 11 else "midi (11-14h)" if h < 14 else "après-midi (14-18h)" if h < 18 else "soir (18h+)"


def analyser(jours=7):
    org = b.organisation()
    _, wcd = b.chaines(org)
    maintenant = datetime.now(b.PARIS)
    fin = maintenant - timedelta(hours=24)
    debut = (maintenant - timedelta(days=jours)).replace(hour=0, minute=0, second=0, microsecond=0)
    lignes = []
    for p in posts_envoyes(org, [c["id"] for c in wcd.values()], debut, fin):
        m = {x["type"]: x["value"] for x in (p.get("metrics") or [])}
        quand = datetime.fromisoformat((p.get("sentAt") or p["dueAt"]).replace("Z", "+00:00")).astimezone(b.PARIS)
        lignes.append({"id": p["id"], "reseau": p["channelService"], "format": format_du_post(p),
                       "quand": quand.strftime("%Y-%m-%d %H:%M"), "creneau": creneau(quand.hour),
                       "titre": (p.get("text") or "").split("\n")[0][:70], "lien": p.get("externalLink"),
                       **{k: m.get(k) or 0 for k in METRIQUES}})
    return {"debut": debut.strftime("%Y-%m-%d"), "fin": fin.strftime("%Y-%m-%d %H:%M"), "posts": lignes}


def moyenne(groupe, cle):
    v = [g[cle] for g in groupe]
    return round(sum(v) / len(v)) if v else 0


def tableau(titre, lignes, cle_groupe):
    groupes = defaultdict(list)
    for l in lignes:
        groupes[cle_groupe(l)].append(l)
    out = [f"### {titre}", "", "| Groupe | Posts | Vues moy. | Partages | Commentaires | Enreg. |", "|---|---|---|---|---|---|"]
    for k, g in sorted(groupes.items(), key=lambda kv: -moyenne(kv[1], "views")):
        out.append(f"| {k} | {len(g)} | {moyenne(g, 'views')} | {sum(x['shares'] for x in g)} | "
                   f"{sum(x['comments'] for x in g)} | {sum(x['saves'] for x in g)} |")
    return "\n".join(out) + "\n"


def markdown(d):
    L = d["posts"]
    out = [f"# Bilan WorldCut Daily du {d['debut']} au {d['fin']}", "",
           f"{len(L)} posts publiés analysés (statistiques Buffer, posts de plus de 24 h).", ""]
    out.append(tableau("Par réseau", L, lambda l: l["reseau"]))
    for r in ("youtube", "tiktok", "instagram"):
        sous = [l for l in L if l["reseau"] == r]
        if sous:
            out.append(tableau(f"{r} : par format", sous, lambda l: l["format"]))
            out.append(tableau(f"{r} : par créneau", sous, lambda l: l["creneau"]))
    video = [l for l in L if l["format"] != "carrousel"]
    out += ["### Top 5 (vues, tous réseaux)", ""]
    for l in sorted(video, key=lambda x: -x["views"])[:5]:
        out.append(f"- {l['views']} vues · {l['reseau']} · {l['quand']} · {l['titre']} ({l['shares']} partages)")
    out += ["", "### Flop 5", ""]
    for l in sorted(video, key=lambda x: x["views"])[:5]:
        out.append(f"- {l['views']} vues · {l['reseau']} · {l['quand']} · {l['titre']}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    data = analyser(int(args[0]) if args else 7)
    print(json.dumps(data, ensure_ascii=False, indent=1) if "--json" in sys.argv else markdown(data))
