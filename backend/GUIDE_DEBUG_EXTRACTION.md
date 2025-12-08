# Guide de débogage - Extraction CV

## Problème
Les champs `nom_complet`, `email_cv`, `telephone_cv`, `ville`, `competences_extraites` et `contenu_texte` sont null/vides après l'upload.

## Vérifications

### 1. Vérifier que le serveur démarre
```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

Vous devriez voir :
- `🚀 SmartHire API Started`
- `📁 Répertoire d'upload configuré: ...`

### 2. Tester l'extraction directement
```powershell
python test_cv_extraction_direct.py
```

Si ça fonctionne, l'extracteur est OK.

### 3. Uploader un CV et vérifier les logs

Lors de l'upload, vous devriez voir dans les logs du serveur :

1. **Sauvegarde du fichier :**
   - `📁 Sauvegarde du fichier: ...`
   - `✅ Fichier sauvegardé: ...`
   - `📊 Taille du fichier sauvegardé: ... bytes`

2. **Extraction :**
   - `🔍 Début de l'extraction du CV: ...`
   - `✅ Fichier trouvé, taille: ... bytes`
   - `🔄 Appel de extractor_v3.extract_from_file(...)`
   - `✅ Extraction terminée. Type de résultat: ...`
   - `🔍 Contenu complet du résultat d'extraction: ...`

3. **Données nettoyées :**
   - `🧹 Données nettoyées: ...`
   - `📊 Données extraites: ...`

4. **Sauvegarde :**
   - `💾 Sauvegarde dans la base de données: ...`
   - `✅ CV sauvegardé avec ID: ...`
   - `📋 Vérification après sauvegarde en base de données: ...`

### 4. Si vous voyez une erreur

Si vous voyez `❌ ERREUR CRITIQUE lors de l'extraction du CV: ...`, vérifiez :
- Le fichier PDF est-il valide ?
- Le chemin du fichier est-il correct ?
- Y a-t-il des permissions d'écriture ?

### 5. Si l'extraction fonctionne mais les données sont null

Vérifiez :
- Les logs montrent-ils que les données sont extraites ?
- Les données sont-elles bien sauvegardées dans la base ?
- Y a-t-il une erreur lors de la sauvegarde ?

## Solution rapide

Si l'extraction ne fonctionne toujours pas, essayez :

1. Redémarrer le serveur backend
2. Vérifier que le fichier PDF est valide
3. Vérifier les logs du serveur pour voir l'erreur exacte
4. Tester avec un autre fichier PDF

