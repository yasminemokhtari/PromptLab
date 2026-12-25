
// ============================================
// PROMPTLAB — CINEMATIC NOVA LESSON ENGINE
// Scene 1: What Is Prompt Engineering?
// ============================================

const $ = (id) => document.getElementById(id);

const introScene = $("introScene");
const lessonScene = $("lessonScene");
const novaSpeech = $("novaSpeech");
const sceneTitle = $("sceneTitle");
const sceneSubtitle = $("sceneSubtitle");
const visualContent = $("visualContent");
const explanationArea = $("explanationArea");
const interactionArea = $("interactionArea");
const nova = $("nova");
const presenterAvatar = $("novaPresenterAvatar");
const nextButton = $("nextButton");
const replayButton = $("replayButton");

let currentStep = 0;
let timers = [];
let typingTimer = null;
let answered = false;
// --------------------------------------------
// AUDIO SYSTEM — NOVA
// --------------------------------------------

const novaAudio = new Audio();
novaAudio.preload = "auto";

function playNovaAudio(filename) {
    novaAudio.pause();
    novaAudio.currentTime = 0;
    novaAudio.src = `audio/${filename}`;

    novaAudio.play().catch(error => {
        console.warn("Nova audio could not play:", error);
    });
}

function stopNovaAudio() {
    novaAudio.pause();
    novaAudio.currentTime = 0;
}
// --------------------------------------------
// 1. STARFIELD
// --------------------------------------------

const starContainer = $("stars");

for (let i = 0; i < 90; i++) {
    const star = document.createElement("div");
    star.className = "star";
    star.style.left = Math.random() * 100 + "%";
    star.style.top = Math.random() * 100 + "%";
    star.style.animationDelay = Math.random() * 5 + "s";
    star.style.animationDuration = 2 + Math.random() * 4 + "s";
    starContainer.appendChild(star);
}

// --------------------------------------------
// 2. SEQUENCED TIMERS
// --------------------------------------------

function clearAnimations() {
    timers.forEach(clearTimeout);
    timers = [];

    if (typingTimer) {
        clearInterval(typingTimer);
        typingTimer = null;
    }
}

function later(callback, delay) {
    const timer = setTimeout(callback, delay);
    timers.push(timer);
}

function typeText(element, text, speed = 25) {
    if (typingTimer) clearInterval(typingTimer);

    element.textContent = "";
    let index = 0;

    typingTimer = setInterval(() => {
        element.textContent += text[index];
        index++;

        if (index >= text.length) {
            clearInterval(typingTimer);
            typingTimer = null;
        }
    }, speed);
}

function revealExplanation(html) {
    explanationArea.innerHTML = "";

    const paragraph = document.createElement("p");
    explanationArea.appendChild(paragraph);

    const temporary = document.createElement("div");
    temporary.innerHTML = html;

    const fullText = temporary.textContent;
    let index = 0;

    const interval = setInterval(() => {
        paragraph.textContent = fullText.slice(0, index + 1);
        index++;

        if (index >= fullText.length) {
            clearInterval(interval);
            paragraph.innerHTML = html;
        }
    }, 20);

    timers.push(interval);
}

// --------------------------------------------
// 3. NOVA INTRODUCTION
// --------------------------------------------

function startIntroduction() {
    later(() => {
        $("introScene").classList.add("intro-exit");
        $("lessonScene").classList.add("lesson-visible");
    }, 4200);

    later(() => {
        $("novaPresenter").classList.add("presenter-visible");
        $("learningArea").classList.add("learning-visible");
    }, 5000);

    later(() => {
        startLesson();
    }, 6500);
}

// --------------------------------------------
// 4. LESSON SCENES
// --------------------------------------------

const scenes = [

    {
        title: "What Is Prompt Engineering?",
        subtitle: "Every interaction with AI begins with an instruction.",
        narration:
            "Hello! I'm Nova. Welcome to PromptLab. Today, we're going to discover how to communicate effectively with artificial intelligence.",
        explanation:
            "Let's start with a simple idea: an AI model needs an input before it can generate a response.",
        visual: "question"
    },

    {
        title: "What Is a Prompt?",
        subtitle: "The starting point of every AI interaction.",
        narration:
            "When you ask an AI a question, give it a command, or describe a task, you are providing something called a prompt.",
        explanation:
            "A prompt is the input or instruction we provide to an AI system. It can be a question, a command, a description, or a combination of these elements.",
        visual: "input"
    },

    {
        title: "How Does AI Respond?",
        subtitle: "Follow the journey from input to output.",
        narration:
            "Let's visualize what happens. First, you provide an input. The AI model processes your instruction. Then, it generates an output.",
        explanation:
            "The prompt provides the context and instructions that guide the model toward generating a response.",
        visual: "flow"
    },

    {
        title: "Why Does Prompt Engineering Matter?",
        subtitle: "The way we formulate instructions makes a difference.",
        narration:
            "Imagine asking an AI to explain sensors. That's a very broad request. We can improve it by specifying the topic, the audience, and the type of explanation we want.",
        explanation:
            "Prompt Engineering is the process of designing, structuring, and improving instructions to obtain useful and relevant responses.",
        visual: "comparison"
    },

    {
        title: "Your Turn!",
        subtitle: "Choose the instruction that communicates more clearly.",
        narration:
            "Now it's your turn! Which prompt would help an AI explain temperature sensors to a beginner more effectively?",
        explanation:
            "Think about the information the AI needs: the topic, the audience, and the expected explanation.",
        visual: "quiz"
    }
];

// --------------------------------------------
// 5. VISUAL COMPONENTS
// --------------------------------------------

function showQuestion() {
    visualContent.innerHTML = `
        <div class="question-orb">?</div>
        <h2 class="animated-heading">How do we communicate with AI?</h2>
        <div class="visual-caption">A conversation starts with an instruction.</div>
    `;

    const orb = visualContent.querySelector(".question-orb");
    orb.animate(
        [
            { transform: "scale(0) rotate(-90deg)", opacity: 0 },
            { transform: "scale(1.15) rotate(10deg)", opacity: 1 },
            { transform: "scale(1) rotate(0deg)", opacity: 1 }
        ],
        { duration: 1000, easing: "cubic-bezier(.2,.8,.2,1)", fill: "forwards" }
    );
}

function showInput() {
    visualContent.innerHTML = `
        <div class="flow-diagram">
            <div class="flow-node input-node">
                <div class="node-icon">✎</div>
                <strong>INPUT</strong>
                <span>Your prompt</span>
            </div>
        </div>
        <div class="visual-caption">Everything begins with your instruction.</div>
    `;

    const node = visualContent.querySelector(".input-node");

    later(() => {
        node.classList.add("node-visible");
    }, 200);
}

function showFlow() {
    visualContent.innerHTML = `
        <div class="flow-diagram">

            <div class="flow-node input-node">
                <div class="node-icon">✎</div>
                <strong>INPUT</strong>
                <span>Your prompt</span>
            </div>

            <div class="flow-connector connector-one">
                <div class="energy-particle"></div>
            </div>

            <div class="flow-node ai-node">
                <div class="node-icon brain-icon">✧</div>
                <strong>AI MODEL</strong>
                <span>Processes instructions</span>
            </div>

            <div class="flow-connector connector-two">
                <div class="energy-particle"></div>
            </div>

            <div class="flow-node output-node">
                <div class="node-icon">✦</div>
                <strong>OUTPUT</strong>
                <span>Generated response</span>
            </div>

        </div>
        <div class="visual-caption">INPUT → AI MODEL → OUTPUT</div>
    `;

    const nodes = visualContent.querySelectorAll(".flow-node");
    const connectors = visualContent.querySelectorAll(".flow-connector");

    nodes.forEach((node, index) => {
        later(() => node.classList.add("node-visible"), 300 + index * 1100);
    });

    connectors.forEach((connector, index) => {
        later(() => connector.classList.add("connector-visible"), 850 + index * 1100);
    });
}

function showComparison() {
    visualContent.innerHTML = `
        <div class="comparison">
            <div class="comparison-card vague-card">
                <span class="comparison-label">VAGUE PROMPT</span>
                <p>Explain sensors.</p>
                <span class="comparison-status">Too broad</span>
            </div>

            <div class="transformation">→</div>

            <div class="comparison-card precise-card">
                <span class="comparison-label">CLEAR PROMPT</span>
                <p>Explain how a temperature sensor works to a beginner. Use simple language and give one practical example.</p>
                <span class="comparison-status">More specific</span>
            </div>
        </div>
    `;

    const cards = visualContent.querySelectorAll(".comparison-card");

    cards.forEach((card, index) => {
        later(() => card.classList.add("node-visible"), 300 + index * 1200);
    });
}

function showQuiz() {
    visualContent.innerHTML = `
        <div class="quiz-intro">
            <div class="question-orb">?</div>
            <h2>Which prompt is more effective?</h2>
        </div>
    `;

    interactionArea.innerHTML = `
        <div class="quiz-options">
            <button class="quiz-option" data-answer="wrong">
                A. Tell me about sensors.
            </button>

            <button class="quiz-option" data-answer="correct">
                B. Explain how a temperature sensor works to a beginner. Use simple language and give one practical example.
            </button>
        </div>
        <p id="quizFeedback" class="quiz-feedback" aria-live="polite"></p>
    `;

    document.querySelectorAll(".quiz-option").forEach(button => {
        button.addEventListener("click", () => {
            if (answered) return;
            answered = true;

            const correct = button.dataset.answer === "correct";
            const feedback = $("quizFeedback");

            document.querySelectorAll(".quiz-option").forEach(option => {
                option.disabled = true;

                if (option.dataset.answer === "correct") {
                    option.classList.add("correct-answer");
                }
            });

            if (correct) {
                button.classList.add("correct-answer");
                feedback.textContent =
                    "Excellent! This instruction gives the AI a topic, an audience, and a clear expectation.";
                feedback.className = "quiz-feedback success";
                novaSpeech.textContent =
                    "Exactly! You've understood why precise instructions matter. Great work!";
                presenterAvatar.classList.add("excited");
            } else {
                button.classList.add("wrong-answer");
                feedback.textContent =
                    "Not quite. A more precise instruction helps the AI understand the task. Look at option B.";
                feedback.className = "quiz-feedback error";
                novaSpeech.textContent =
                    "Let's think about what information the AI needs. The second prompt is more specific.";
            }

            nextButton.disabled = false;
            nextButton.textContent = "Finish lesson →";
        });
    });

    nextButton.disabled = true;
}

// --------------------------------------------
// 6. SCENE RENDERING
// --------------------------------------------

function renderScene(index) {
    clearAnimations();
    answered = false;

    const scene = scenes[index];
    playNovaAudio(`scene_${index + 1}.mp3`);
    sceneTitle.textContent = scene.title;
    sceneSubtitle.textContent = scene.subtitle;
    novaSpeech.textContent = "";

    typeText(novaSpeech, scene.narration, 24);

    explanationArea.innerHTML = "";
    interactionArea.innerHTML = "";

    visualContent.innerHTML = "";

    switch (scene.visual) {
        case "question":
            showQuestion();
            break;
        case "input":
            showInput();
            break;
        case "flow":
            showFlow();
            break;
        case "comparison":
            showComparison();
            break;
        case "quiz":
            showQuiz();
            break;
    }

    later(() => revealExplanation(scene.explanation), 900);

    nextButton.disabled = false;
    nextButton.textContent =
        index === scenes.length - 1 ? "Finish lesson →" : "Continue →";

    if (index === scenes.length - 1) {
        // The quiz controls when the student can continue.
        nextButton.disabled = true;
    }
}

function startLesson() {
    renderScene(0);
}

// --------------------------------------------
// 7. NAVIGATION
// --------------------------------------------

nextButton.addEventListener("click", () => {
    if (currentStep === scenes.length - 1) {
        showCompletion();
        return;
    }

    currentStep++;
    renderScene(currentStep);
});

replayButton.addEventListener("click", () => {
    currentStep = 0;
    answered = false;
    renderScene(currentStep);
});

function showCompletion() {
    clearAnimations();
    playNovaAudio("completion.mp3");
    sceneTitle.textContent = "Well Done!";
    sceneSubtitle.textContent = "You've completed your first Prompt Engineering activity.";

    novaSpeech.textContent =
        "Excellent work! You've discovered what a prompt is and why clear instructions matter. See you in the next lesson!";

    visualContent.innerHTML = `
        <div class="completion-symbol">✓</div>
        <h2 class="animated-heading">Concept completed!</h2>
        <div class="visual-caption">LEARNED · EXPLORED · PRACTICED</div>
    `;

    explanationArea.innerHTML =
        "<p>You've completed the introduction to Prompt Engineering.</p>";

    interactionArea.innerHTML = "";

    nextButton.textContent = "Replay lesson ↻";
    nextButton.disabled = false;

    nextButton.onclick = () => {
        nextButton.onclick = null;
        currentStep = 0;
        answered = false;
        renderScene(0);
    };
}

// --------------------------------------------
// 8. NOVA INTERACTION
// --------------------------------------------

presenterAvatar.addEventListener("click", () => {
    presenterAvatar.classList.add("excited");

    later(() => {
        presenterAvatar.classList.remove("excited");
    }, 1000);
});

// --------------------------------------------
// 9. START
// --------------------------------------------

startIntroduction();
