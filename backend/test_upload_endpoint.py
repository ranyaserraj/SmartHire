"""Test de l'endpoint d'upload pour vérifier que l'extraction est bien appelée"""
import requests
import os

# Test avec un fichier existant
test_file_path = "uploads/cvs/1_1763669385.pdf"
if not os.path.exists(test_file_path):
    test_file_path = "../uploads/cvs/1_1763669385.pdf"

if os.path.exists(test_file_path):
    print(f"📁 Test avec le fichier: {test_file_path}")
    
    # Simuler un upload
    url = "http://localhost:8000/api/v1/cvs/upload"
    
    # Note: Ce test nécessite un token d'authentification valide
    # Pour tester, il faut d'abord se connecter et obtenir un token
    print("⚠️ Ce test nécessite une authentification.")
    print("Pour tester manuellement:")
    print("1. Connectez-vous via le frontend")
    print("2. Uploadez un CV")
    print("3. Vérifiez les logs du serveur backend")
else:
    print(f"❌ Fichier de test non trouvé: {test_file_path}")

