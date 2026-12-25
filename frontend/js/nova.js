"use strict";

document.addEventListener("DOMContentLoaded", () => {
    const API_URL =
        "http" + String.fromCharCode(58, 47, 47) +
        "127.0.0.1:8000/api/ask";

    const LEARNER_ID_KEY = "promptlabLearnerId";

    function getLearnerId() {
        let learnerId = localStorage.getItem(LEARNER_ID_KEY);

        if (!learnerId) {
            learnerId = window.crypto && window.crypto.randomUUID
                ? window.crypto.randomUUID()
                : "learner_" + Date.now() + "_" +
                  Math.random().toString(36).slice(2);

            localStorage.setItem(LEARNER_ID_KEY, learnerId);
        }

        return learnerId;
    }

    const LEARNER_ID = getLearnerId();

    const messages = document.getElementById("messages");
    const welcome = document.getElementById("welcome");
    const input = document.getElementById("user-input");
    const form = document.getElementById("chat-form");
    const sendButton = document.getElementById("send-btn");
    const newChatButton = document.getElementById("new-chat");

    let isWaiting = false;

    function escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]);
    }

    // Basic Markdown formatting for Nova's educational answers.
    function formatMarkdown(text) {
        let html = escapeHTML(text);

        html = html.replace(/^### (.+)$/gm, "<h3>$1</h3>");
        html = html.replace(/^## (.+)$/gm, "<h2>$1</h2>");
        html = html.replace(/^# (.+)$/gm, "<h2>$1</h2>");
        html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
        html = html.replace(/\*(.+?)\*/g, "<em>$1</em>");
        html = html.replace(/^---$/gm, "<hr>");

        const lines = html.split("\n");
        const output = [];
        let inList = false;

        for (const line of lines) {
            const trimmed = line.trim();
            const listMatch = trimmed.match(/^[-*]\s+(.+)$/);

            if (listMatch) {
                if (!inList) {
                    output.push("<ul>");
                    inList = true;
                }
                output.push("<li>" + listMatch[1] + "</li>");
            } else {
                if (inList) {
                    output.push("</ul>");
                    inList = false;
                }

                if (/^<h[2-3]>/.test(trimmed) ||
                    trimmed === "<hr>" ||
                    trimmed === "") {
                    output.push(trimmed);
                } else {
                    output.push("<p>" + trimmed + "</p>");
                }
            }
        }

        if (inList) output.push("</ul>");

        return output.join("");
    }

    function scrollToBottom() {
        messages.scrollTop = messages.scrollHeight;
    }

    function removeWelcome() {
        const currentWelcome = document.getElementById("welcome");
        if (currentWelcome) currentWelcome.remove();
    }

    function addMessage(text, sender, sources = []) {
        const message = document.createElement("div");
        message.className = "message " + sender;

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = sender === "user" ? "U" : "✳";

        const content = document.createElement("div");
        content.className = "message-content";

        if (sender === "nova") {
            content.innerHTML = formatMarkdown(text);
        } else {
            content.textContent = text;
        }

        message.append(avatar, content);
        messages.appendChild(message);

        if (sender === "nova" && sources.length > 0) {
            addSources(message, sources);
        }

        scrollToBottom();
        return message;
    }

    function addSources(message, sources) {
        const sourceBox = document.createElement("div");
        sourceBox.className = "source-box";

        const title = document.createElement("div");
        title.className = "source-title";
        title.textContent = "📚 Learning resources";

        sourceBox.appendChild(title);

        sources.forEach(source => {
            const item = document.createElement("div");
            item.className = "source-item";

            const name = document.createElement("strong");
            name.textContent = source.source || "Course document";

            const details = document.createElement("span");
            const section = source.section || "Course material";
            const page = source.page_start
                ? " · Page " + source.page_start
                : "";

            details.textContent = section + page;

            const chunk = document.createElement("small");
            chunk.textContent = source.chunk_id || "";

            item.append(name, details, chunk);
            sourceBox.appendChild(item);
        });

        const content = message.querySelector(".message-content");
        content.appendChild(sourceBox);
    }

    function addLoadingMessage() {
        const message = document.createElement("div");
        message.className = "message nova";
        message.id = "nova-loading";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "✳";

        const content = document.createElement("div");
        content.className = "message-content";
        content.textContent = "Nova is thinking and searching the course materials…";

        message.append(avatar, content);
        messages.appendChild(message);
        scrollToBottom();

        return message;
    }

    async function sendMessage(text) {
        const cleanText = text.trim();

        if (!cleanText || isWaiting) return;

        removeWelcome();
        addMessage(cleanText, "user");

        isWaiting = true;
        sendButton.disabled = true;
        sendButton.textContent = "Thinking…";
        input.disabled = true;

        const loadingMessage = addLoadingMessage();

        try {
            const response = await fetch(API_URL, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                body: JSON.stringify({
                    question: cleanText,
                    learner_id: LEARNER_ID
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "The server could not process your question."
                );
            }

            if (data.status !== "success" || !data.answer) {
                throw new Error("Nova received an unexpected response.");
            }

            loadingMessage.remove();

            addMessage(
                data.answer,
                "nova",
                Array.isArray(data.sources) ? data.sources : []
            );

        } catch (error) {
            loadingMessage.remove();

            addMessage(
                "I'm sorry, I couldn't process your question.\n\n" +
                error.message +
                "\n\nPlease check that the PromptLab backend is running and try again.",
                "nova"
            );

            console.error("Nova API error:", error);

        } finally {
            isWaiting = false;
            sendButton.disabled = false;
            sendButton.textContent = "Send ↑";
            input.disabled = false;
            input.focus();
        }
    }

    form.addEventListener("submit", event => {
        event.preventDefault();

        const question = input.value;
        if (!question.trim() || isWaiting) return;

        input.value = "";
        input.style.height = "auto";

        sendMessage(question);
    });

    document.querySelectorAll(".suggestion").forEach(button => {
        button.addEventListener("click", () => {
            sendMessage(button.textContent);
        });
    });

    newChatButton.addEventListener("click", () => {
        if (isWaiting) return;

        messages.innerHTML = "";

        const newWelcome = document.createElement("div");
        newWelcome.className = "welcome";
        newWelcome.id = "welcome";

        newWelcome.innerHTML = `
            <div class="nova-orb">✳</div>
            <h2>Hello! I'm Nova.</h2>
            <p>
                Welcome to PromptLab! I'm here to help you
                understand Prompt Engineering, practice
                your skills and explore new ideas.
            </p>
            <p>What would you like to learn today?</p>
            <div class="suggestions">
                <button class="suggestion">What is Prompt Engineering?</button>
                <button class="suggestion">Explain the five elements of a prompt.</button>
                <button class="suggestion">How can I improve my prompts?</button>
                <button class="suggestion">Give me a practical exercise.</button>
            </div>
        `;

        messages.appendChild(newWelcome);

        newWelcome.querySelectorAll(".suggestion").forEach(button => {
            button.addEventListener("click", () => {
                sendMessage(button.textContent);
            });
        });

        input.value = "";
        input.style.height = "auto";
    });

    input.addEventListener("input", () => {
        input.style.height = "auto";
        input.style.height = Math.min(input.scrollHeight, 120) + "px";
    });

    // Enter sends the question; Shift + Enter inserts a new line.
    input.addEventListener("keydown", event => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            form.requestSubmit();
        }
    });

    // Add styles for sources and formatted answers.
    const style = document.createElement("style");
    style.textContent = `
        .message-content h2,
        .message-content h3 {
            font-family: 'Space Grotesk', sans-serif;
            color: #3972E8;
            margin: 12px 0 8px;
        }

        .message-content h2 { font-size: 17px; }
        .message-content h3 { font-size: 15px; }

        .message-content p { margin: 7px 0; }
        .message-content ul { padding-left: 20px; }
        .message-content li { margin: 5px 0; }
        .message-content hr {
            border: none;
            border-top: 1px solid #D5E3F5;
            margin: 12px 0;
        }

        .source-box {
            margin-top: 18px;
            padding: 12px;
            border: 1px solid #D5E3F5;
            border-radius: 9px;
            background: #FFFFFF;
        }

        .source-title {
            color: #3972E8;
            font-size: 12px;
            font-weight: 700;
            margin-bottom: 9px;
        }

        .source-item {
            display: flex;
            flex-direction: column;
            gap: 3px;
            padding: 8px 0;
            border-top: 1px solid #E5EDF8;
            font-size: 11px;
        }

        .source-item strong { color: #172B4D; }
        .source-item span { color: #64748B; }
        .source-item small { color: #8A9BB2; }

        .message-content {
            overflow-wrap: anywhere;
        }
    `;
    document.head.appendChild(style);

    console.log("Nova RAG interface initialized.");
});
