# Format « Buzz » @worldcut_daily

Demande de Yohann (21/12/2026) : profiter de la veille pour ajouter à la rotation des **clips de ce qui fait le buzz en ce moment** (exemple donné : la vidéo d'un étudiant attaqué par un chien de la police). Il accepte le risque de droits sur de courts extraits crédités (déjà accepté le 11/12 pour les Game Awards).

Un Buzz = **un court extrait de la vidéo virale (8 à 20 s)**, cadré dans notre DA, avec **notre voix off qui donne le contexte vérifié**, puis l'outro. Rendu : `pipeline/buzz.py`. Durée finale : 20 à 35 s.

## 1. Où chercher (pendant la passe de veille, 5 minutes maximum en plus)
- Médias qui relaient les vidéos virales du jour : `firecrawl_search` sur « vidéo virale », « vidéo fait le tour des réseaux », « vidéo choc », « images qui font polémique » avec `tbs: "qdr:d"` (dernières 24 h), en excluant x.com, tiktok.com, instagram.com, facebook.com, youtube.com pour trouver les **articles** (franceinfo, Le Parisien, BFMTV, 20 Minutes, Ouest-France, Le Progrès, actu.fr, HuffPost, Libération…).
- Puis retrouver **le post X d'origine** de la vidéo : `firecrawl_search` avec `site:x.com <mots-clés>`, ou le provider Alexandria `x-com` / `posts/search`. **Seul X est téléchargeable depuis le cloud** (x.com, api.x.com, video.twimg.com autorisés le 21/12/2026) ; TikTok, Instagram et YouTube restent bloqués : sans post X, pas de Buzz.
- Vérifier la **date** : l'ID d'un post X donne sa date (`(id >> 22) + 1288834974657` = millisecondes Unix). Une vieille vidéo qui ressort n'est pas un buzz du jour (l'exemple de Yohann, Rillieux-la-Pape, date du 5 octobre 2026).

## 2. Le seuil : un clip passe seulement si tout est vrai
1. **Ça buzze maintenant** : la vidéo (ou son retour) circule depuis moins de 48 h et au moins un média reconnu en parle dans un article daté des dernières 48 h.
2. **Les faits sont confirmés** : lieu, date, qui, ce qui s'est passé viennent d'au moins un article de média reconnu, scrapé. Si les versions s'opposent (police / témoins, mairie / famille), on dit les deux. Jamais de conclusion sur une culpabilité.
3. **La vidéo est authentique** : publiée ou reprise par un média qui l'a vérifiée. Doute sur un montage, une IA ou un faux contexte = pas de Buzz (ou alors c'est un « Vu sur le web » qui dit que c'est faux, sans reprendre les images).
4. **Pas déjà couvert** aujourd'hui (même anti-doublon que VEILLE.md §3) et **1 Buzz maximum par jour**.

## 3. Ce qu'on ne reprend jamais
- Mort ou agonie à l'écran, blessure ou sang en gros plan, cadavre, corps de victime d'attentat ou d'accident.
- Images sexuelles, humiliation, harcèlement d'une personne qui n'est pas publique.
- Un mineur identifiable dans une scène de violence ou d'humiliation : **flouter son visage** (champ `"flou"`) ou renoncer.
- Images de télévision, de match, de film, de série, de clip musical ou de concert filmé par un diffuseur (ayants droit très actifs, risque de retrait et de blocage du compte).
- Une vidéo dont on ne trouve pas l'auteur ou le premier compte qui l'a publiée (le crédit est obligatoire).

## 4. Violences (interpellations, bagarres, agressions)
Autorisé (choix de Yohann, 21/12/2026), avec ces garde-fous :
- `"avertissement": true` : écran « IMAGES POUVANT CHOQUER » de 1,6 s avant l'extrait.
- Extrait **le plus court possible** (8 à 15 s), centré sur ce qui fait l'info, sans le moment le plus cru s'il n'apporte rien.
- Flouter les visages des personnes visées quand ils sont nets et reconnaissables (`"flou"` : rectangles en pixels du clip source, temps du clip source), et toujours ceux des mineurs.
- Ton sobre, hook factuel sans adjectif racoleur (« Un chien policier lâché sur un jeune », pas « INCROYABLE »).

## 5. Fabrication
1. Dossier `<AAAA-MM-JJ>-buzz-<HHMM>/`.
2. `python3 -I pipeline/buzz.py --telecharger <url du post X> <dossier>` (installe yt-dlp si besoin) → `<dossier>/source.mp4`. Ne pas committer `source.mp4` (ignoré par git).
3. Regarder 6 images du clip (`ffmpeg -ss <s> -i source.mp4 -frames:v 1 …`) pour choisir `debut`/`fin`, un `recadrage` qui enlève les bandeaux de texte d'un compte agrégateur, et les zones à flouter.
4. `buzz.json` (modèle : `pipeline/exemple-buzz.json`) : `rubrique` = « Vu sur le web » le plus souvent (ou la rubrique du fond : Société pour un fait de société, Sport…), `hook` ≤ 45 caractères, `credit` = « @compte sur X », `phrases` = 2 à 4 phrases ≤ 20 mots écrites pour l'oral (règles de CONSIGNES.md « Écrire pour l'oral »), `source` = médias, `urls` = articles.
5. `python3 -I pipeline/buzz.py <dossier>/buzz.json <dossier>/reel.mp4` (≈ 1 min, une requête de voix). Regarder `reel-planche.png` : avertissement, extrait, sous-titres, crédits lisibles, flous au bon endroit.
6. `python3 -I pipeline/voix.py --verifier <dossier>/reel.mp4 <dossier>/buzz.json` doit afficher `OK`.
7. Commit + push de `buzz.json` et `reel.mp4` sur main, URL raw en 200.

## 6. Publication
- **Instagram (reel) + TikTok seulement** : `python3 -I pipeline/buffer_wcd.py video <dossier> <AAAA-MM-JJTHH:MM> "<hook>" --maintenant --sans-youtube`. Pas de YouTube : le Short du jour est réservé au Focus (limite Buffer) et YouTube retire vite les extraits repris (Content ID, avertissements sur la chaîne).
- Pas de Buzz à moins d'1 h d'un post programmé (Journal, Focus, alerte) : sinon attendre la passe suivante si le sujet tient encore.
- Légende : 1re ligne = « 👀 » + hook ; 2-3 lignes de contexte ; « Images : @compte (X) » ; « Sources : » avec les liens complets ; question pour faire réagir ; 4-5 hashtags (CROISSANCE.md § 4) dont #buzz ou #viral.
- Si TikTok ou Instagram retire la vidéo pour droits d'auteur : ne pas republier, le signaler à Yohann.
