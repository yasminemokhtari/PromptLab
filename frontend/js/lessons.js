const API_URL = "http" + String.fromCharCode(58,47,47) + "127.0.0.1:8000/api";

const params = new URLSearchParams(window.location.search);
const requestedLevel = (params.get("level") || "beginner").toLowerCase();

const levelNames = {
    beginner: "Beginner",
    advanced: "Advanced"
};

const level = levelNames[requestedLevel] || "Beginner";

const STORAGE_KEY = "promptlabCompletedLessons";

const LEARNER_ID_KEY = "promptlabLearnerId";

function getLearnerId() {
    let learnerId = localStorage.getItem(LEARNER_ID_KEY);

    if (!learnerId) {
        learnerId = window.crypto && window.crypto.randomUUID
            ? window.crypto.randomUUID()
            : "learner_" + Date.now() + "_" + Math.random().toString(36).slice(2);

        localStorage.setItem(LEARNER_ID_KEY, learnerId);
    }

    return learnerId;
}

const LEARNER_ID = getLearnerId();

async function sendAdaptiveAnswer(
    lessonId,
    questionIndex,
    isCorrect,
    responseTimeSeconds
) {
    try {
        const response = await fetch(`${API_URL}/adaptive/event`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                learner_id: LEARNER_ID,
                lesson_id: lessonId,
                question_index: questionIndex,
                is_correct: isCorrect,
                attempts: 1,
                response_time_seconds: responseTimeSeconds
            })
        });

        if (!response.ok) {
            throw new Error(`Adaptive API error: ${response.status}`);
        }

        const result = await response.json();
        console.info("Adaptive answer saved:", result);
    } catch (error) {
        console.warn("Could not save adaptive answer:", error);
    }
}


let lessons = [];
let currentIndex = 0;
let completedLessons = loadCompletedLessons();

const elements = {
    sidebar: document.getElementById("lesson-list"),
    title: document.getElementById("lesson-title"),
    description: document.getElementById("lesson-description"),
    label: document.getElementById("lesson-label"),
    content: document.getElementById("lesson-content"),
    progressNumber: document.getElementById("progress-number"),
    progressFill: document.getElementById("progress-fill"),
    progressText: document.getElementById("progress-text"),
    previous: document.getElementById("previous-btn"),
    next: document.getElementById("next-btn"),
    complete: document.getElementById("complete-btn"),
    status: document.getElementById("loading-status"),
    level: document.getElementById("current-level")
};

function loadCompletedLessons() {
    try {
        return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    } catch {
        return [];
    }
}

function saveCompletedLessons() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(completedLessons));
}

function createElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;

    return element;
}

async function initializeLessons() {
    elements.level.textContent = level.toUpperCase();
    elements.status.textContent = "Loading your lessons...";

    try {
        const response = await fetch(
            `${API_URL}/lessons?level=${encodeURIComponent(level)}`
        );

        if (!response.ok) {
            if (response.status === 404) {
                throw new Error("LEVEL_NOT_FOUND");
            }

            throw new Error("Unable to load lessons.");
        }

        const data = await response.json();
        lessons = data.lessons || [];

        if (!lessons.length) {
            throw new Error("NO_LESSONS");
        }

        elements.status.hidden = true;

        renderSidebar();
        renderLesson();
        updateProgress();

    } catch (error) {
        elements.status.hidden = false;

        if (error.message === "LEVEL_NOT_FOUND") {
            elements.status.textContent =
                "This learning path is not available yet. Please choose Beginner or Advanced.";
        } else {
            elements.status.textContent =
                "Unable to connect to PromptLab. Please check that the backend server is running on port 8000.";
        }

        elements.content.replaceChildren();
    }
}

function renderSidebar() {
    elements.sidebar.replaceChildren();

    lessons.forEach((lesson, index) => {
        const button = createElement(
            "button",
            "lesson-item",
            `${String(index + 1).padStart(2, "0")} · ${lesson.title}`
        );

        button.type = "button";

        if (index === currentIndex) {
            button.classList.add("active");
        }

        if (completedLessons.includes(lesson.id)) {
            button.classList.add("completed");
        }

        button.addEventListener("click", () => {
            currentIndex = index;
            renderLesson();
        });

        elements.sidebar.appendChild(button);
    });
}

function renderObjectives(objectives) {
    const section = createElement("section", "lesson-section");
    section.appendChild(createElement("h2", "", "Learning Objectives"));

    const list = createElement("ul", "objectives-list");

    objectives.forEach(objective => {
        list.appendChild(createElement("li", "", objective));
    });

    section.appendChild(list);
    elements.content.appendChild(section);
}

function renderSections(sections) {
    sections.forEach(sectionData => {
        const section = createElement("section", "lesson-section");

        section.appendChild(
            createElement("h2", "", sectionData.title)
        );

        const paragraph = createElement(
            "p",
            "lesson-section-content",
            sectionData.content
        );

        section.appendChild(paragraph);
        elements.content.appendChild(section);
    });
}

function renderActivity(activity) {
    if (!activity) return;

    const section = createElement("section", "lesson-section");
    section.appendChild(createElement("h2", "", "Interactive Practice"));

    const card = createElement("div", "lesson-example");
    card.appendChild(
        createElement("h3", "", activity.title || "Practice Activity")
    );

    card.appendChild(
        createElement("p", "", activity.instruction || "Complete the activity below.")
    );

    if (activity.weak_prompt) {
        const weak = createElement("div", "prompt-example");
        weak.appendChild(
            createElement("span", "example-label", "STARTING PROMPT")
        );
        weak.appendChild(createElement("p", "", activity.weak_prompt));
        card.appendChild(weak);
    }

    const responseLabel = createElement("label", "", "Your improved prompt");
    responseLabel.style.display = "block";
    responseLabel.style.marginTop = "22px";
    responseLabel.style.fontWeight = "600";

    const textarea = document.createElement("textarea");
    textarea.className = "activity-response";
    textarea.placeholder =
        "Write your own answer here. Try to apply what you learned...";
    textarea.rows = 7;
    textarea.setAttribute("aria-label", "Your activity response");

    const wordCount = createElement("p", "activity-word-count", "0 words");
    const feedback = createElement("div", "activity-feedback");
    feedback.hidden = true;

    textarea.addEventListener("input", () => {
        const words = textarea.value.trim()
            ? textarea.value.trim().split(/\s+/).length
            : 0;
        wordCount.textContent = `${words} words`;
    });

    const checkButton = createElement(
        "button",
        "activity-check-btn",
        "Check my work"
    );
    checkButton.type = "button";

    checkButton.addEventListener("click", () => {
        const answer = textarea.value.trim();
        feedback.hidden = false;

        if (!answer) {
            feedback.className = "activity-feedback incomplete";
            feedback.textContent =
                "Write your answer first. Then check it against the lesson objectives.";
            return;
        }

        if (answer.length < 40) {
            feedback.className = "activity-feedback incomplete";
            feedback.textContent =
                "Good start! Add more detail to make your instructions clearer and more specific.";
            return;
        }

        feedback.className = "activity-feedback ready";
        feedback.textContent =
            "Your draft is ready for review. Compare it with the lesson concepts and the example solution below. This is a guided self-check, not an automatic AI grade.";
    });

    card.appendChild(responseLabel);
    card.appendChild(textarea);
    card.appendChild(wordCount);
    card.appendChild(checkButton);
    card.appendChild(feedback);

    const solution = activity.example_solution || activity.improved_prompt;

    if (solution) {
        const solutionButton = createElement(
            "button",
            "activity-solution-btn",
            "Show example solution"
        );
        solutionButton.type = "button";

        const solutionBox = createElement("div", "activity-solution");
        solutionBox.hidden = true;
        solutionBox.appendChild(
            createElement("h3", "", "Example Solution")
        );
        solutionBox.appendChild(
            createElement("p", "", solution)
        );

        solutionButton.addEventListener("click", () => {
            solutionBox.hidden = !solutionBox.hidden;
            solutionButton.textContent = solutionBox.hidden
                ? "Show example solution"
                : "Hide example solution";
        });

        card.appendChild(solutionButton);
        card.appendChild(solutionBox);
    }

    section.appendChild(card);
    elements.content.appendChild(section);
}

function renderQuiz(questions) {
    if (!questions || !questions.length) return;

    const lessonId = lessons[currentIndex].id;
    const section = createElement("section", "lesson-section");

    section.appendChild(createElement("h2", "", "Knowledge Check"));
    section.appendChild(
        createElement("p", "", "Test your understanding of this lesson.")
    );

    let answers = {};

    questions.forEach((question, questionIndex) => {
        const card = createElement("div", "quiz-card");

        card.appendChild(
            createElement("h3", "", `Question ${questionIndex + 1}`)
        );
        card.appendChild(
            createElement("p", "quiz-question", question.question)
        );

        const optionsContainer = createElement("div", "quiz-options");
        const groupName = `question-${questionIndex}`;

        question.options.forEach((option, optionIndex) => {
            const label = createElement("label", "quiz-option");
            const radio = document.createElement("input");

            radio.type = "radio";
            radio.name = groupName;
            radio.value = optionIndex;

            label.appendChild(radio);
            label.appendChild(createElement("span", "", option));
            optionsContainer.appendChild(label);
        });

        const checkButton = createElement(
            "button",
            "quiz-check-btn",
            "Check answer"
        );

        checkButton.type = "button";

        const feedback = createElement("div", "quiz-feedback");
        feedback.hidden = true;

        const questionStartedAt = Date.now();

        checkButton.addEventListener("click", () => {
            const selected = card.querySelector(
                `input[name="${groupName}"]:checked`
            );

            if (!selected) {
                feedback.hidden = false;
                feedback.className = "quiz-feedback incorrect";
                feedback.textContent = "Please select an answer first.";
                return;
            }

            const selectedAnswer = Number(selected.value);
            const isCorrect = selectedAnswer === question.answer;

            if (!(questionIndex in answers)) {
                answers[questionIndex] = isCorrect;

                const responseTimeSeconds = Math.max(
                    0,
                    (Date.now() - questionStartedAt) / 1000
                );

                sendAdaptiveAnswer(
                    lessonId,
                    questionIndex,
                    isCorrect,
                    responseTimeSeconds
                );
            }

            feedback.hidden = false;
            feedback.className = isCorrect
                ? "quiz-feedback correct"
                : "quiz-feedback incorrect";

            feedback.textContent =
                (isCorrect ? "Correct! " : "Not quite. ") +
                question.explanation;

            if (Object.keys(answers).length === questions.length) {
                const correctCount = Object.values(answers).filter(Boolean).length;

                window.PromptLabProgress.recordQuiz(
                    lessonId,
                    lessons[currentIndex].title,
                    correctCount,
                    questions.length
                );

                checkButton.textContent = "Answer checked";
            }
        });

        card.appendChild(optionsContainer);
        card.appendChild(checkButton);
        card.appendChild(feedback);
        section.appendChild(card);
    });

    elements.content.appendChild(section);
}


function renderLesson() {
    const lesson = lessons[currentIndex];

    if (!lesson) return;

    elements.title.textContent = lesson.title;
    elements.description.textContent = lesson.description;

    elements.label.textContent =
        `${level.toUpperCase()} PATH · LESSON ${String(currentIndex + 1).padStart(2, "0")}`;

    elements.content.replaceChildren();

    if (lesson.id === "beginner_1") {
        // New integrated visual lesson with Ava narration
        const animationFrame = document.createElement("iframe");
        animationFrame.src = "../animations/lesson1/new_animation/index.html";
        animationFrame.title = "PromptLab - Interactive Prompt Engineering with Ava";
        animationFrame.className = "lesson-animation-frame";
        animationFrame.allow = "autoplay; clipboard-write";
        animationFrame.loading = "eager";
        elements.content.appendChild(animationFrame);
    }

    if (lesson.id === "beginner_2") {
        const animationFrame = document.createElement("iframe");
        animationFrame.src = "../animations/lesson2/index.html";
        animationFrame.title = "Nova - Building an Effective Prompt";
        animationFrame.className = "lesson-animation-frame";
        animationFrame.allow = "autoplay";
        animationFrame.loading = "eager";
        elements.content.appendChild(animationFrame);
    }

    if (lesson.objectives) {
        renderObjectives(lesson.objectives);
    }

    if (lesson.sections) {
        renderSections(lesson.sections);
    }

    renderActivity(lesson.activity);
    renderQuiz(lesson.quiz);

    if (lesson.source) {
        const source = createElement("div", "lesson-source");
        source.textContent = `Source: ${lesson.source}`;
        elements.content.appendChild(source);
    }

    elements.previous.disabled = currentIndex === 0;

    elements.next.textContent =
        currentIndex === lessons.length - 1
            ? "Finish path →"
            : "Next lesson →";

    const isCompleted = completedLessons.includes(lesson.id);

    elements.complete.textContent = isCompleted
        ? "✓ Lesson completed"
        : "Mark as complete";

    elements.complete.classList.toggle("is-completed", isCompleted);

    renderSidebar();
    updateProgress();

    window.scrollTo({ top: 0, behavior: "smooth" });
}

function updateProgress() {
    const completedCount = lessons.filter(lesson =>
        completedLessons.includes(lesson.id)
    ).length;

    const percentage = Math.round(
        (completedCount / lessons.length) * 100
    );

    elements.progressNumber.textContent = `${percentage}%`;
    elements.progressFill.style.width = `${percentage}%`;

    elements.progressText.textContent =
        `${completedCount} of ${lessons.length} lessons completed`;
}

elements.previous.addEventListener("click", () => {
    if (currentIndex > 0) {
        currentIndex--;
        renderLesson();
    }
});

elements.next.addEventListener("click", () => {
    if (currentIndex < lessons.length - 1) {
        currentIndex++;
        renderLesson();
    } else {
        elements.status.hidden = false;
        elements.status.textContent =
            "Congratulations! You have reached the end of this learning path.";
    }
});

elements.complete.addEventListener("click", () => {
    const lesson = lessons[currentIndex];
    if (!lesson) return;

    const isCompleted = completedLessons.includes(lesson.id);

    if (isCompleted) {
        completedLessons = completedLessons.filter(
            id => id !== lesson.id
        );
    } else {
        completedLessons.push(lesson.id);
    }

    saveCompletedLessons();

    window.PromptLabProgress.markLesson(
        lesson.id,
        lesson.title,
        !isCompleted
    );

    renderLesson();
});

initializeLessons();
