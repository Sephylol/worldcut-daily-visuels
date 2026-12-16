#!/usr/bin/env python3
"""Story Instagram WorldCut Daily (1080x1920) à partir d'un journal.json ou focus.json.

Usage : python3 -I pipeline/story.py <dossier>/journal.json <dossier>/story.png

Contenu : bandeau du format, le hook en gros, la liste des rubriques du jour (ou, pour un Focus,
la rubrique et le hook), puis « LA VIDÉO EST SUR LE PROFIL ». Si le JSON a un champ
"saviez_vous" ({"texte": "...", "source": "..."}), la story devient un « LE SAVIEZ-VOUS ? »
avec ce fait (toujours tiré des sources du post) et sa source.
"""
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R  # noqa: E402

W, H, M = 1080, 1920, R.M


def _hook(d, texte, y0, maxl=5, taille=120):
    texte = texte.upper()
    taille = R._fit(d, texte, "bi", taille, 70, W - 2 * M, maxl)
    f = R.font("bi", taille); lh = int(taille * 1.06)
    return R.para(d, (M, y0), texte, f, R.TXT, W - 2 * M, lh)


def story(b, out):
    im = Image.new("RGB", (W, H), R.BG); d = ImageDraw.Draw(im)
    d.polygon([(W - 360, 0), (W - 200, 0), (W - 620, H), (W - 780, H)], fill=R.DRED)
    R.logo(d, 300, 140, 44)
    sv = b.get("saviez_vous")
    if sv:
        R.tagbox(d, M, 420, "LE SAVIEZ-VOUS ?", 40)
        y = _hook(d, sv["texte"], 560, maxl=8, taille=96)
        d.rectangle([M, y + 30, M + 180, y + 42], fill=R.RED)
        d.text((M, y + 70), "Source : " + sv.get("source", b.get("source", "")), font=R.font("m", 34), fill=R.SUB)
    else:
        R.tagbox(d, M, 420, ("FOCUS · " + b["rubrique"] if b.get("format") == "focus" else b["kicker"]).upper(), 36)
        y = _hook(d, b["hook"], 540, maxl=(5 if b.get("format") == "focus" else 4),
                  taille=(120 if b.get("format") == "focus" else 108))
        y += 50
        if b.get("format") != "focus":
            for it in R.ordonner(list(b["items"])):
                x = R.pill(d, M, y, it["rubrique"].upper(), R.couleur(it["rubrique"]), 26)
                d.text((x + 20, y + 4), it["short"], font=R.font("sb", 36), fill=R.TXT)
                y += 78
    f = R.font("bi", 52); t = "▶ LA VIDÉO EST SUR LE PROFIL"
    tw = d.textlength(t, font=f)
    d.polygon([(M + 8, 1560), (M + tw + 60, 1560), (M + tw + 50, 1650), (M, 1650)], fill=R.RED)
    d.text((M + 28, 1574), t, font=f, fill=R.TXT)
    R.spaced(d, (262, 1760), "THE WORLD. IN SECONDS.", R.font("ebi", 30), R.TXT, 5)
    im.save(out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    story(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
    print("[story]", sys.argv[2])
