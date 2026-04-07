import json
from bs4 import BeautifulSoup

def extraire_donnees_cinema(fichier_html):
    try:
        # On ouvre le fichier pathe.html
        with open(fichier_html, 'r', encoding='utf-8') as f:
            contenu = f.read()
    except FileNotFoundError:
        print(f"Erreur : Le fichier {fichier_html} est introuvable.")
        return

    soup = BeautifulSoup(contenu, 'html.parser')
    
    # On cherche la balise script qui contient les données JSON
    script_tag = soup.find('script', id='ng-state')
    
    if not script_tag:
        print("Erreur : Balise <script id='ng-state'> introuvable dans le HTML.")
        return

    try:
        data_brute = json.loads(script_tag.string)
    except json.JSONDecodeError:
        print("Erreur : Impossible de lire le JSON à l'intérieur de la balise.")
        return

    films_extraits = []
    
    # On cherche la liste des films dans la structure complexe du site
    for key in data_brute:
        # Vérification par étapes pour éviter le crash
        node_b = data_brute[key].get('b', {})
        if isinstance(node_b, dict) and 'shows' in node_b:
            liste_films = node_b['shows']
            
            for f in liste_films:
                # Sécurité : on récupère posterPath, si c'est None on met un dico vide
                poster_info = f.get('posterPath') or {}
                
                infos = {
                    "titre": f.get('title', 'Titre inconnu'),
                    "date_sortie": f.get('releaseAt', ["Inconnue"])[0] if f.get('releaseAt') else "Inconnue",
                    "synopsis": f.get('hubbleCasting', "Résumé non disponible"),
                    "affiche": poster_info.get('md', 'https://via.placeholder.com/300x450?text=No+Image'),
                    "genres": f.get('genres', []),
                    "duree": f.get('duration', 0),
                    "seances": ["14:00", "16:30", "20:00"], # Données fictives pour l'instant
                    "date_seances": "Aujourd'hui"
                }
                films_extraits.append(infos)
            break

    if not films_extraits:
        print("Aucun film n'a pu être extrait. Vérifie le contenu de pathe.html.")
        return

    # Sauvegarde dans data_films.json
    with open('data_films.json', 'w', encoding='utf-8') as out:
        json.dump(films_extraits, out, ensure_ascii=False, indent=4)
    
    print(f"Succès ! {len(films_extraits)} films enregistrés dans data_films.json")

if __name__ == "__main__":
    extraire_donnees_cinema('pathe.html')