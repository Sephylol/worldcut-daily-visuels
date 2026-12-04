# Autopilote @worldcut_daily

Compte Instagram d'actualité générale en français, publié via Metricool (brand blogId 8562142, fuseau Europe/Paris, plan gratuit).

## Formats
- **brief** (lun-ven, publié 8h00) : carrousel couverture + 4 brèves + slide sources. kicker "Le Brief · 8h", title "4 infos pour bien commencer la journée".
- **recap** (lun-ven, publié 18h00) : l'info marquante du jour. kicker "Le Récap · 18h", title = sujet en quelques mots, 3 items : tags "L'essentiel", "Pour comprendre", "Et maintenant ?".
- **chiffre** (sam-dim, publié 10h00) : kicker "Le chiffre du week-end", title = le chiffre + 3-5 mots, 1 ou 2 items qui l'expliquent.

## Étapes
1. Recherche (Firecrawl) : franceinfo.fr, lemonde.fr, AFP via presse, Reuters, AP… Ne retenir que des faits publiés par au moins un média reconnu, datés des dernières 24 h. Scraper chaque article retenu pour vérifier chiffres, noms, dates. Varier les rubriques (France, monde, économie, science/climat, culture, sport). Pas de rumeur, pas d'opinion. Sujets sensibles : faits officiels seulement, sans détail choquant.
2. Rédiger le JSON (modèle : pipeline/exemple-brief.json). headline ≤ 70 caractères, body ≤ 260 caractères, short ≤ 40 caractères, source = nom du média.
3. Rendu : `python3 -I pipeline/render.py <json> <AAAA-MM-JJ-format>/` depuis la racine du dépôt, puis regarder au moins la couverture et une slide (texte qui déborde = raccourcir et relancer).
4. Commit + push sur main (dossier `<AAAA-MM-JJ-format>/` avec les PNG et le JSON). Vérifier que https://raw.githubusercontent.com/Sephylol/worldcut-daily-visuels/main/<dossier>/01.png répond 200.
5. Légende (modèle : pipeline/exemple-legende.txt) : accroche, liste des infos, "Sources :" avec les liens complets, annonce du prochain rendez-vous, 6-10 hashtags.
6. Metricool `createScheduledPost` : blogId 8562142, providers instagram, instagramData {"type":"POST","isAiGenerated":false}, draft false, autoPublish true, media = URLs raw dans l'ordre, publicationDate à l'heure du format (Europe/Paris). Si l'heure est déjà passée, programmer 10 min plus tard.
7. Avant de programmer, `getScheduledPosts` du jour : ne pas créer de doublon.

## Interdits
- Jamais d'info non vérifiée ni inventée. Si moins de sujets fiables que prévu, en publier moins plutôt qu'inventer.
- Aucune photo de presse ni image protégée : seulement les visuels générés par render.py.
- Ne pas modifier ni supprimer les posts déjà programmés par quelqu'un d'autre.
