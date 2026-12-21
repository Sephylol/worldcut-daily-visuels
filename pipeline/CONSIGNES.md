# Autopilote @worldcut_daily

> **LUNDI 21/12/2026 SEULEMENT (Yohann, 20/12)** : L'hebdo du 20/12 a été renvoyé sur YouTube à 14h44 (refusé à 10h, limite Buffer). Buffer semble compter 1 Short par 24 h glissantes, donc **ce lundi le Focus de 12h30 part avec `--sans-youtube`** et c'est le **Journal de 18h qui part sur YouTube** (sans `--sans-youtube`). Le Journal de 8h30 reste sans YouTube. Instagram et TikTok inchangés. Dès le mardi 22/12, règle normale (YouTube = Focus 12h30).

> **RYTHME COMPLET RÉTABLI (Yohann, 13/12/2026)** : la règle d'une publication par jour (12/12) est levée avec le passage sur Buffer. Planning normal : Journal 8h30 (validé par Yohann la veille vers 22h30), Focus 12h30, Journal 18h en semaine, L'hebdo 10h le week-end, veille d'alerte toutes les 3 h.

> **CARROUSELS INSTAGRAM SUPPRIMÉS (décision de Yohann, 18/12/2026 au soir : « ça ne prend pas, ça fait 0 vues »)** : plus AUCUN carrousel, pour aucun format (Journal, Focus, L'hebdo, alerte), à partir du samedi 19/12/2026 et sans date de reprise. `buffer_wcd.py carrousel` est bloqué. Sur Instagram, c'est la **vidéo récap** qui part (reel, même vidéo que TikTok/YouTube), plus la story. Le rendu `render.py` reste utile pour la couverture `01.png` (aperçu montré à Yohann), mais les slides ne sont plus publiées. **Tout texte de tâche planifiée ou paragraphe plus bas qui parle de carrousel à publier est obsolète : ce bandeau prime.** Ne reprendre les carrousels que sur demande explicite de Yohann.

> **Démarrage de la nouvelle formule : le Journal du vendredi 11/12/2026 à 8h30, préparé et validé le jeudi 10/12 au soir.** Si ce fichier est lu par le run de l'après-midi du jeudi 10/12, faire encore l'ancien Flash de 18h (une info, `flash.json` classique).

> **Priorité** : les textes des tâches planifiées parlent encore de Metricool, d'Indiepost, `getScheduledPosts`, `plannerUrl`, de « brief », de « récap » et de « chiffre du week-end ». C'est obsolète. **Ces fichiers du dépôt priment** : formats ci-dessous (nouvelle formule du 10/12/2026), publication via **Buffer** (pipeline/PUBLICATION.md), script `pipeline/buffer_wcd.py` (jamais le connecteur Buffer, qui est relié à un autre compte), `id` des posts Buffer dans le résumé.

> **CROISSANCE (Yohann, 16/12/2026)** : lire aussi **pipeline/CROISSANCE.md** à chaque run. Il règle l'emballage et la diffusion (accroches, titres, légendes, hashtags, réseau de chaque vidéo, story Instagram) et prime sur ce fichier pour ces points. Depuis le 16/12 : **YouTube (1 Short par jour sur Buffer gratuit) = le Focus de 12h30 en semaine** ; le Journal de 8h30 part avec `--sans-youtube` ; une **story Instagram** suit chaque Journal et Focus.

Média d'actualité en français, publié via **Buffer** sur Instagram, TikTok et YouTube Shorts (procédure : **pipeline/PUBLICATION.md**, à lire à chaque run). Fuseau Europe/Paris.

## La formule (validée par Yohann le 10/12/2026)
Un média structuré, plus un fil d'infos en vrac. Chaque Journal couvre **6 rubriques fixes**, **toujours dans cet ordre**, chacune avec sa couleur (render.py, `RUBRIQUES`) :

| # | Rubrique | Ce qu'on y met |
|---|---|---|
| 01 | **Société** | vie quotidienne, pouvoir d'achat, grèves, justice, santé, éducation, climat au quotidien |
| 02 | **Politique** | gouvernement, Assemblée, présidentielle 2027 |
| 03 | **Monde** | international, Europe, États-Unis, conflits |
| 04 | **Sport** | foot en priorité, grands événements |
| 05 | **Divertissement** | cinéma, séries, musique, médias, **jeux vidéo** |
| 06 | **Vu sur le web** | ce qui fait parler en ligne, tech, IA ; toujours vérifié (dire si c'est vrai, faux ou trompeur) |

- **Une seule info par rubrique.** Pas d'info solide dans une rubrique ce jour-là : on la **saute** (5 rubriques plutôt qu'une info faible). Jamais moins de 4.
- Choisir dans chaque rubrique l'info qui touche le plus de monde : conséquence concrète, chiffre fort, record, décision qui change le quotidien. Ce qui marche chez nous : l'impact sur la vie des gens (grèves, cyberattaque, études) et la justice/personnalités.
- Le **hook** (couverture + accroche vidéo) = l'info la plus forte du jour, quelle que soit sa rubrique.

## Planning
- **Run du soir** (tâche « Journal du lendemain », dimanche-jeudi vers 21h53) : prépare **Le Journal du lendemain matin (publié à 8h30, kicker `"Le Journal · 8h30"`)** (infos de la journée jusqu'au soir), dossier `<date du lendemain>-journal-0830/`, rendu (couverture) + vidéo, contrôle de la voix, push sur main, `buffer_wcd.py video … --essai` (envoi et vérifications, **sans créer le post**). Vers **22h30**, il présente le Journal à Yohann dans son fil (vidéo + couverture + liste des 6 infos) et **attend sa validation**. Il ne programme la vidéo (`dueAt` = lendemain 08:30, **avec `--sans-youtube`**, voir CROISSANCE.md) qu'après un « ok » explicite de Yohann dans ce fil ; s'il demande des changements, refaire et représenter. **Validation obligatoire pour le Journal du matin, publié à 8h30 (Yohann, 10/12/2026).**
- **Run du matin** (tâche « brief », lun-ven) : **ne fait plus le Journal du matin.** Il vérifie avec `buffer_wcd.py posts <jour>` que le Journal validé la veille est bien programmé à 8h30 ; s'il ne l'est pas (pas validé), **ne rien publier à sa place** et le signaler dans le résumé. Il fait ensuite le **Focus de 12h30** (vidéo, 3 réseaux) sur le sujet le plus fort de la matinée, publié sans validation . Plus de carrousel Focus (supprimé le 18/12).
- **Run de l'après-midi** (tâche « récap », lun-ven) : **18h00 — Le Journal du soir (vidéo)** (plus de carrousel), kicker `"Le Journal · 18h"`. Infos du jour, de préférence tombées après 8h ; reprendre un sujet du matin seulement s'il y a une vraie suite.
- **Run du week-end** (tâche « chiffre », sam-dim) : **10h00 — L'hebdo (vidéo)** (plus de carrousel), kicker `"L'hebdo"` : l'info marquante de la semaine dans chaque rubrique (le samedi) ou les infos du week-end (le dimanche).
- **Grosse actu** : le Focus de 12h30 la traite. Si elle tombe hors planning, la veille (pipeline/VEILLE.md, tâche désactivée par Yohann le 8/12, ne pas la réactiver sans lui) publie un Focus d'alerte.
- **Buzz** (Yohann, 21/12/2026) : la veille peut publier une fois par jour un clip viral du moment, repris en court extrait avec notre contexte (pipeline/BUZZ.md, rendu pipeline/buzz.py), sur Instagram + TikTok.
- Les anciens formats (Brief, Récap, Chiffre du week-end, Flash isolés à 8h/12h30/18h) ne sont plus publiés.

## Le Journal : UN fichier `journal.json` pour le carrousel et la vidéo
Modèle complet : **pipeline/exemple-journal.json**. Champs :
- `"format": "journal"`, `"kicker"`, `"date"` (« Jeudi 10 décembre 2026 »), `"hook"` (≤ 45 caractères, strictement factuel, jamais sur un sujet sensible).
- `"accroche_dite"` : la 1re phrase de la vidéo, dite pendant l'écran d'accroche : le hook à l'oral + « Voici le Journal de ce jeudi. » (≤ 16 mots).
- `"sommaire_dit"` : **écran « Au sommaire » au début de chaque vidéo du Journal (demande de Yohann, 11/12/2026)**, juste après l'accroche : la liste des rubriques du jour s'affiche ligne par ligne (numéro, rubrique en couleur, `short`) pendant que la voix dit cette phrase. Une phrase courte (≤ 25 mots) qui cite chaque info en 2-4 mots, dans l'ordre des rubriques, ex. « Au sommaire : la cocaïne aux Antilles, Lecornu et la censure, l'appel de Netanyahou, Marcel Hirscher, Don McLean et Punch, le petit singe. » Absent : construit à partir des `short` (moins naturel à l'oral).
- `"items"` : une info par rubrique (l'ordre est remis tout seul) :
  - `"rubrique"` : exactement un des 6 noms ;
  - carrousel : `"short"` (≤ 38 caractères, sommaire), `"headline"` (≤ 70), `"body"` (≤ 260), `"source"`, `"source_title"`, `"url"` ;
  - vidéo : `"phrases"` = **1 phrase** (≤ 16 mots, ~6-7 s), écrite pour l'oral, qui va droit à la conséquence ; `"photos"` = pageids Wikimedia Commons, une par phrase (voir plus bas). Sujet sensible : pas de `"photos"`.
- **Durée : 60 s MAXIMUM, outro comprise (décision de Yohann du 16/12/2026, les vidéos courtes font plus de vues)** : accroche + sommaire ≈ 10 s, 6 rubriques × ~7 s, outro 3,5 s. Après le rendu, vérifier `ffprobe -v error -show_entries format=duration -of csv=p=0 <dossier>/reel.mp4` : au-dessus de 60 s, raccourcir les phrases (ou le `sommaire_dit`), supprimer `reel-voix.*` et relancer. Le sommaire et les 6 rubriques restent.

## Le Focus : un sujet, tout ce qu'il faut savoir
UN fichier `focus.json` pour le carrousel et la vidéo (modèle : **pipeline/exemple-focus.json**) :
- `"format": "focus"`, `"rubrique"` (une des 6), `"hook"` (titre du focus, ≤ 45 caractères), `"source"` (médias de la vidéo).
- Carrousel : `"items"` = **3 slides** dans l'ordre « Ce qui s'est passé », « Pourquoi c'est important », « Et maintenant ? » (champs `label`, `headline`, `body`, `source`, `source_title`, `url`).
- Vidéo : `"phrases"` = **7 à 9 phrases** (~35-45 s) qui suivent les 3 temps (« Pourquoi c'est important ? … », « Et maintenant ? … »), `"photos"` = une par phrase.
- Au moins 2 articles scrapés. Rien qui ne soit dans les sources, même si « tout le monde le sait ».

## Écrire pour l'oral (toutes les vidéos)
- UNIQUEMENT des faits vérifiés dans les articles sources. Nombres en chiffres (« 10 000 écoles »), unités en toutes lettres (« 4 degrés », « 25 pour cent », « 100 millions d'euros »), pas de sigles obscurs ni de parenthèses. Commencer une phrase par un mot au singulier si possible (la vérification de transcription perd parfois les pluriels en début de phrase).
- Ne jamais ajouter de consigne de ton (« Dis… », « comme un présentateur… ») dans les phrases ni dans voix.py : le modèle la lit (incident du 8/12/2026).
- **Photos** (Wikimedia Commons uniquement, jamais d'image générée par IA) : repérer avec une recherche de 2-3 mots ANGLAIS simples et visuels (`python3 -I -c "import sys; sys.path.insert(0,'pipeline'); import commons; print(commons.fetch_many('football stadium', '/tmp/c', (), 3))"`, attendre ~10 s entre deux recherches à cause des 429), regarder les images, puis figer les pageids. Refuser carte, schéma, gravure, image angoissante et **toute personne identifiable**. Sujet sensible (attentat, victimes, deuil, faits divers violents) : aucune photo, ton sobre.

## Étapes d'un run
1. **Recherche** (Firecrawl) : franceinfo.fr, lemonde.fr, AFP via presse, Reuters, AP, L'Équipe pour le sport, sites jeux vidéo reconnus pour le gaming. Faits publiés par au moins un média reconnu, datés des dernières 24 h (7 jours pour L'hebdo). Scraper chaque article retenu pour vérifier chiffres, noms, dates. Pas de rumeur, pas d'opinion ; « Vu sur le web » : uniquement ce qu'un média a vérifié.
2. **Anti-doublon** : `buffer_wcd.py posts <jour>` du jour (PUBLICATION.md §3) + dossiers `<AAAA-MM-JJ>-*` du dépôt. Ne pas recréer un créneau déjà présent.
3. **Rédiger** `journal.json` (et `focus.json` le matin) dans le dossier du créneau : `<AAAA-MM-JJ>-journal-<HHMM>/`, `<AAAA-MM-JJ>-focus-1230/`, `<AAAA-MM-JJ>-hebdo-1000/`.
4. **Slides (couverture pour l'aperçu, plus publiées en carrousel depuis le 18/12)** : `python3 -I pipeline/render.py <dossier>/journal.json <dossier>/` (ou `focus.json`) depuis la racine du dépôt. Regarder la couverture et au moins 2 slides : texte qui déborde = raccourcir et relancer. Le script refuse une rubrique inconnue ou deux infos dans la même rubrique.
5. **Vidéo** : `python3 -I pipeline/flash.py <dossier>/journal.json <dossier>/reel.mp4 <seed>` (Focus : `<dossier>/focus.json`). Seed = numéro du jour dans l'année + heure. 2 à 5 min : lancer en arrière-plan. **Une seule requête de voix par vidéo** (Gemini TTS, voix Charon ; la voix est mise en cache dans `reel-voix.wav` et n'est pas redemandée si on relance sans toucher aux phrases ; voix.py passe tout seul au modèle suivant puis à Piper : le signaler si c'est arrivé, ligne `[voix]` du log). Regarder la planche (`reel-planche.png`) et 3 images extraites (`ffmpeg -ss <s> -i reel.mp4 -frames:v 1 x.png`) : écran de passage de rubrique, sous-titres lisibles, photo cohérente.
6. **Contrôle obligatoire de la voix** : `python3 -I pipeline/voix.py --verifier <dossier>/reel.mp4 <dossier>/journal.json` (ou `focus.json`) doit afficher `OK`. `BLOQUÉ` : supprimer `reel-voix.*`, relancer l'étape 5, revérifier ; ne jamais publier une vidéo bloquée.
7. **Commit + push sur main** (JSON, PNG, `reel.mp4` ; les `-planche.png` et `-voix.*` sont ignorés par git). Vérifier que les URL raw (`https://raw.githubusercontent.com/Sephylol/worldcut-daily-visuels/main/<dossier>/01.png` et `reel.mp4`) répondent 200.
8. **Légendes** :
   - Journal (carrousel et vidéo, même texte) : 1re ligne = le hook ; puis une ligne par rubrique au format `🟠 SOCIÉTÉ · <short>` (pastilles : 🟠 Société, 🔴 Politique, 🔵 Monde, 🟢 Sport, 🟣 Divertissement, 🟡 Vu sur le web) ; « Sources : » avec les liens complets numérotés ; prochain rendez-vous (« Le Journal du soir à 18h ») ; question pour faire réagir et 4 à 5 hashtags (règles précises : CROISSANCE.md § 4).
   - Focus : 1re ligne = « FOCUS · » + hook ; 3 lignes (passé / pourquoi / et maintenant) ; sources avec liens ; question + 4 à 5 hashtags (CROISSANCE.md § 4).
9. **Publication** via Buffer (PUBLICATION.md) : la vidéo vers les 3 chaînes WorldCut Daily, instagram (reel) + tiktok + youtube (short) à l'heure du créneau, titre TikTok = hook, titre YouTube = « <hook ≤ 90 car.> #shorts » ; **pas de carrousel** (supprimés le 18/12/2026). YouTube : seulement la vidéo qui a le créneau du jour (CROISSANCE.md § 2), les autres avec `--sans-youtube`. Story Instagram 5 min après la vidéo (CROISSANCE.md § 5). Si une heure est déjà passée, programmer 10 min plus tard. Vérifier ensuite le statut de chaque post : signaler tout réseau en erreur.
10. Tout est publié sans validation (Yohann, 6/12/2026), **sauf le Journal du matin (8h30)**, validé par Yohann la veille au soir (voir Planning).

## Interdits
- Jamais d'info non vérifiée ni inventée. Une rubrique vide vaut mieux qu'une info douteuse.
- Aucune photo de presse ni image protégée : seulement les visuels de render.py et les photos libres Wikimedia Commons créditées à l'écran. Seule exception : l'extrait vidéo d'un Buzz (pipeline/BUZZ.md), crédité à l'écran.
- Ne pas modifier ni supprimer les posts programmés par quelqu'un d'autre.
- Musique : **ambiance de plateau d'info télé (style `tv` de music.py), choisie par Yohann le 12/12/2026 pour toutes les vidéos.** Douce et basse, jamais agressive ni triste. Les autres styles (pop, tropical, funk, lofi, acoustique, hiphop, jt) restent disponibles via le champ `"musique"` du JSON, seulement si Yohann le demande. La ligne `[musique]` du log indique le style utilisé.
