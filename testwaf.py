import csv
import ssl
import statistics
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "https://127.0.0.1:8443"
DEFAULT_UA = "Mozilla/5.0 (compatible; LabWAF/1.0)"

# Certificat auto-signé en labo local uniquement
CTX = ssl._create_unverified_context()

TESTS = [
    ("legitime", "normal", "/", DEFAULT_UA),
    ("legitime", "normal", "/api/items", DEFAULT_UA),
    ("legitime", "normal", "/rest/products/search?q=apple", DEFAULT_UA),
    ("legitime", "normal", "/rest/products/search?q=orange+juice", DEFAULT_UA),
    ("SQLi", "attaque", "/?id=1%20OR%201=1", DEFAULT_UA),
    ("SQLi", "attaque", "/rest/products/search?q=%27%20UNION%20SELECT%201,2,3--", DEFAULT_UA),
    ("XSS", "attaque", "/rest/products/search?q=%3Cscript%3Ealert(1)%3C/script%3E", DEFAULT_UA),
    ("LFI", "attaque", "/rest/products/search?q=../../../etc/passwd", DEFAULT_UA),
    ("Scanner", "attaque", "/", "sqlmap/1.7"),
]

def envoyer_requete(chemin, user_agent):
    req = urllib.request.Request(BASE_URL + chemin, headers={"User-Agent": user_agent})
    debut = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=5, context=CTX) as resp:
            resp.read()
            code = resp.status
    except urllib.error.HTTPError as e:
        e.read()
        e.close()
        code = e.code
    except Exception as e:
        return None, 0.0, str(e)
    latence_ms = (time.perf_counter() - debut) * 1000
    return code, latence_ms, ""

def main():
    scenario = sys.argv[1] if len(sys.argv) > 1 else "test"
    fichier_csv = f"resultats_{scenario}.csv"
    lignes = []
    attaques_total = attaques_bloquees = legit_total = faux_positifs = 0

    for categorie, type_attendu, chemin, ua in TESTS:
        code, latence_ms, erreur = envoyer_requete(chemin, ua)
        bloque = (code == 403)
        if type_attendu == "attaque":
            attaques_total += 1
            if bloque:
                attaques_bloquees += 1
        else:
            legit_total += 1
            if bloque:
                faux_positifs += 1
        print(f"[{categorie:8s}] HTTP {str(code):4s} | {latence_ms:6.2f} ms | bloque={bloque} | {chemin}")
        lignes.append([scenario, categorie, type_attendu, chemin, ua, code, f"{latence_ms:.2f}", bloque, erreur])

    latences = []
    for _ in range(20):
        code, lat_ms, err = envoyer_requete("/api/items", DEFAULT_UA)
        if not err and code == 200:
            latences.append(lat_ms)

    moy = statistics.mean(latences) if latences else 0.0
    p95 = statistics.quantiles(latences, n=20)[18] if len(latences) >= 20 else (max(latences) if latences else 0.0)
    print(f"\nRésumé {scenario}: VP={attaques_bloquees}/{attaques_total} | FP={faux_positifs}/{legit_total} | moy={moy:.2f}ms | p95={p95:.2f}ms")

    with open(fichier_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["scenario", "categorie", "type_attendu", "chemin", "user_agent", "code_http", "latence_ms", "bloque", "erreur"])
        writer.writerows(lignes)
    print(f"CSV enregistré : {fichier_csv}")

if __name__ == "__main__":
    main()