# Publication via Buffer (à partir du 13/12/2026)

> **FORMULE « L'ACTU EN 20 SECONDES » (21/12/2026, voir CONSIGNES.md)** : Flash 7h45 et 12h30 (Focus ou Flash) en semaine, Flash 11h le week-end, **Flash 18h30 tous les jours = la seule vidéo YouTube du jour**, Flash 21h. Toutes les vidéos sauf celle de 18h30 partent avec `--sans-youtube`. Le titre passé au script est le champ `"titre"` du JSON. **Plus de story, plus de carrousel, plus de validation du soir.**

> **Décision de Yohann (13/12/2026)** : toute la publication passe par **Buffer**, sur le compte Buffer **WorldCut Daily**. **Indiepost et Metricool ne sont plus utilisés** : ne plus y créer, modifier ni supprimer de post. Les textes des tâches planifiées qui parlent de Metricool ou d'Indiepost sont obsolètes : ce fichier prime.

> **NE PAS utiliser le connecteur Buffer de Claude (`mcp__Buffer__*`)** : il est relié à un autre compte Buffer, celui de Retiens Ce Nom (autre projet de Yohann, ne jamais y publier ni y toucher). Pour WorldCut Daily, on passe **uniquement par le script `pipeline/buffer_wcd.py`** (API Buffer avec la clé du compte WorldCut Daily, fournie par l'environnement : secret réseau sur api.buffer.com et uploads.buffer.com, ou variable `BUFFER_WCD_KEY`). Ne jamais écrire la clé dans le dépôt ni dans le fil.

> Carrousels Instagram supprimés depuis le 18/12/2026 (Yohann) : `buffer_wcd.py carrousel` est bloqué.

Compte Buffer WorldCut Daily : plan gratuit, 3 chaînes (YouTube « WORLDCUT DAILY », TikTok worldcut_daily, Instagram worldcut_daily), 10 posts programmés à l'avance au maximum. Pas de quota mensuel de publication. Un post Buffer = une chaîne : une vidéo vers 3 réseaux = 3 posts (le script s'en charge). Fuseau Europe/Paris.

## 0. Vérifier la clé et les chaînes (à chaque run)
`python3 -I pipeline/buffer_wcd.py chaines` : doit lister les 3 chaînes marquées `WCD` (instagram, tiktok, youtube). Le script ignore toute chaîne qui n'est pas WorldCut Daily.
- `HTTP 401` ou « authentication … required » : la clé manque ou a expiré. Terminer le rendu et le push, ne rien publier ailleurs (ni connecteur Buffer, ni Indiepost, ni Metricool), et écrire dans le fil que Yohann doit (re)mettre la clé Buffer WorldCut Daily dans l'environnement.
- Une chaîne absente ou déconnectée : publier sur les autres et signaler laquelle manque.

## 1. Publier la vidéo
Après le push sur main (URL raw de `reel.mp4` en 200) et la légende dans `<dossier>/legende.txt` :

`python3 -I pipeline/buffer_wcd.py video <dossier> <AAAA-MM-JJTHH:MM> "<hook>"`

Le script envoie la vidéo dans Buffer depuis l'URL raw, vérifie les posts déjà programmés ce jour-là sur les chaînes WorldCut Daily (pas de doublon à ±20 min), puis crée un post par chaîne à l'heure donnée (heure de Paris ; si elle est passée, 10 min plus tard) :
- Instagram : reel, partagé dans le fil.
- TikTok : titre = hook.
- YouTube : short, titre « <hook ≤ 88 car.> #shorts », catégorie 25 (Actualités), public, pas pour enfants.
Il relance une fois un réseau refusé. Il affiche l'`id` et le statut de chaque post : les recopier dans le résumé ; signaler tout réseau en erreur (YouTube seul en erreur : ne pas insister).
- **Alerte (VEILLE.md)** : ajouter `--maintenant` (publication immédiate).
- **`--sans-youtube`** : pas de post YouTube. Buffer gratuit n'accepte qu'**1 Short par 24 h glissantes** sur YouTube : depuis le 21/12/2026 il est réservé au **Flash de 18h30, tous les jours**. Toutes les autres vidéos partent avec `--sans-youtube`.
- `--essai` envoie la vidéo et vérifie tout sans créer de post (test).

## 1 bis. ~~Publier le carrousel~~ (SUPPRIMÉ le 18/12/2026, ne plus faire)
Après le push sur main des slides `01.png`, `02.png`… (2 à 10) et de `legende.txt` :

`python3 -I pipeline/buffer_wcd.py carrousel <dossier> <AAAA-MM-JJTHH:MM>` (30 min après la vidéo : Journal 9h00 / 18h30, Focus 13h00, L'hebdo 10h30)

Le script envoie chaque slide dans Buffer depuis l'URL raw, vérifie qu'aucun post Instagram n'est déjà prévu à ±20 min, puis crée UN post Instagram (type `post` avec plusieurs images : Buffer refuse le type `carousel`). `--essai` envoie les slides sans créer le post (run du soir, avant le « ok » de Yohann). Recopier l'`id` et le statut dans le résumé. Plan gratuit : 10 posts programmés au maximum, le carrousel en compte un.

## 1 ter. ~~Publier la story~~ (ARRÊTÉ le 21/12/2026 : plus de story)
Après le push sur main de `story.png` (rendue par `python3 -I pipeline/story.py <dossier>/journal.json <dossier>/story.png`) :

`python3 -I pipeline/buffer_wcd.py story <dossier> <AAAA-MM-JJTHH:MM>` (5 min après la vidéo). Story publiée automatiquement par Buffer (type `story`, testé le 16/12). `--essai` : envoi sans post. Elle compte dans les 10 posts programmés : si la limite est atteinte, la sauter. Pas de sticker (sondage, lien) par l'API.

## 2. Anti-doublon
`python3 -I pipeline/buffer_wcd.py posts <AAAA-MM-JJ>` liste les posts du jour sur les chaînes WorldCut Daily. Compléter avec les dossiers `<AAAA-MM-JJ>-*` du dépôt. Ne jamais modifier ni supprimer un post qu'on n'a pas créé dans le run (suppression : seulement à la main par Yohann dans Buffer).

## Historique
- 4/12 au 8/12/2026 12h : Metricool (blogId 8562142), abandonné (limite du plan gratuit).
- 8/12 au 13/12/2026 : Indiepost, abandonné (30 posts API par mois sur le plan gratuit, carrousels en double).
- Depuis le 13/12/2026 : Buffer. Carrousels Instagram repris le 15/12/2026, en pause le 17/12 (refus « spam »), supprimés définitivement le 18/12/2026 au soir (Yohann : 0 vues, il préfère la vidéo récap).
