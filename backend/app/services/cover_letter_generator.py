"""
Service de génération de lettres de motivation avec Ollama
"""
import requests
import json
from typing import Dict, Optional


class CoverLetterGenerator:
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.model = "llama3.2"
    
    def generate_cover_letter(
        self,
        cv_data: Dict,
        offer_data: Dict,
        user_data: Dict,
        style: str = "formal"
    ) -> str:
        """
        Génère une lettre de motivation adaptée
        
        Args:
            cv_data: Données du CV (compétences, expérience)
            offer_data: Données de l'offre (titre, entreprise, description)
            user_data: Données de l'utilisateur (nom, prénom, email)
            style: "formal", "dynamic", ou "creative"
        
        Returns:
            str: La lettre de motivation générée
        """
        
        # Construire le prompt selon le style
        style_instructions = {
            "formal": "Rédigez une lettre de motivation formelle et professionnelle.",
            "dynamic": "Rédigez une lettre de motivation dynamique et énergique qui montre l'enthousiasme du candidat.",
            "creative": "Rédigez une lettre de motivation créative et originale qui se démarque."
        }
        
        prompt = f"""Tu es un expert en rédaction de lettres de motivation professionnelles.

{style_instructions.get(style, style_instructions["formal"])}

INFORMATIONS DU CANDIDAT:
Nom: {user_data.get('prenom', '')} {user_data.get('nom', '')}
Email: {user_data.get('email', '')}
Téléphone: {user_data.get('telephone', '')}
Ville: {user_data.get('ville', '')}

COMPÉTENCES DU CV:
{', '.join(cv_data.get('competences_extraites', [])[:10]) if cv_data.get('competences_extraites') else 'Non spécifié'}

EXPÉRIENCE (résumé):
{cv_data.get('contenu_texte', '')[:500]}...

OFFRE D'EMPLOI:
Poste: {offer_data.get('titre', '')}
Entreprise: {offer_data.get('entreprise', '')}
Ville: {offer_data.get('ville', '')}
Description: {offer_data.get('description', '')[:800]}
Type de contrat: {offer_data.get('type_contrat', '')}

CONSIGNES:
1. Commence par les coordonnées du candidat (nom, adresse, email, téléphone)
2. Ajoute la date du jour
3. Mentionne l'entreprise et le poste visé
4. Rédige une lettre structurée avec:
   - Introduction percutante
   - Paragraphe sur l'expérience et compétences pertinentes
   - Paragraphe sur la motivation pour l'entreprise
   - Conclusion avec appel à l'action
5. Reste professionnel mais authentique
6. Adapte le ton au style demandé ({style})
7. Mets en avant les compétences qui matchent avec l'offre
8. Maximum 400 mots

Rédige la lettre de motivation maintenant:"""

        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7 if style == "creative" else 0.5,
                        "num_predict": 800
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                return self._get_fallback_letter(cv_data, offer_data, user_data, style)
                
        except Exception as e:
            print(f"Erreur Ollama: {e}")
            return self._get_fallback_letter(cv_data, offer_data, user_data, style)
    
    def generate_email_template(
        self,
        offer_data: Dict,
        user_data: Dict
    ) -> Dict[str, str]:
        """Génère un template d'email d'accompagnement"""
        
        subject = f"Candidature au poste de {offer_data.get('titre', 'N/A')} - {user_data.get('prenom', '')} {user_data.get('nom', '')}"
        
        body = f"""Madame, Monsieur,

Je me permets de vous adresser ma candidature pour le poste de {offer_data.get('titre', '')} au sein de {offer_data.get('entreprise', 'votre entreprise')}.

Vous trouverez ci-joint mon CV ainsi qu'une lettre de motivation détaillant mon intérêt pour ce poste et mes compétences.

Je reste à votre disposition pour tout complément d'information et serais ravi(e) de vous rencontrer lors d'un entretien.

Dans l'attente de votre retour, je vous prie d'agréer, Madame, Monsieur, mes salutations distinguées.

{user_data.get('prenom', '')} {user_data.get('nom', '')}
{user_data.get('email', '')}
{user_data.get('telephone', '')}"""

        return {
            "subject": subject,
            "body": body
        }
    
    def generate_interview_prep(
        self,
        offer_data: Dict,
        cv_data: Dict
    ) -> list:
        """Génère des questions d'entretien probables et suggestions de réponses"""
        
        prompt = f"""Tu es un expert en recrutement. Génère 5 questions d'entretien probables pour ce poste et propose des suggestions de réponses courtes.

OFFRE:
Poste: {offer_data.get('titre', '')}
Entreprise: {offer_data.get('entreprise', '')}
Description: {offer_data.get('description', '')[:500]}

PROFIL CANDIDAT:
Compétences: {', '.join(cv_data.get('competences_extraites', [])[:8]) if cv_data.get('competences_extraites') else 'Non spécifié'}

Format de réponse (STRICTEMENT JSON):
[
  {{"question": "Question 1?", "suggestion": "Suggestion de réponse"}},
  {{"question": "Question 2?", "suggestion": "Suggestion de réponse"}},
  ...
]

Génère maintenant les 5 questions au format JSON:"""

        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.6, "num_predict": 600}
                },
                timeout=45
            )
            
            if response.status_code == 200:
                result = response.json()
                text = result.get("response", "").strip()
                
                # Essayer d'extraire le JSON
                try:
                    # Chercher le contenu entre [ et ]
                    start = text.find('[')
                    end = text.rfind(']') + 1
                    if start != -1 and end != 0:
                        json_text = text[start:end]
                        questions = json.loads(json_text)
                        return questions[:5]
                except:
                    pass
            
            return self._get_fallback_questions(offer_data)
            
        except Exception as e:
            print(f"Erreur génération questions: {e}")
            return self._get_fallback_questions(offer_data)
    
    def _get_fallback_letter(
        self,
        cv_data: Dict,
        offer_data: Dict,
        user_data: Dict,
        style: str
    ) -> str:
        """Lettre de secours si Ollama n'est pas disponible"""
        
        prenom = user_data.get('prenom', 'Prénom')
        nom = user_data.get('nom', 'Nom')
        email = user_data.get('email', 'email@example.com')
        telephone = user_data.get('telephone', '06 XX XX XX XX')
        ville_user = user_data.get('ville', 'Ville')
        
        poste = offer_data.get('titre', 'le poste')
        entreprise = offer_data.get('entreprise', "votre entreprise")
        ville_offre = offer_data.get('ville', '')
        
        competences = cv_data.get('competences_extraites', [])
        comp_str = ', '.join(competences[:5]) if competences else 'mes compétences'
        
        from datetime import date
        today = date.today().strftime("%d/%m/%Y")
        
        return f"""{prenom} {nom}
{ville_user}
{email}
{telephone}

{today}

Madame, Monsieur le Responsable Recrutement
{entreprise}
{ville_offre}

Objet : Candidature au poste de {poste}

Madame, Monsieur,

C'est avec un vif intérêt que je vous soumets ma candidature pour le poste de {poste} au sein de {entreprise}.

Mon parcours professionnel et mes compétences en {comp_str} correspondent parfaitement aux exigences de ce poste. J'ai développé une expertise solide qui me permet de contribuer efficacement à vos projets.

Je suis particulièrement attiré(e) par {entreprise} en raison de sa réputation d'excellence et de son engagement dans l'innovation. Rejoindre votre équipe représenterait pour moi une opportunité exceptionnelle de mettre mes compétences au service de vos objectifs.

Ma motivation, mon sens de l'adaptation et mon esprit d'équipe sont des atouts que je souhaiterais mettre à profit au sein de votre organisation. Je suis convaincu(e) de pouvoir apporter une réelle valeur ajoutée à votre équipe.

Je serais ravi(e) de vous rencontrer lors d'un entretien afin de vous exposer plus en détail mes motivations et mes compétences.

Dans cette attente, je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.

{prenom} {nom}"""
    
    def _get_fallback_questions(self, offer_data: Dict) -> list:
        """Questions de secours"""
        poste = offer_data.get('titre', 'ce poste')
        
        return [
            {
                "question": "Parlez-moi de vous et de votre parcours",
                "suggestion": "Présentez votre parcours en mettant l'accent sur les expériences pertinentes pour le poste."
            },
            {
                "question": f"Pourquoi souhaitez-vous rejoindre notre entreprise pour le poste de {poste} ?",
                "suggestion": "Montrez votre connaissance de l'entreprise et expliquez comment vos valeurs s'alignent."
            },
            {
                "question": "Quelles sont vos principales compétences pour ce poste ?",
                "suggestion": "Citez 3-4 compétences clés avec des exemples concrets de réalisations."
            },
            {
                "question": "Parlez-moi d'une situation difficile que vous avez surmontée",
                "suggestion": "Utilisez la méthode STAR: Situation, Tâche, Action, Résultat."
            },
            {
                "question": "Où vous voyez-vous dans 5 ans ?",
                "suggestion": "Montrez votre ambition tout en restant aligné avec les opportunités de l'entreprise."
            }
        ]

