# 🌱 AgriScan – maquette interactive (Python + Streamlit)

Reproduction de l'application mobile **AgriScan** (diagnostic des maladies de la **tomate** par IA)
à partir de l'export UX Pilot `references/uxpilot-export-12-10-26.pdf` (16 frames).

## Architecture

```
 Frontend Streamlit            Backend FastAPI                 Services
┌──────────────────┐  HTTP  ┌──────────────────────┐  HTTPS  ┌──────────────┐
│ app.py + agriscan│ ─────► │ backend/main.py      │ ──────► │ API Gemini   │
│ (écrans, photo)  │ ◄───── │  routes REST         │         └──────────────┘
└──────────────────┘  JSON  │ backend/gemini.py    │
                            │ backend/database.py ─┼──► SQLite : backend/agriscan.db
                            └──────────────────────┘         (tables users, analyses)
```

| Fichier | Rôle |
|---|---|
| [backend/main.py](backend/main.py) | Routes FastAPI : `/register`, `/login`, `/analyze`, `/analyses`, `/health`, `/database` |
| [backend/gemini.py](backend/gemini.py) | Prompt + appel à Gemini (la clé reste côté backend) |
| [backend/database.py](backend/database.py) | Tables SQLite et requêtes SQL (mots de passe hachés) |
| [agriscan/api.py](agriscan/api.py) | Client HTTP : le frontend appelle le backend |
| [agriscan/ai.py](agriscan/ai.py) | Réponse JSON de Gemini → objets affichés par les écrans |

### Présentation

Diaporama prêt à projeter : ouvrir [presentation/index.html](presentation/index.html) dans le navigateur
(double-clic), puis **F** pour le plein écran. Flèches ou clic pour avancer, **N** pour afficher les notes
de l'orateur. La slide « Démo en direct » contient le déroulé et la checklist de lancement.

### Pour présenter le code (dans cet ordre)

| # | Fichier | Ce qu'on y montre | Taille |
|---|---|---|---|
| 1 | [backend/main.py](backend/main.py) | Les routes de l'API (une fonction = une route) | 60 lignes |
| 2 | [backend/gemini.py](backend/gemini.py) | Le prompt et l'appel à l'IA | 64 lignes |
| 3 | [backend/database.py](backend/database.py) | Les tables SQL et les requêtes | 96 lignes |
| 4 | [agriscan/api.py](agriscan/api.py) | Comment le frontend appelle le backend | 36 lignes |
| 5 | [agriscan/pages/analyzing.py](agriscan/pages/analyzing.py) | L'écran qui envoie la photo et reçoit le diagnostic | 45 lignes |
| 6 | [agriscan/actions.py](agriscan/actions.py) | Connexion, inscription, enregistrement en base | 106 lignes |

Le reste (`agriscan/ui/`, `agriscan/styles/`, les autres écrans) ne sert qu'à reproduire le design du PDF :
inutile de le détailler.

Parcours d'une analyse : **photo** → `POST /analyze` → **Gemini** → diagnostic JSON → écran *Résultat* →
bouton *Enregistrer* → `POST /analyses` → **ligne dans la table `analyses`** → *Historique* (`GET /analyses`).

## Configurer Gemini

1. Créez une clé API sur Google AI Studio et choisissez l'**ID du modèle** Gemini (modèle compatible image).
2. Ouvrez le fichier **`.env`** (à la racine du projet) et renseignez :
   ```env
   GEMINI_API_KEY="votre-clé"
   GEMINI_MODEL="id-du-modèle"
   ```
3. Démarrez (ou redémarrez) le **backend** : il lit le `.env` au démarrage.
   La barre latérale de l'app affiche « ✅ Gemini configuré ».

- **Confidentialité** : seule la photo analysée est envoyée à Google ; aucune autre donnée
  (nom, e-mail…). La clé reste dans le backend, le frontend ne la voit jamais. `.env` est ignoré par `.gitignore`.
- **Échecs** (clé invalide, quota, photo qui n'est pas une tomate, backend arrêté) : un message s'affiche et vous revenez à l'aperçu.
- Le diagnostic reste une **estimation** : il ne remplace pas l'avis d'un technicien agricole.

## Base de données (SQLite)

Le fichier `backend/agriscan.db` est créé au premier lancement du backend, avec un compte de démo
(`mohamed.benali@gmail.com` / `Agri#2026Scan`, pré-rempli sur l'écran de connexion) et **4 analyses
d'exemple** ([backend/seed.py](backend/seed.py)) : la table `analyses` n'est donc jamais vide.
L'historique et les 3 chiffres de l'accueil (analyses, saines, alertes) sont lus dans cette table ;
chaque clic sur « Enregistrer l'analyse » y ajoute une ligne.

| Table | Colonnes principales |
|---|---|
| `users` | `id`, `full_name`, `email` (unique), `password_hash`, `created_at` |
| `analyses` | `id`, `user_id`, `plant`, `disease`, `status`, `confidence`, `result_json`, `image`, `created_at` |

Pour la voir pendant la démo : barre latérale de l'app → **🗄️ Voir la base de données**, ou le fichier
`.db` avec l'extension VS Code « SQLite Viewer ». Le schéma SQL est lisible en haut de
[backend/database.py](backend/database.py).

## Utiliser la vraie caméra

L'écran **Scanner** utilise `st.camera_input` : le navigateur demande l'autorisation d'accès à la caméra.

| Appareil | Comment faire |
|---|---|
| **PC** (webcam) | Ouvrir <http://localhost:8501> : `localhost` est autorisé par les navigateurs. Cliquer *Autoriser* quand Chrome/Edge le demande. |
| **Téléphone, même Wi-Fi** | Les navigateurs **bloquent la caméra en HTTP** hors `localhost`. Deux solutions : voir ci-dessous. |

**Téléphone – solution simple (sans réglage)** : ouvrir `http://<IP-du-PC>:8501` (lancer avec
`streamlit run app.py --server.address 0.0.0.0`), aller sur **Importer une photo → Parcourir vos fichiers** :
le téléphone propose alors *Prendre une photo* avec son appareil natif, et cela fonctionne en HTTP.

**Téléphone – viseur en direct dans l'écran Scanner** : il faut du HTTPS. En local, avec un certificat
auto-signé (le navigateur affichera un avertissement à accepter) :

```powershell
openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem -days 30 -subj "/CN=localhost"
streamlit run app.py --server.address 0.0.0.0 --server.sslCertFile cert.pem --server.sslKeyFile key.pem
```
puis ouvrir `https://<IP-du-PC>:8501`. Ne versionnez pas `key.pem`.

## Installation et lancement

Prérequis : Python 3.10+.

```powershell
# (optionnel) environnement virtuel
python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

Deux terminaux (le backend d'abord) :

```powershell
uvicorn backend.main:app --reload     # terminal 1 – backend  → http://127.0.0.1:8000/docs (Swagger)
streamlit run app.py                  # terminal 2 – frontend → http://localhost:8501
```

Si le port 8501 est occupé : `streamlit run app.py --server.port 8502`.
Autre adresse de backend : variable d'environnement `API_URL`.

## Parcours de démonstration

1. **Bienvenue** → *Commencer* (inscription) ou *J'ai déjà un compte* (connexion).
2. **Inscription** (vrai compte créé en base) → **Onboarding** → **Accueil**.
   Ou **Connexion** avec le compte de démo (champs pré-remplis).
3. **Accueil** → *Scanner une tomate* → **Permission caméra** → **Scanner** → bouton de prise de vue
   de la caméra → **Aperçu** → *Lancer l'analyse* → **Analyse en cours** (animée) → **Résultat** → *En savoir plus* (**Détails**)
   ou *Voir les recommandations*.
4. *Importer une photo* : galerie de démonstration **ou** vrai fichier JPG/PNG (clic sur la carte
   « Parcourir vos fichiers »). Une photo floue ou sombre mène à l'écran **Qualité insuffisante**.
5. *Enregistrer l'analyse* l'écrit dans la **base de données** ; elle apparaît dans l'**Historique**.

### Menu de démonstration (barre latérale)

Ouvrez la barre latérale (flèche en haut à gauche) pour :
- **aller directement à n'importe quel écran** ;
- choisir la **variante de l'accueil** (frame p. 8 *complète* ou p. 2 *simple*) ;
- **réinitialiser** la démo.

Lien direct possible : `http://localhost:8501/?screen=result` (identifiants dans `agriscan/state.py`).

## Structure du projet

Le projet se lit en **quatre parties** :

| Partie | Dossier / fichier | Rôle |
|---|---|---|
| 🖥️ **Interface** | `app.py`, `agriscan/`, `static/` | Ce que l'utilisateur voit et touche (Streamlit) |
| ⚙️ **Backend** | `backend/main.py` | Le serveur : reçoit les demandes de l'interface et décide (FastAPI) |
| 🗄️ **Base de données** | `backend/database.py`, `backend/agriscan.db` | Comptes et analyses conservés (SQLite) |
| 🧠 **Modèle d'IA** | `backend/gemini.py`, `.env` | Le modèle Gemini tourne chez Google : on garde ici le prompt, l'appel et la clé |

```
Hackathon/
├─ app.py                      # 🖥️ INTERFACE – point d'entrée, menu démo, routeur
├─ agriscan/                   # 🖥️ INTERFACE – tout le frontend
│  ├─ pages/                   #    un module par écran (render())
│  ├─ ui/                      #    icônes, composants, injection du CSS
│  ├─ styles/                  #    feuilles de style (.css)
│  ├─ api.py                   #    client HTTP : appelle le backend
│  ├─ ai.py                    #    réponse de l'IA → objets affichés par les écrans
│  ├─ actions.py               #    callbacks des boutons (connexion, enregistrer…)
│  ├─ state.py · router.py     #    état de session · navigation entre écrans
│  ├─ services.py              #    photos + contrôle qualité (netteté, lumière)
│  ├─ data.py · config.py      #    données d'exemple · chemins et options
│  └─ __init__.py
├─ backend/                    # ⚙️ BACKEND
│  ├─ main.py                  #    les routes FastAPI (une fonction = une route)
│  ├─ gemini.py                # 🧠 prompt + appel du modèle d'IA
│  ├─ database.py              # 🗄️ tables et requêtes SQL
│  ├─ seed.py                  # 🗄️ jeu d'exemple : 4 analyses pour le compte de démo
│  └─ agriscan.db              # 🗄️ LA BASE : fichier SQLite créé au 1er lancement
├─ .env                        # 🧠 clé API Gemini et modèle (secret, ignoré par git)
├─ static/images/              #    photos d'exemple (servies sur /app/static/images/)
├─ references/                 #    design source (PDF)
├─ presentation/index.html     #    diaporama de présentation
├─ .streamlit/config.toml      #    thème + service des fichiers statiques
└─ requirements.txt            #    dépendances Python
```

> Le modèle d'IA lui-même n'est **pas dans le dossier** : il s'exécute chez Google. Le projet contient
> seulement la façon de lui parler (`gemini.py`) et la clé qui permet de l'appeler (`.env`).
### Comment ça marche

- **Rendu** : HTML/CSS personnalisé (`st.html`) pour coller au PDF (palette, rayons, ombres, verre dépoli).
- **Interaction** : chaque zone cliquable est un **vrai `st.button` invisible** superposé au HTML
  (`components.clickable` / `hotspot`). On conserve ainsi `session_state` et les callbacks Streamlit.
- **Navigation** : `state.go("écran")` / `state.back()` avec pile d'historique.
- **Ajouter un écran** : créer `agriscan/pages/mon_ecran.py` avec `render()`, l'ajouter à
  `state.SCREENS` et à `router._ROUTES`.

## Fidélité et limites

| Sujet | Détail |
|---|---|
| Écrans du PDF | 16 frames reproduites (l'accueil existe en 2 versions dans le PDF : les deux sont fournies). |
| Écrans hors PDF | **Recommandations**, **Historique** et **Profil** sont référencés par la maquette (boutons, onglets) mais absents du PDF : versions sobres dans le même style. |
| Police | Pile `Inter, Segoe UI, system-ui` (aucune police chargée depuis Internet). Installez *Inter* pour un rendu identique. |
| Barre d'état « 9:41 » | Reproduite ; désactivable avec `SHOW_STATUS_BAR = False` dans `agriscan/config.py`. |
| Caméra | Réelle (`st.camera_input`). Le bouton Flash n'est pas pilotable depuis un navigateur. L'aspect du widget caméra n'est que partiellement personnalisable. |
| Langue | Seul le français est disponible (le sélecteur affiche un message). |
| Mise en page | Colonne type mobile de 390 px centrée ; les captures du PDF font ~336 pt de large. |

## Dépannage

- **Boutons décalés / zones cliquables mal placées** : ajouter `?debug=1` à l'adresse
  (ex. `http://localhost:8501/?debug=1`) affiche en rouge les zones réellement cliquables.
- **Images absentes** : vérifier `enableStaticServing = true` dans `.streamlit/config.toml`
  et redémarrer Streamlit après modification de ce fichier.
- **Styles non pris en compte** : les CSS sont relus à chaque exécution ; rafraîchir la page (Ctrl+F5).
