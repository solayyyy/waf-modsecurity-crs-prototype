# Guide de déploiement (Setup) — Prototype WAF Layer 7

Ce guide permet aux membres du groupe de récupérer le projet, générer les certificats HTTPS locaux, démarrer le pare-feu applicatif (**NGINX + ModSecurity v3 + OWASP CRS**) et reproduire les 4 campagnes de tests.

## 1. Prérequis

- **Git**
- **Docker** et **Docker Compose** (Docker Desktop sous Windows)
- **Python 3** (pour lancer le script de test `test_waf.py`)
- **OpenSSL** (inclus dans Git Bash sous Windows, natif sur Linux/macOS)

---

## 2. Récupérer le projet

Clonez le dépôt et placez-vous dans le dossier :

```bash
git clone <URL_DU_DEPOT>
cd <NOM_DU_DOSSIER>
```

---

## 3. Générer les certificats HTTPS locaux

> **Important :** les certificats et clés privées ne sont **pas** versionnés sur Git (ignorés via `.gitignore`). Chaque membre doit les générer localement.

### Sous Git Bash / Linux / macOS
```bash
mkdir -p certs
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout certs/privkey.pem \
  -out certs/fullchain.pem \
  -days 365 \
  -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

### Sous PowerShell (Windows)
```powershell
New-Item -ItemType Directory -Force -Path certs | Out-Null
openssl req -x509 -newkey rsa:2048 -nodes `
  -keyout certs/privkey.pem `
  -out certs/fullchain.pem `
  -days 365 `
  -subj "/CN=localhost" `
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

*(Note : si votre `docker-compose.yml` attend d'autres noms comme `server.key`/`server.crt`, adaptez simplement les options `-keyout` et `-out`.)*

---

## 4. Démarrer l'environnement

Lancez le backend Python et le reverse proxy WAF :

```bash
docker compose up -d
```

Vérifiez que les conteneurs tournent :

```bash
docker compose ps
```

Le service est accessible en local sur `https://127.0.0.1:8443` (avec avertissement normal de certificat auto-signé).

---

## 5. Rejouer les 4 scénarios de test

Le protocole compare **4 réglages** sur le même conteneur `waf`. À chaque changement dans `docker-compose.yml`, recréez uniquement le conteneur WAF puis lancez `test_waf.py` :

| Scénario | Variables d'environnement à mettre sur `waf` | Commande de test | Fichier généré |
| :--- | :--- | :--- | :--- |
| **`off`** | `MODSEC_RULE_ENGINE: "Off"` | `python test_waf.py off` | `resultats_off.csv` |
| **`detection`** | `MODSEC_RULE_ENGINE: "DetectionOnly"`<br>`PARANOIA: "1"` | `python test_waf.py detection` | `resultats_detection.csv` |
| **`on_p1`** | `MODSEC_RULE_ENGINE: "On"`<br>`PARANOIA: "1"`<br>`BLOCKING_PARANOIA: "1"` | `python test_waf.py on_p1` | `resultats_on_p1.csv` |
| **`on_p2`** | `MODSEC_RULE_ENGINE: "On"`<br>`PARANOIA: "2"`<br>`BLOCKING_PARANOIA: "2"` | `python test_waf.py on_p2` | `resultats_on_p2.csv` |

### Procédure à répéter pour chaque scénario
1. Modifier les variables d'environnement du service `waf` dans `docker-compose.yml`.
2. Recréer le conteneur WAF :
   ```bash
   docker compose up -d --force-recreate waf
   ```
3. Lancer le script Python (ex. pour `on_p1`) :
   ```bash
   python test_waf.py on_p1
   ```

---



## 6. Arrêter les conteneurs

```bash
docker compose down
```