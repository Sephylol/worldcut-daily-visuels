# Autopilote @worldcut_daily

Compte Instagram d'actualité générale en français, publié via Metricool (brand blogId 8562142, fuseau Europe/Paris, plan gratuit).

## Formats
- **brief** (lun-ven, publié 8h00) : carrousel couverture + 4 brèves + slide sources. kicker "Le Brief · 8h", title "4 infos pour bien commencer la journée".
- **recap** (lun-ven, publié 18h00) : l'info marquante du jour. kicker "Le Récap · 18h", title = sujet en quelques mots, 3 items : tags "L'essentiel", "Pour comprendre", "Et maintenant ?".
- **chiffre** (sam-dim, publié 10h00) : kicker "Le chiffre du week-end", title = le chiffre + 3-5 mots, 1 ou 2 items qui l'expliquent.

## Étapes
1. Recherche (Firecrawl) : franceinfo.fr, lemonde.fr, AFP via presse, Reuters, AP… Ne retenir que des faits publiés par au moins un média reconnu, datés des dernières 24 h. Scraper chaque article retenu pour vérifier chiffres, noms, dates. Varier les rubriques (France, monde, économie, science/climat, culture, sport). Pas de rumeur, pas d'opinion. Sujets sensibles : faits officiels seulement, sans détail choquant.
2. Rédiger le JSON (modèle : pipeline/exemple-brief.json). Ajouter à chaque item un champ "visual" : 2-4 mots-clés EN ANGLAIS décrivant une image d'illustration générique du thème (ex. "ocean storm waves", "swimming pool race", "stock market screen"). Jamais le nom d'une personne réelle ni un événement précis : c'est une illustration, pas une photo de l'événement. Sujets sensibles (attentat, victimes, deuil, faits divers violents) : pas de champ "visual" (slide classique). headline ≤ 70 caractères, body ≤ 260 caractères, short ≤ 40 caractères, source = nom du média.
3. Rendu : `python3 -I pipeline/render.py <json> <AAAA-MM-JJ-format>/` depuis la racine du dépôt, puis regarder au moins la couverture et une slide (texte qui déborde = raccourcir et relancer).
4. Commit + push sur main (dossier `<AAAA-MM-JJ-format>/` avec les PNG et le JSON). Vérifier que https://raw.githubusercontent.com/Sephylol/worldcut-daily-visuels/main/<dossier>/01.png répond 200.
5. Légende (modèle : pipeline/exemple-legende.txt) : accroche, liste des infos, "Sources :" avec les liens complets, annonce du prochain rendez-vous, 6-10 hashtags.
6. Metricool `createScheduledPost` : blogId 8562142, providers instagram, instagramData {"type":"POST","isAiGenerated":false}, draft false, autoPublish true, media = URLs raw dans l'ordre, publicationDate à l'heure du format (Europe/Paris). Si l'heure est déjà passée, programmer 10 min plus tard.
7. Version vidéo avec musique (TikTok + YouTube Shorts) : copier le JSON en `<dossier>/brief.json`, puis `python3 -I pipeline/reel.py <dossier> <dossier>/reel.mp4 <seed>` (il illustre les brèves avec des photos libres de droits : Pexels si une clé est configurée, sinon Wikimedia Commons, crédit et licence affichés à l'écran ; si aucune image n'est trouvée, la brève reste en slide classique : ce n'est pas bloquant). Regarder une image extraite de la vidéo (ffmpeg -ss <milieu de la brève>) pour vérifier que l'illustration colle au sujet et ne montre rien de choquant ni de trompeur ; sinon changer les mots-clés visual et relancer. (seed = numéro du jour dans l'année, pour varier la musique, piste originale générée par pipeline/music.py, libre de droits). Commit + push du mp4, vérifier l'URL raw (200). Puis un 2e `createScheduledPost` à la même heure : providers [{"network":"tiktok"},{"network":"youtube"}], media = URL raw du mp4, text = légende courte (accroche + "Sources : <médias>" + 3-5 hashtags, ≤ 300 caractères, pas de longs liens), tiktokData {"privacyOption":"PUBLIC_TO_EVERYONE","title":"<titre court>","autoAddMusic":false,"isAigc":false}, youtubeData {"title":"<titre ≤ 90 car.> #shorts","type":"short","privacy":"public","tags":["actualité","info","news"],"category":"NEWS_POLITICS","madeForKids":false,"isAiGeneratedContent":false}.
8. Instagram reste en carrousel sans musique (décision de Yohann, 4/12/2026).
9. Avant de programmer, `getScheduledPosts` du jour : ne pas créer de doublon (ni Instagram, ni TikTok/YouTube).
10. **Format chiffre (week-end) : validation de Yohann avant publication** (demande du 5/12/2026). Aux étapes 6 et 7, créer les deux posts en brouillon (`draft: true`, publicationDate 10h00 Europe/Paris). Copier slides PNG, reel.mp4 et legende.txt dans /mnt/project-files/instagram-actu/posts/<dossier>/, puis poster dans le fil du run un aperçu : le chiffre, la source, la légende, avec les PNG et le mp4 en pièces jointes, et demander « Je publie ? ». Attendre sa réponse :
   - OK → `updateScheduledPost` des deux brouillons avec `draft: false` (10h00 si l'heure n'est pas passée, sinon 10 min après la validation), puis vérifier avec `getScheduledPosts` qu'ils ne sont plus en brouillon.
   - Corrections → les appliquer (rendu, push, brouillons mis à jour) et renvoyer l'aperçu.
   - Pas de réponse → rien ne part : le brouillon reste en brouillon.
   Le brief et le récap de semaine restent publiés sans validation.

## Interdits
- Jamais d'info non vérifiée ni inventée. Si moins de sujets fiables que prévu, en publier moins plutôt qu'inventer.
- Aucune photo de presse ni image protégée : seulement les visuels générés par render.py.
- Ne pas modifier ni supprimer les posts déjà programmés par quelqu'un d'autre.
