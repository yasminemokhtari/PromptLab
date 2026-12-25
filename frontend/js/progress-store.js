
(function () {
    "use strict";

    const STORAGE_KEY = "promptlabLearningProgress";
    const LEGACY_KEY = "promptlabCompletedLessons";

    function load() {
        try {
            const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));

            if (saved && typeof saved === "object") {
                return {
                    completedLessons: Array.isArray(saved.completedLessons)
                        ? saved.completedLessons : [],
                    quizzes: saved.quizzes && typeof saved.quizzes === "object"
                        ? saved.quizzes : {},
                    activities: Array.isArray(saved.activities)
                        ? saved.activities : []
                };
            }
        } catch (error) {
            console.warn("Could not load PromptLab progress:", error);
        }

        // Migrate lessons already completed by the previous version.
        let oldCompleted = [];

        try {
            oldCompleted = JSON.parse(localStorage.getItem(LEGACY_KEY)) || [];
        } catch (error) {
            console.warn("Could not migrate previous progress:", error);
        }

        return {
            completedLessons: Array.isArray(oldCompleted) ? oldCompleted : [],
            quizzes: {},
            activities: []
        };
    }

    let data = load();

    function save() {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(data));

        // Keep the previous key in sync for compatibility.
        localStorage.setItem(
            LEGACY_KEY,
            JSON.stringify(data.completedLessons)
        );
    }

    function addActivity(activity) {
        const existingIndex = data.activities.findIndex(
            item => item.id === activity.id
        );

        if (existingIndex >= 0) {
            data.activities[existingIndex] = activity;
        } else {
            data.activities.push(activity);
        }

        // Keep the activity history reasonably small.
        data.activities = data.activities.slice(-50);
    }

    function markLesson(lessonId, title, completed) {
        if (completed) {
            if (!data.completedLessons.includes(lessonId)) {
                data.completedLessons.push(lessonId);
            }

            addActivity({
                id: "lesson-" + lessonId,
                type: "lesson",
                title: title,
                date: new Date().toLocaleDateString()
            });
        } else {
            data.completedLessons = data.completedLessons.filter(
                id => id !== lessonId
            );

            data.activities = data.activities.filter(
                item => item.id !== "lesson-" + lessonId
            );
        }

        save();
    }

    function recordQuiz(lessonId, title, correct, total) {
        if (!total || total < 1) return;

        const score = Math.round((correct / total) * 100);

        data.quizzes[lessonId] = {
            title: title,
            correct: correct,
            total: total,
            score: score,
            date: new Date().toLocaleDateString()
        };

        addActivity({
            id: "quiz-" + lessonId,
            type: "quiz",
            title: title + " — Knowledge Check",
            score: score,
            date: new Date().toLocaleDateString()
        });

        save();
    }

    function getSummary() {
        const beginnerIds = [
            "beginner_1", "beginner_2", "beginner_3", "beginner_4"
        ];

        const advancedIds = [
            "advanced_1", "advanced_2", "advanced_3", "advanced_4"
        ];

        const beginnerCompleted = beginnerIds.filter(
            id => data.completedLessons.includes(id)
        ).length;

        const advancedCompleted = advancedIds.filter(
            id => data.completedLessons.includes(id)
        ).length;

        const scores = Object.values(data.quizzes).map(
            quiz => quiz.score
        );

        const average = scores.length
            ? Math.round(scores.reduce((sum, score) => sum + score, 0) / scores.length)
            : null;

        return {
            lessons: data.completedLessons.length,
            quizzes: Object.keys(data.quizzes).length,
            scores: scores,
            average: average,
            activities: data.activities,
            levels: {
                beginner: Math.round((beginnerCompleted / beginnerIds.length) * 100),
                intermediate: 0,
                advanced: Math.round((advancedCompleted / advancedIds.length) * 100)
            }
        };
    }

    function reset() {
        data = {
            completedLessons: [],
            quizzes: {},
            activities: []
        };
        save();
    }

    save();

    window.PromptLabProgress = {
        markLesson: markLesson,
        recordQuiz: recordQuiz,
        getSummary: getSummary,
        reset: reset
    };
})();
