# Installation de Tesseract OCR pour Windows

## Problème
Le système détecte que votre PDF est scanné (image) et nécessite OCR, mais Tesseract OCR n'est pas installé.

## Solution : Installer Tesseract OCR

### Option 1 : Installation via l'installateur Windows (Recommandé)

1. **Télécharger Tesseract OCR :**
   - Allez sur : https://github.com/UB-Mannheim/tesseract/wiki
   - Téléchargez la dernière version pour Windows (ex: `tesseract-ocr-w64-setup-5.x.x.exe`)

2. **Installer Tesseract :**
   - Exécutez l'installateur
   - **IMPORTANT** : Cochez l'option "Add to PATH" pendant l'installation
   - Ou notez le chemin d'installation (par défaut : `C:\Program Files\Tesseract-OCR`)

3. **Vérifier l'installation :**
   ```powershell
   tesseract --version
   ```

4. **Si Tesseract n'est pas dans le PATH :**
   - Ajoutez `C:\Program Files\Tesseract-OCR` au PATH Windows
   - Ou configurez le chemin dans le code (voir Option 2)

### Option 2 : Configuration manuelle du chemin

Si Tesseract est installé mais pas dans le PATH, ajoutez ce code au début de `backend/app/services/cv_extractor_v3.py` :

```python
import pytesseract

# Définir le chemin de Tesseract manuellement
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Option 3 : Installation via Chocolatey

Si vous avez Chocolatey installé :

```powershell
choco install tesseract
```

## Installation des langues

Pour une meilleure reconnaissance du français et de l'anglais :

1. Pendant l'installation, sélectionnez les langues :
   - `fra` (Français)
   - `eng` (Anglais)

2. Ou téléchargez les fichiers de langue depuis :
   - https://github.com/tesseract-ocr/tessdata

## Vérification

Après l'installation, redémarrez le serveur backend et testez avec un CV scanné.

```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

## Note importante

- **Poppler** est aussi requis pour `pdf2image` (déjà installé)
- Si vous voyez une erreur concernant Poppler, suivez les instructions dans les logs

