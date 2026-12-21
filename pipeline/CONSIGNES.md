# Autopilote @worldcut_daily

> **NOUVELLE FORMULE « L'ACTU EN 20 SECONDES » (décision de Claude le 21/12/2026, sur carte blanche de Yohann : « prends les commandes complètes, change tout ce que tu juges nécessaire, publication, formats, planning »).** Elle remplace tout ce qui précédait : **plus de Journal à 6 rubriques, plus de sommaire, plus de L'hebdo, plus de validation du Journal le soir, plus de story, plus de carrousel.** Tout texte de tâche planifiée qui parle de Journal, de brief, de récap, de chiffre du week-end, de carrousel, de Metricool ou d'Indiepost est obsolète : **ce fichier prime**, avec pipeline/PUBLICATION.md et pipeline/CROISSANCE.md.

## Pourquoi on a changé (chiffres Buffer du 4 au 21/12/2026)
- **Les gens partent au bout de 4 à 7 secondes** (durée moyenne de visionnage sur TikTok et Instagram), quelle que soit la longueur de la vidéo. Sur une vidéo de 55 s, ça fait 10 % de visionnage : TikTok ne la pousse pas au-delà des ~250 personnes de test, d'où le plafond à 200-300 vues par vidéo depuis le début.
- Les 3 premières secondes du Journal étaient **une image fixe**, puis venait l'écran « Au sommaire » : c'est exactement là que les gens partaient. La fin avait ~6 s sans info (écran sources + « Abonne-toi » + outro).
- **Les vidéos à UNE info font plus de vues** : Flashs du 9 au 11/12 ≈ 1 000 vues chacun sur YouTube, Focus Le Pen 1 071 ; Journal 22 à 249. Le reel Air France (une info pratique) : 1 256 vues et 29 partages sur Instagram.
- Ce qui marche : ce qui touche la vie des gens (grève, argent, transports), ce qui choque ou surprend, ce dont tout le monde parle déjà (Google Trends). Ce qui ne marche pas : l'institutionnel sans conséquence concrète, le climat/science abstrait, les récaps.

## Les formats
### Le Flash (le cœur du compte)
**UNE info = UNE vidéo de 15 à 25 secondes**, outro comprise (il n'y a plus d'outro). `flash.json`, `"format": "flash"` (modèle : `2026-12-21-flash-2100/flash.json`).
- `"tag"` : une des 6 rubriques (Société, Politique, Monde, Sport, Divertissement, Vu sur le web), seulement pour la couleur de l'étiquette. Plus d'ordre ni de quota par rubrique.
- `"hook"` : le texte géant des 2 premières secondes, **≤ 40 caractères, 4 à 8 mots**, la conséquence ou le fait qui choque, sans date ni nom de média. Ex. « Ivre, il fonce dans un marché de Noël », « Ton loyer va augmenter en janvier ».
- `"titre"` : titre YouTube/TikTok pour la recherche (mot-clé en tête, ≤ 70 caractères), passé à buffer_wcd.py. Ex. « Montauban : ivre, il fonce dans le marché de Noël ».
- `"phrases"` : **4 à 5 phrases, 10 à 14 mots chacune**. La **1re phrase est dite pendant le hook** : elle dit le fait tout de suite (jamais « Voici », « Bonjour », « Le Journal de… », jamais la date en premier). Puis le contexte utile, un chiffre ou un détail fort, et la suite (« Il sera jugé le… », « Ça s'applique dès le… »).
- `"voix_fin"` : la dernière phrase, dite sur la dernière photo avec le bandeau ABONNE-TOI. Alterner : « Abonne-toi pour l'actu en 20 secondes. » ou une **question simple qui fait commenter** sur le sujet (« Et toi, tu trouves ça normal ? »), jamais sur un sujet sensible.
- `"photos"` : pageids Commons, une par phrase (voir plus bas). Sujet sensible : pas de photo.
- `"source"` (médias, pour le bandeau) et `"sources"` (liste `{media, url}`, pour la légende).
- Le rendu (pipeline/flash.py) fait seul : titre qui entre ligne par ligne dès la 1re image, voix accélérée de 8 %, sous-titres mot à mot, barre de progression, fin sur la dernière photo sans écran de fin ni outro.

### Le Focus (une grosse actu, 30 à 40 s)
Pour LE sujet du jour qui mérite plus que 20 s (décision qui change la vie des gens, grand procès, événement historique). `focus.json`, `"format": "focus"`, `"rubrique"`, `"hook"`, `"titre"`, **6 à 7 phrases** : le fait (dès la 1re phrase), pourquoi c'est important, et maintenant ? Options `"liste"` et `"chiffres"` (listes et compteurs animés, voir pipeline/exemple-focus.json). Même fin que le Flash (`voix_fin`). Au plus un Focus par jour ; s'il n'y a pas de sujet de ce niveau, on fait un Flash.

### Le Buzz (clip viral, demande de Yohann du 21/12/2026)
Un clip qui fait le buzz, repris en court extrait avec notre contexte vérifié (procédure : pipeline/BUZZ.md, rendu pipeline/buzz.py, arrivés avec la PR 19). 1 par jour au plus, publié par la veille, Instagram + TikTok (`--sans-youtube`). C'est le format le plus partageable : le privilégier dès qu'un clip vérifié tourne.

## Planning (heure de Paris)
| Créneau | Vidéo | Réseaux | Préparée par |
|---|---|---|---|
| 7h45 (lun-ven) | Flash | Instagram + TikTok | run du matin (6h41) |
| 12h30 (lun-ven) | Focus, ou Flash s'il n'y a pas de grosse actu | Instagram + TikTok | run du matin (6h41) |
| 11h00 (sam-dim) | Flash | Instagram + TikTok | run du week-end (9h41) |
| **18h30 (7 j/7)** | Flash (ou Focus si une grosse actu est tombée dans l'après-midi) : **la meilleure info du jour** | **Instagram + TikTok + YouTube** | run du soir (17h11) |
| 21h00 (7 j/7) | Flash | Instagram + TikTok | run du soir (17h11) |
- **YouTube = une seule vidéo par jour, à 18h30** (Buffer gratuit compte 1 Short par 24 h glissantes ; 18h30 tous les jours = toujours 24 h d'écart). Toutes les autres vidéos partent avec `--sans-youtube`. Si Buffer refuse quand même YouTube, ne pas insister.
- Veille « grosse actu » toutes les 3 h (pipeline/VEILLE.md) : un Focus d'alerte hors planning, `--maintenant --sans-youtube`, 2 par jour au plus.
- Plus de story Instagram (12 abonnés : elle ne touche personne, et elle prend une place dans les 10 posts programmés de Buffer).

## Choisir l'info (le plus important)
1. **Regarder ce que les gens cherchent** : https://trends.google.fr/trending?geo=FR&hours=24 (Firecrawl `firecrawl_scrape`, `maxAge: 0`) et les unes de franceinfo.fr et lemonde.fr. Une info qui est dans les tendances Google passe devant.
2. **Le test** : « est-ce que quelqu'un l'enverrait à un pote ou la commenterait ? ». Par ordre de priorité :
   - argent, prix, transports, grèves, école, santé : **ce qui change pour toi** (et quand) ;
   - l'insolite ou le choquant **vérifié** (fait divers marquant sans victime grave, scène improbable, record) ;
   - les gens connus : sport (exploit, transfert, polémique), stars, jeux vidéo, streamers, séries ;
   - ce qui fait parler sur les réseaux, vérifié par un média (dire si c'est vrai ou faux) ;
   - la grosse politique / l'international **seulement avec une conséquence concrète** ou un fait spectaculaire.
3. À éviter : annonce institutionnelle sans effet concret, sujet déjà publié aujourd'hui par nous, info de plus de 24 h sans fait nouveau.
4. **Anti-doublon** : `python3 -I pipeline/buffer_wcd.py posts <jour>` + dossiers `<AAAA-MM-JJ>-*` du dépôt (et ceux de la veille au soir).

## Écrire pour l'oral (toutes les vidéos)
- UNIQUEMENT des faits vérifiés dans les articles sources (au moins 2 médias reconnus, articles scrapés). Rien qui ne soit dans les sources.
- Phrases courtes, sujet-verbe-complément, vocabulaire de tous les jours, tutoiement possible dans le hook et la `voix_fin`. Nombres en chiffres (« 10 000 écoles »), unités en toutes lettres (« 4 degrés », « 25 pour cent »), pas de sigles obscurs ni de parenthèses.
- Ne jamais ajouter de consigne de ton (« Dis… », « comme un présentateur… ») dans les phrases ni dans voix.py : le modèle la lit (incident du 8/12/2026).
- Sujet sensible (attentat, victimes, deuil, faits divers avec blessés graves ou morts) : ton sobre, aucune photo, pas de question en fin.
- **Photos** (Wikimedia Commons uniquement, jamais d'image générée par IA) : recherche de 2-3 mots ANGLAIS simples (`python3 -I -c "import sys; sys.path.insert(0,'pipeline'); import commons; print(commons.fetch_many('christmas market night', '/tmp/c', (), 4))"`, attendre ~10 s entre deux recherches, 2 min après un 429), regarder les images, figer les pageids. Refuser carte, schéma, gravure, image angoissante, **toute personne identifiable**, et toute photo qui contredit l'info (ex. une équipe masculine pour « les Bleues »). Mieux vaut une photo générique juste (lieu, objet) qu'une photo précise fausse.

## Étapes d'un run
1. Recherche + choix des infos (ci-dessus). Scraper chaque article retenu.
2. Dossier `<AAAA-MM-JJ>-flash-<HHMM>/` (ou `-focus-<HHMM>/`), `flash.json` / `focus.json`.
3. Vidéo : `python3 -I pipeline/flash.py <dossier>/flash.json <dossier>/reel.mp4 <seed>` (seed = numéro du jour dans l'année × 100 + heure). Une seule requête de voix par vidéo (cache `reel-voix.wav`). Durée : `ffprobe -v error -show_entries format=duration -of csv=p=0 <dossier>/reel.mp4` → **Flash ≤ 25 s, Focus ≤ 40 s**, sinon raccourcir les phrases, supprimer `reel-voix.*` et relancer.
4. Regarder 4 images (`ffmpeg -ss <s> -i reel.mp4 -frames:v 1 x.png` à 0,2 s, 1 s, au milieu, à la fin) : titre lisible dès 0,2 s, sous-titres lisibles, photo cohérente.
5. **Contrôle obligatoire de la voix** : `python3 -I pipeline/voix.py --verifier <dossier>/reel.mp4 <dossier>/flash.json` doit afficher `OK`. `BLOQUÉ` : supprimer `reel-voix.*`, relancer, revérifier ; ne jamais publier une vidéo bloquée.
6. `legende.txt` (CROISSANCE.md § 4) : ligne 1 = le titre ; 2 lignes qui racontent l'info avec les mots-clés écrits en clair ; « Sources : » avec les liens ; la question ; 3 à 5 hashtags.
7. Commit + push sur main (JSON, `reel.mp4`, `legende.txt`), URL raw de `reel.mp4` en 200.
8. Publication : `python3 -I pipeline/buffer_wcd.py video <dossier> <AAAA-MM-JJTHH:MM> "<titre>" [--sans-youtube]` (PUBLICATION.md). Recopier l'id et le statut de chaque post. Tout part sans validation.

## Interdits
- Jamais d'info non vérifiée ni inventée, jamais de faux suspense (le hook doit être vrai tel quel).
- Aucune photo de presse ni image protégée : seulement les visuels du pipeline et les photos libres Wikimedia Commons créditées à l'écran. Seule exception : l'extrait vidéo d'un Buzz (pipeline/BUZZ.md), crédité à l'écran.
- Musique : fond « ambiance TV » (style `tv` de music.py, choix de Yohann du 12/12/2026), douce et basse.
- Aucun like, follow, commentaire ou message automatisé depuis les comptes. Jamais le connecteur Buffer de Claude (`mcp__Buffer__*`, autre compte) : seulement `pipeline/buffer_wcd.py`.
