# 🔊 Synthèse Vocale - Questions Lues Automatiquement

## 🎉 Nouvelle Fonctionnalité

Les questions d'entretien sont maintenant **lues automatiquement** à voix haute pour rendre l'expérience plus interactive et immersive !

---

## ✨ Fonctionnalités

### 🔊 Lecture Automatique
- **Lecture automatique** de chaque question dès qu'elle s'affiche
- **Voix française** naturelle
- **Badge animé** pendant la lecture
- **Bouton "Réécouter"** pour relire la question
- **Bouton "Arrêter"** pour stopper la lecture

### 🎯 Expérience Interactive
```
1. Question s'affiche
2. 🔊 Question lue automatiquement (0.5s après)
3. Candidat écoute
4. Candidat peut réécouter si besoin
5. Candidat répond vocalement
6. Question suivante → Répéter
```

---

## 🛠️ Implémentation

### 1. Nouveau Hook : `useSpeechSynthesis`

**Fichier :** `hooks/useSpeechSynthesis.ts`

```typescript
export function useSpeechSynthesis() {
  const speak = (text: string) => {
    // Utilise Web Speech API (GRATUIT)
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = "fr-FR"
    utterance.rate = 0.9 // Vitesse légèrement ralentie
    window.speechSynthesis.speak(utterance)
  }
  
  const stop = () => {
    window.speechSynthesis.cancel()
  }
  
  return { speak, stop, isSpeaking, isSupported }
}
```

**Fonctionnalités :**
- ✅ Lecture de texte en français
- ✅ Contrôle de la vitesse (0.9x)
- ✅ Arrêt de la lecture
- ✅ Détection du support navigateur
- ✅ Sélection automatique de voix française

### 2. Intégration dans la Page

**Fichier :** `app/dashboard/interview-simulation/page.tsx`

```typescript
// Import du hook
const { speak, stop: stopSpeaking, isSpeaking } = useSpeechSynthesis()

// Lecture automatique quand la question change
useEffect(() => {
  if (sessionData && currentQuestionIndex >= 0) {
    const currentQuestion = sessionData.questions[currentQuestionIndex]
    if (currentQuestion) {
      setTimeout(() => {
        speak(currentQuestion.question_text)
      }, 500) // Délai de 0.5s
    }
  }
}, [currentQuestionIndex, sessionData])
```

### 3. Interface Utilisateur

**Badge de lecture :**
```tsx
{isSpeaking && (
  <Badge className="bg-blue-100 text-blue-700 animate-pulse">
    <Volume2 className="h-3 w-3 mr-1" />
    Lecture en cours...
  </Badge>
)}
```

**Boutons de contrôle :**
```tsx
{isSpeaking ? (
  <Button onClick={stopSpeaking}>
    <VolumeX /> Arrêter la lecture
  </Button>
) : (
  <Button onClick={() => speak(question)}>
    <Volume2 /> Réécouter
  </Button>
)}
```

---

## 🎬 Flux Utilisateur

### Avant (Sans synthèse vocale)
```
1. Question s'affiche
2. Candidat lit la question
3. Candidat réfléchit
4. Candidat répond vocalement
```

### Après (Avec synthèse vocale) ✨
```
1. Question s'affiche
2. 🔊 Question lue automatiquement
3. Badge "Lecture en cours..." apparaît
4. Candidat écoute attentivement
5. Candidat peut réécouter si besoin
6. Candidat répond vocalement
```

**Expérience beaucoup plus interactive ! 🎯**

---

## 🌐 Compatibilité

| Navigateur | Support | Qualité Voix |
|------------|---------|--------------|
| **Chrome** | ✅ Excellent | ⭐⭐⭐⭐⭐ |
| **Edge** | ✅ Excellent | ⭐⭐⭐⭐⭐ |
| **Safari** | ✅ Très bon | ⭐⭐⭐⭐ |
| **Firefox** | ✅ Bon | ⭐⭐⭐ |

> Chrome et Edge ont les meilleures voix françaises (très naturelles)

---

## 💰 Coûts

| Service | Coût |
|---------|------|
| Web Speech API (Reconnaissance) | **GRATUIT** ✅ |
| Web Speech API (Synthèse) | **GRATUIT** ✅ |
| Ollama (Évaluation) | **GRATUIT** ✅ |
| **TOTAL** | **0€ / 0$ / 0 MAD** 🎉 |

**100% gratuit, entièrement côté client !**

---

## 🎨 Interface Mise à Jour

### Question avec Lecture

```
┌─────────────────────────────────────────────────────────┐
│  Question 1                    🟢 Intermédiaire         │
│                                🔊 Lecture en cours...    │
│  Compétence: React                                      │
│                                                          │
│  ┌───────────────────────────────────────────────────┐ │
│  │ Parlez-moi de votre expérience avec React...     │ │
│  │                                                    │ │
│  │                    [🔇 Arrêter la lecture]        │ │
│  └───────────────────────────────────────────────────┘ │
│                                                          │
│              ┌──────────────────────────┐               │
│              │  🎤 Commencer à répondre │               │
│              └──────────────────────────┘               │
└─────────────────────────────────────────────────────────┘
```

### Après Lecture

```
┌─────────────────────────────────────────────────────────┐
│  Question 1                    🟢 Intermédiaire         │
│  Compétence: React                                      │
│                                                          │
│  ┌───────────────────────────────────────────────────┐ │
│  │ Parlez-moi de votre expérience avec React...     │ │
│  │                                                    │ │
│  │                    [🔊 Réécouter]                 │ │
│  └───────────────────────────────────────────────────┘ │
│                                                          │
│              ┌──────────────────────────┐               │
│              │  🎤 Commencer à répondre │               │
│              └──────────────────────────┘               │
└─────────────────────────────────────────────────────────┘
```

---

## 🔧 Configuration

### Aucune configuration nécessaire !

La synthèse vocale fonctionne **immédiatement** :
- ✅ Pas de clé API
- ✅ Pas d'installation
- ✅ Pas de configuration
- ✅ Juste un navigateur moderne

### Personnalisation (Optionnel)

Si vous voulez ajuster la voix :

```typescript
// Dans useSpeechSynthesis.ts
utterance.rate = 0.9  // Vitesse (0.1-10, 1=normal)
utterance.pitch = 1.0 // Tonalité (0-2, 1=normal)
utterance.volume = 1.0 // Volume (0-1, 1=max)
```

---

## 🎯 Avantages

### Pour les Candidats

✅ **Plus immersif** - Comme un vrai entretien  
✅ **Plus accessible** - Aide les candidats dyslexiques  
✅ **Plus naturel** - Conversation bidirectionnelle  
✅ **Moins de fatigue** - Pas besoin de lire constamment  
✅ **Meilleure concentration** - Focus sur la réponse  

### Pour le Système

✅ **100% gratuit** - Web Speech API  
✅ **Pas de serveur** - Tout côté client  
✅ **Pas de latence** - Instantané  
✅ **Multi-langues** - Français, anglais, arabe, etc.  

---

## 🐛 Dépannage

### ❌ "Pas de son"

**Causes possibles :**
- Volume du système à 0
- Onglet en sourdine
- Navigateur non supporté

**Solutions :**
1. Vérifier le volume système
2. Vérifier que l'onglet n'est pas en sourdine
3. Utiliser Chrome ou Edge

### ❌ "Voix robotique"

**Cause :** Voix par défaut du système

**Solution :** Chrome et Edge ont les meilleures voix françaises naturelles

### ❌ "Lecture trop rapide/lente"

**Solution :** Ajuster `utterance.rate` dans `useSpeechSynthesis.ts`

```typescript
utterance.rate = 0.8  // Plus lent
utterance.rate = 1.0  // Normal
utterance.rate = 1.2  // Plus rapide
```

---

## 📊 Comparaison

### Avant vs Après

| Aspect | Sans Synthèse | Avec Synthèse ✨ |
|--------|---------------|------------------|
| **Immersion** | 🟡 Moyenne | 🟢 Excellente |
| **Accessibilité** | 🟡 Limitée | 🟢 Améliorée |
| **Expérience** | 🟡 Basique | 🟢 Interactive |
| **Coût** | 0€ | 0€ |
| **Setup** | Aucun | Aucun |

---

## 🚀 Prochaines Améliorations (Optionnel)

### Court Terme
- [ ] Sélecteur de voix (masculine/féminine)
- [ ] Contrôle de vitesse dans l'UI
- [ ] Sous-titres pendant la lecture
- [ ] Animation de bouche qui parle

### Moyen Terme
- [ ] Support multi-langues (anglais, arabe)
- [ ] Voix personnalisées par secteur
- [ ] Intonation adaptée au type de question
- [ ] Feedback audio après chaque réponse

---

## ✅ Résumé

### Ce qui a été ajouté :

✅ **Hook `useSpeechSynthesis`** - Synthèse vocale  
✅ **Lecture automatique** des questions  
✅ **Badge animé** pendant la lecture  
✅ **Bouton "Réécouter"** pour relire  
✅ **Bouton "Arrêter"** pour stopper  
✅ **100% gratuit** avec Web Speech API  

### Résultat :

**Entretien beaucoup plus interactif et immersif ! 🎉**

Le candidat :
1. 👂 **Écoute** la question
2. 🗣️ **Répond** vocalement
3. 📊 **Reçoit** l'évaluation

**Expérience complètement vocale et naturelle ! 🚀**

---

## 🎯 Prêt à Tester !

1. Relancer le frontend : `npm run dev`
2. Aller sur http://localhost:3000/dashboard
3. Cliquer sur "S'entraîner"
4. **Écouter la question être lue automatiquement ! 🔊**
5. Répondre vocalement
6. Profiter de l'expérience interactive !

**L'entretien est maintenant 100% vocal et immersif ! 🎉**

