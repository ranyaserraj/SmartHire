"""
Script pour analyser la structure HTML de Rekrute.com
"""
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

def analyze_rekrute():
    """Analyser la structure HTML de Rekrute"""
    print("=" * 60)
    print("ANALYSE DE LA STRUCTURE HTML REKRUTE.COM")
    print("=" * 60)
    
    url = "https://www.rekrute.com/offres.html"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, "html.parser")
        
        print(f"\n✅ Page chargée avec succès")
        print(f"📄 Taille: {len(response.content)} bytes")
        
        # Chercher tous les liens qui pourraient être des offres
        print(f"\n🔍 Recherche de liens d'offres...")
        links = soup.find_all("a", href=True)
        offer_links = [l for l in links if "/offres/" in l.get("href", "") or "/offre/" in l.get("href", "")]
        print(f"   {len(offer_links)} liens d'offres trouvés")
        
        if offer_links:
            print(f"\n📋 Exemple de lien d'offre:")
            print(f"   {offer_links[0].get('href')}")
            print(f"   Texte: {offer_links[0].get_text(strip=True)[:100]}")
        
        # Chercher des divs avec des classes communes
        print(f"\n🔍 Recherche de conteneurs d'offres...")
        divs_with_classes = soup.find_all("div", class_=True)
        classes = set()
        for div in divs_with_classes[:50]:  # Limiter pour performance
            classes.update(div.get("class", []))
        
        print(f"   Classes trouvées (échantillon): {list(classes)[:20]}")
        
        # Chercher des éléments avec "job", "offer", "poste", "emploi"
        keywords = ["job", "offer", "poste", "emploi", "offre", "annonce"]
        print(f"\n🔍 Recherche d'éléments avec mots-clés...")
        for keyword in keywords:
            elements = soup.find_all(attrs={"class": lambda x: x and keyword.lower() in str(x).lower()})
            if elements:
                print(f"   '{keyword}': {len(elements)} éléments trouvés")
                if elements:
                    print(f"      Exemple de classe: {elements[0].get('class')}")
        
        # Sauvegarder le HTML pour inspection
        with open("rekrute_page.html", "w", encoding="utf-8") as f:
            f.write(soup.prettify())
        print(f"\n💾 HTML sauvegardé dans rekrute_page.html")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_rekrute()

