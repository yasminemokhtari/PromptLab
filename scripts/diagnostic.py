
DIAGNOSTIC_QUESTIONS = [
    {
        "id": 1,
        "theme": "Fondamentaux",
        "question": "Qu'est-ce que le Prompt Engineering ?",
        "options": [
            "La programmation interne d'un modèle IA",
            "L'art de concevoir et améliorer des instructions pour guider une IA",
            "La création d'une base de données",
            "Une technique de compression de fichiers",
        ],
        "answer": 1,
        "explanation": "Le Prompt Engineering consiste à concevoir et améliorer les instructions données à une IA pour obtenir des résultats pertinents."
    },
    {
        "id": 2,
        "theme": "Fondamentaux",
        "question": "Pourquoi le contexte est-il important dans un prompt ?",
        "options": [
            "Pour augmenter automatiquement la vitesse du modèle",
            "Pour donner à l'IA les informations nécessaires à la compréhension de la demande",
            "Pour supprimer toutes les erreurs",
            "Pour remplacer la tâche demandée",
        ],
        "answer": 1,
        "explanation": "Le contexte précise la situation, le public, le domaine et les informations utiles à la tâche."
    },
    {
        "id": 3,
        "theme": "Structure",
        "question": "Quel élément précise ce que l'IA doit accomplir ?",
        "options": [
            "Le rôle",
            "Le format",
            "La tâche",
            "Le contexte",
        ],
        "answer": 2,
        "explanation": "La tâche décrit précisément l'action que l'IA doit effectuer."
    },
    {
        "id": 4,
        "theme": "Structure",
        "question": "Quel est l'intérêt de préciser le format de sortie ?",
        "options": [
            "Contrôler la présentation de la réponse",
            "Changer le modèle utilisé",
            "Garantir une réponse toujours exacte",
            "Éviter de fournir un contexte",
        ],
        "answer": 0,
        "explanation": "Le format définit la forme attendue : tableau, liste, paragraphe, code, etc."
    },
    {
        "id": 5,
        "theme": "Techniques",
        "question": "Que signifie le Few-shot prompting ?",
        "options": [
            "Demander une réponse très courte",
            "Fournir quelques exemples pour guider le modèle",
            "Utiliser plusieurs modèles simultanément",
            "Supprimer les exemples du prompt",
        ],
        "answer": 1,
        "explanation": "Le Few-shot prompting consiste à présenter quelques exemples d'entrée et de sortie pour orienter la réponse."
    },
    {
        "id": 6,
        "theme": "Techniques",
        "question": "Pourquoi décomposer une tâche complexe en plusieurs étapes ?",
        "options": [
            "Pour rendre la demande plus vague",
            "Pour éviter toute intervention humaine",
            "Pour faciliter le traitement et structurer le raisonnement",
            "Pour supprimer les contraintes",
        ],
        "answer": 2,
        "explanation": "La décomposition transforme une tâche complexe en étapes plus simples et plus faciles à traiter."
    },
    {
        "id": 7,
        "theme": "Amélioration",
        "question": "Une réponse générée est trop générale. Quelle est la meilleure réaction ?",
        "options": [
            "Abandonner immédiatement",
            "Ajouter des précisions, des contraintes et des critères de réussite",
            "Supprimer le contexte",
            "Répéter exactement le même prompt",
        ],
        "answer": 1,
        "explanation": "L'itération permet d'améliorer progressivement le prompt en fonction des résultats obtenus."
    },
    {
        "id": 8,
        "theme": "Amélioration",
        "question": "Comment évaluer efficacement la qualité d'une réponse IA ?",
        "options": [
            "Se baser uniquement sur sa longueur",
            "Vérifier si elle respecte l'objectif, les contraintes et les critères définis",
            "Considérer toute réponse comme correcte",
            "Se baser uniquement sur sa présentation",
        ],
        "answer": 1,
        "explanation": "Une réponse doit être vérifiée selon des critères explicites liés à l'objectif et aux contraintes."
    },
]


def evaluate_diagnostic(answers):
    total = len(DIAGNOSTIC_QUESTIONS)
    correct = 0
    themes = {}

    for question in DIAGNOSTIC_QUESTIONS:
        theme = question["theme"]
        themes.setdefault(theme, {"correct": 0, "total": 0})

        themes[theme]["total"] += 1

        if answers.get(question["id"]) == question["answer"]:
            correct += 1
            themes[theme]["correct"] += 1

    score = round((correct / total) * 100)

    if score < 40:
        level = "Débutant"
        description = "Tu dois consolider les fondamentaux du Prompt Engineering."
    elif score < 75:
        level = "Intermédiaire"
        description = "Tu maîtrises certaines bases, mais plusieurs techniques méritent d'être approfondies."
    else:
        level = "Avancé"
        description = "Tu possèdes de bonnes bases. Tu peux approfondir les techniques avancées et leur application."

    strengths = []
    weaknesses = []

    for theme, result in themes.items():
        ratio = result["correct"] / result["total"]

        if ratio >= 0.75:
            strengths.append(theme)
        else:
            weaknesses.append(theme)

    return {
        "score": score,
        "correct": correct,
        "total": total,
        "level": level,
        "description": description,
        "themes": themes,
        "strengths": strengths,
        "weaknesses": weaknesses,
    }
