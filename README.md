# Prototype WAF Layer 7 (NGINX + ModSecurity v3 + OWASP CRS)

Projet d'initiation à la recherche : mise en place d'un pare-feu applicatif (WAF) de couche 7 en reverse proxy HTTPS devant un backend Python, et évaluation comparative de 4 configurations (`off`, `detection`, `on_p1`, `on_p2`).

## Architecture

- **Entrée TLS (port `8443`)** : reverse proxy NGINX (`owasp/modsecurity-crs:nginx`) avec certificats montés dans `/etc/nginx/certs` (TLS 1.2 en labo local).
- **Moteur WAF** : `libModSecurity v3` + règles **OWASP CRS v4**.
- **Backend** : application Python (`backend/app.py`).
- **Script de test** : `test_waf.py` (envoi d'une batterie de requêtes légitimes et d'attaques simulées, export CSV, mesure de latence).

## Structure attendue du dossier

```text
.
├── backend/
│   └── app.py
├── certs/
├── docker-compose.yml
├── test_waf.py
├── resultats_off.csv
├── resultats_detection.csv
├── resultats_on_p1.csv
└── resultats_on_p2.csv