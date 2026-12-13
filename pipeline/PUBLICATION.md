# Publication via Buffer (à partir du 13/12/2026)

> **Décision de Yohann (13/12/2026)** : toute la publication passe par **Buffer**, sur le compte Buffer **WorldCut Daily**. **Indiepost et Metricool ne sont plus utilisés** : ne plus y créer, modifier ni supprimer de post. Les textes des tâches planifiées qui parlent de Metricool ou d'Indiepost sont obsolètes : ce fichier prime.

> **NE PAS utiliser le connecteur Buffer de Claude (`mcp__Buffer__*`)** : il est relié à un autre compte Buffer, celui de Retiens Ce Nom (autre projet de Yohann, ne jamais y publier ni y toucher). Pour WorldCut Daily, on passe **uniquement par le script `pipeline/buffer_wcd.py`** (API Buffer avec la clé du compte WorldCut Daily, fournie par l'environnement : secret réseau sur api.buffer.com et uploads.buffer.com, ou variable `BUFFER_WCD_KEY`). Ne jamais écrire la clé dans le dépôt ni dans le fil.

> **CARROUSELS EN PAUSE (décision de Yohann, 10/12/2026)** : ne publier AUCUN carrousel Instagram jusqu'à nouvel ordre de Yohann. La pause venait d'un bug Indiepost (carrousels publiés en double) ; Buffer gère les carrousels, mais on ne les reprend que sur décision de Yohann. On continue à rendre et pousser les slides dans le dépôt. Dans le résumé de fin de run, écrire « carrousel non publié (pause) ».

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
- **Run du soir** (Journal 8h30 à valider) : `--essai` envoie la vidéo et vérifie tout sans créer de post ; après le « ok » de Yohann, relancer sans `--essai`.

## 2. Anti-doublon
`python3 -I pipeline/buffer_wcd.py posts <AAAA-MM-JJ>` liste les posts du jour sur les chaînes WorldCut Daily. Compléter avec les dossiers `<AAAA-MM-JJ>-*` du dépôt. Ne jamais modifier ni supprimer un post qu'on n'a pas créé dans le run (suppression : seulement à la main par Yohann dans Buffer).

## Historique
- 4/12 au 8/12/2026 12h : Metricool (blogId 8562142), abandonné (limite du plan gratuit).
- 8/12 au 13/12/2026 : Indiepost, abandonné (30 posts API par mois sur le plan gratuit, carrousels en double).
- Depuis le 13/12/2026 : Buffer.
