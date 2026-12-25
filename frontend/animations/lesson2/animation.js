"use strict";

// ============================================================
// PROMPTLAB — LESSON 2
// Building an Effective Prompt
// Nova's interactive learning experience
// ============================================================

const $ = (id) => document.getElementById(id);

const introScene = $("introScene");
const lessonScene = $("lessonScene");
const sceneTitle = $("sceneTitle");
const sceneSubtitle = $("sceneSubtitle");
const novaSpeech = $("novaSpeech");
const visualContent = $("visualContent");
const explanationArea = $("explanationArea");
const interactionArea = $("interactionArea");
const nextButton = $("nextButton");
const replayButton = $("replayButton");
const presenterAvatar = $("novaPresenterAvatar");

let currentStep = 0;
let answered = false;
let speechPaused = false;
let speechEnabled = true;
let speechTimer = null;

const scenes = [
    {
        title: "The Four Pillars",
        subtitle: "Four essential elements make instructions clearer.",
        narration:
            "Welcome back! Today, we are going to discover how to build an effective prompt. Every strong prompt starts with four essential pillars: role, context, task, and format.",
        explanation:
            "ROLE defines the expertise. CONTEXT explains the situation. TASK describes the action. FORMAT specifies how the answer should look.",
        visual: "pillars"
    },
    {
        title: "Build a Prompt",
        subtitle: "Let's construct a clear instruction step by step.",
        narration:
            "Imagine that you want artificial intelligence to explain vaccines to high-school students. Instead of asking a vague question, let's build a structured prompt together.",
        explanation:
            "Each component adds useful information. Together, they help the AI understand the expected response.",
        visual: "build"
    },
    {
        title: "Constraints & Success Criteria",
        subtitle: "Set boundaries and define what a good answer means.",
        narration:
            "A good prompt can also include constraints. You can specify a maximum length, a tone, required information, or facts that must not be invented. Success criteria help you evaluate the final answer.",
        explanation:
            "Constraints define the boundaries of the response. Success criteria describe how you will judge its quality.",
        visual: "constraints"
    },
    {
        title: "The Seven-Part Template",
        subtitle: "A reusable structure for more advanced prompts.",
        narration:
            "Now let's explore a reusable template. It includes role, context, input, task, constraints, format, and criteria. Remember: you do not need every component for every prompt. Choose the ones that are useful.",
        explanation:
            "Use this template as a guide, not as a rigid rule. A simple task may need only two or three components.",
        visual: "template"
    },
    {
        title: "Your Turn!",
        subtitle: "Transform a vague request into a structured prompt.",
        narration:
            "It's your turn! Imagine someone asks an AI: Make me a study plan. Which improvement gives the AI the clearest instructions? Think about role, context, task, and format.",
        explanation:
            "A more effective prompt describes who the AI should be, the student's situation, the requested action, and the expected output.",
        visual: "exercise"
    }
];

// ============================================================
// AUDIO — Browser speech synthesis
// ============================================================

function stopSpeech() {
    if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
    }
    speechPaused = false;
    updateAudioButton();
}

function speak(text) {
    stopSpeech();

    if (!speechEnabled || !("speechSynthesis" in window)) {
        return;
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-US";
    utterance.rate = 0.92;
    utterance.pitch = 1.05;

    const voices = window.speechSynthesis.getVoices();
    const englishVoice = voices.find(v =>
        v.lang.toLowerCase().startsWith("en") &&
        /female|samantha|ava|victoria|karen/i.test(v.name)
    ) || voices.find(v =>
        v.lang.toLowerCase().startsWith("en")
    );

    if (englishVoice) {
        utterance.voice = englishVoice;
    }

    utterance.onend = () => {
        speechPaused = false;
        updateAudioButton();
    };

    window.speechSynthesis.speak(utterance);
}

function updateAudioButton() {
    const button = $("audioButton");
    if (!button) return;

    button.textContent = speechPaused ? "▶ Resume voice" : "Ⅱ Pause voice";
}

function toggleSpeech() {
    if (!("speechSynthesis" in window)) return;

    if (window.speechSynthesis.speaking && !window.speechSynthesis.paused) {
        window.speechSynthesis.pause();
        speechPaused = true;
    } else if (window.speechSynthesis.paused) {
        window.speechSynthesis.resume();
        speechPaused = false;
    } else {
        speak(scenes[currentStep].narration);
    }

    updateAudioButton();
}

// ============================================================
// ANIMATION HELPERS
// ============================================================

function animateElements(selector, delay = 180) {
    const elements = visualContent.querySelectorAll(selector);

    elements.forEach((element, index) => {
        setTimeout(() => {
            element.classList.add("node-visible");
        }, delay * index);
    });
}

function showExplanation(html) {
    explanationArea.innerHTML = `
        <div class="lesson-explanation">
            <span class="explanation-label">KEY TAKEAWAY</span>
            <p>${html}</p>
        </div>
    `;
}

function makeCard(label, description, icon, colorClass) {
    return `
        <div class="pillar-card ${colorClass}">
            <div class="pillar-icon">${icon}</div>
            <span class="pillar-number">${label}</span>
            <p>${description}</p>
        </div>
    `;
}

// ============================================================
// SCENE 1 — THE FOUR PILLARS
// ============================================================

function showPillars() {
    visualContent.innerHTML = `
        <div class="pillars-grid">
            ${makeCard("01 · ROLE", "Who should the AI act as?", "◈", "role-card")}
            ${makeCard("02 · CONTEXT", "What is the situation?", "◎", "context-card")}
            ${makeCard("03 · TASK", "What should the AI do?", "✦", "task-card")}
            ${makeCard("04 · FORMAT", "What should the answer look like?", "▤", "format-card")}
        </div>
        <div class="visual-caption">FOUR PILLARS · ONE CLEAR INSTRUCTION</div>
    `;

    animateElements(".pillar-card", 350);
}

// ============================================================
// SCENE 2 — BUILD A PROMPT
// ============================================================

function showBuild() {
    const components = [
        ["ROLE", "You are a science teacher.", "Defines expertise and perspective."],
        ["CONTEXT", "Your audience is high-school students preparing for an exam.", "Explains the situation and audience."],
        ["TASK", "Explain how vaccines train the immune system.", "Specifies the main action."],
        ["FORMAT", "Write approximately 250 words in three short sections. Include one analogy and avoid technical jargon.", "Defines the expected output."]
    ];

    visualContent.innerHTML = `
        <div class="build-container">
            <div class="build-progress">
                <span>BUILDING YOUR PROMPT</span>
                <span id="buildCount">0 / 4</span>
            </div>
            <div class="build-track">
                ${components.map((item, index) => `
                    <div class="build-step" style="--step:${index}">
                        <div class="build-step-label">${item[0]}</div>
                        <p>${item[1]}</p>
                        <small>${item[2]}</small>
                    </div>
                `).join("")}
            </div>
            <button class="lesson-action-button" id="buildNext">
                Add first component →
            </button>
        </div>
    `;

    const steps = visualContent.querySelectorAll(".build-step");
    const button = $("buildNext");
    const count = $("buildCount");

    let index = 0;

    button.addEventListener("click", () => {
        if (index < steps.length) {
            steps[index].classList.add("node-visible");
            index++;
            count.textContent = `${index} / 4`;

            button.textContent = index === 4
                ? "Prompt completed ✓"
                : "Add next component →";
        }
    });
}

// ============================================================
// SCENE 3 — CONSTRAINTS AND SUCCESS CRITERIA
// ============================================================

function showConstraints() {
    const rules = [
        ["LENGTH", "Under 150 words", "⌁"],
        ["ACCURACY", "Use only the information provided", "✓"],
        ["LIMITATION", "Do not invent missing facts", "⊘"],
        ["STRUCTURE", "Include a clear conclusion", "▤"]
    ];

    visualContent.innerHTML = `
        <div class="constraints-container">
            <div class="constraints-heading">
                <span>YOUR PROMPT RULES</span>
                <span class="live-indicator">● ACTIVE</span>
            </div>
            <div class="constraint-list">
                ${rules.map(rule => `
                    <div class="constraint-item">
                        <div class="constraint-icon">${rule[2]}</div>
                        <div>
                            <strong>${rule[0]}</strong>
                            <p>${rule[1]}</p>
                        </div>
                        <span class="constraint-check">✓</span>
                    </div>
                `).join("")}
            </div>
            <div class="success-panel">
                <div class="success-icon">★</div>
                <div>
                    <strong>SUCCESS CRITERIA</strong>
                    <p>How will you recognize a good answer?</p>
                </div>
            </div>
        </div>
    `;

    animateElements(".constraint-item", 300);
    setTimeout(() => {
        visualContent.querySelector(".success-panel").classList.add("node-visible");
    }, 1300);
}

// ============================================================
// SCENE 4 — SEVEN-PART TEMPLATE
// ============================================================

function showTemplate() {
    const fields = [
        ["ROLE", "Expertise and point of view"],
        ["CONTEXT", "Situation, audience and purpose"],
        ["INPUT", "Documents or data"],
        ["TASK", "One main action"],
        ["CONSTRAINTS", "Scope, tone, length and limitations"],
        ["FORMAT", "Expected structure"],
        ["CRITERIA", "How the answer will be evaluated"]
    ];

    visualContent.innerHTML = `
        <div class="template-container">
            <div class="template-header">
                <span>REUSABLE PROMPT TEMPLATE</span>
                <span>7 COMPONENTS</span>
            </div>
            <div class="template-list">
                ${fields.map((field, index) => `
                    <div class="template-field">
                        <span class="template-index">${String(index + 1).padStart(2, "0")}</span>
                        <strong>${field[0]}</strong>
                        <span>${field[1]}</span>
                    </div>
                `).join("")}
            </div>
            <div class="template-note">
                <span>✦</span>
                Use only the components that are useful for your task.
            </div>
        </div>
    `;

    animateElements(".template-field", 180);
}

// ============================================================
// SCENE 5 — INTERACTIVE EXERCISE
// ============================================================

function showExercise() {
    visualContent.innerHTML = `
        <div class="exercise-prompt">
            <span class="exercise-label">CHALLENGE</span>
            <h2>Make me a study plan.</h2>
            <p>This request is too vague. Choose the more effective improvement.</p>
        </div>
    `;

    interactionArea.innerHTML = `
        <div class="exercise-options">
            <button class="exercise-option" data-answer="wrong">
                <span class="option-letter">A</span>
                <span>Make me a detailed study plan quickly.</span>
            </button>
            <button class="exercise-option" data-answer="correct">
                <span class="option-letter">B</span>
                <span>You are an academic study coach. I am a university student preparing for three exams in two weeks. Create a realistic revision schedule in a table, with subjects, activities and duration. Include breaks and limit study time to three hours per day.</span>
            </button>
        </div>
        <p class="exercise-feedback" id="exerciseFeedback" aria-live="polite"></p>
    `;

    interactionArea.querySelectorAll(".exercise-option").forEach(button => {
        button.addEventListener("click", () => {
            if (answered) return;

            answered = true;
            const correct = button.dataset.answer === "correct";
            const feedback = $("exerciseFeedback");

            interactionArea.querySelectorAll(".exercise-option").forEach(option => {
                option.disabled = true;

                if (option.dataset.answer === "correct") {
                    option.classList.add("correct-answer");
                }
            });

            if (correct) {
                button.classList.add("correct-answer");
                feedback.textContent =
                    "Excellent! This prompt defines a role, context, task, format and constraints.";
                feedback.className = "exercise-feedback success";
                novaSpeech.textContent =
                    "Excellent work! You have built a much clearer prompt. You are ready to structure your own instructions!";
                presenterAvatar.classList.add("excited");
            } else {
                button.classList.add("wrong-answer");
                feedback.textContent =
                    "Not quite. Option B gives the AI more useful information and clear expectations.";
                feedback.className = "exercise-feedback error";
                novaSpeech.textContent =
                    "Let's look at option B. Notice how it describes the student, the task and the expected schedule.";
            }

            speak(novaSpeech.textContent);
            nextButton.disabled = false;
            nextButton.textContent = "Finish lesson →";
        });
    });

    nextButton.disabled = true;
}

// ============================================================
// SCENE RENDERING
// ============================================================

function renderScene(index) {
    stopSpeech();

    answered = false;
    currentStep = index;

    const scene = scenes[index];

    sceneTitle.textContent = scene.title;
    sceneSubtitle.textContent = scene.subtitle;
    novaSpeech.textContent = scene.narration;

    visualContent.innerHTML = "";
    explanationArea.innerHTML = "";
    interactionArea.innerHTML = "";

    presenterAvatar.classList.remove("excited");

    const renderers = {
        pillars: showPillars,
        build: showBuild,
        constraints: showConstraints,
        template: showTemplate,
        exercise: showExercise
    };

    renderers[scene.visual]();

    setTimeout(() => showExplanation(scene.explanation), 650);

    nextButton.disabled = false;
    nextButton.textContent =
        index === scenes.length - 1 ? "Finish lesson →" : "Continue →";

    if (index === scenes.length - 1) {
        nextButton.disabled = true;
    }

    speak(scene.narration);
}

// ============================================================
// INTRODUCTION AND COMPLETION
// ============================================================

function startIntroduction() {
    introScene.style.display = "flex";
    lessonScene.style.display = "none";

    setTimeout(() => {
        introScene.style.opacity = "0";

        setTimeout(() => {
            introScene.style.display = "none";
            lessonScene.style.display = "block";
            renderScene(0);
        }, 900);
    }, 2600);
}

function showCompletion() {
    stopSpeech();

    sceneTitle.textContent = "Well Done!";
    sceneSubtitle.textContent = "You've completed Building an Effective Prompt.";

    novaSpeech.textContent =
        "Fantastic work! You now know how to structure prompts using roles, context, tasks, formats, constraints and success criteria. See you in the next lesson!";

    visualContent.innerHTML = `
        <div class="completion-symbol">✓</div>
        <h2 class="animated-heading">Lesson Completed!</h2>
        <div class="visual-caption">LEARNED · EXPLORED · PRACTICED</div>
    `;

    explanationArea.innerHTML = `
        <div class="lesson-explanation">
            <span class="explanation-label">WHAT YOU LEARNED</span>
            <p>You can now build clearer prompts and define the expected result.</p>
        </div>
    `;

    interactionArea.innerHTML = "";

    nextButton.disabled = false;
    nextButton.textContent = "Replay lesson ↻";

    speak(novaSpeech.textContent);
}

// ============================================================
// NAVIGATION AND AUDIO CONTROLS
// ============================================================

nextButton.addEventListener("click", () => {
    if (currentStep === scenes.length - 1) {
        showCompletion();
        return;
    }

    renderScene(currentStep + 1);
});

replayButton.addEventListener("click", () => {
    renderScene(0);
});

const controls = document.createElement("button");
controls.id = "audioButton";
controls.className = "audio-button";
controls.textContent = "Ⅱ Pause voice";
controls.type = "button";
controls.addEventListener("click", toggleSpeech);

document.querySelector(".lesson-controls").prepend(controls);

document.addEventListener("visibilitychange", () => {
    if (document.hidden) stopSpeech();
});

presenterAvatar.addEventListener("click", () => {
    presenterAvatar.classList.add("excited");

    setTimeout(() => {
        presenterAvatar.classList.remove("excited");
    }, 1000);
});

// Start
startIntroduction();
