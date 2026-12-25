const API_BASE = "http" + String.fromCharCode(58,47,47)
    + "127.0.0.1:8000/api";

async function loadAdaptiveInsights() {
    const status = document.getElementById("adaptiveStatus");
    const content = document.getElementById("adaptiveContent");

    const learnerId = localStorage.getItem("promptlabLearnerId");

    if (!learnerId) {
        status.textContent =
            "Complete a quiz to start building your adaptive learning profile.";
        return;
    }

    try {
        const query = "?learner_id=" + encodeURIComponent(learnerId);

        const [profileResponse, recommendationsResponse] = await Promise.all([
            fetch(API_BASE + "/adaptive/profile" + query),
            fetch(API_BASE + "/adaptive/recommendations" + query)
        ]);

        if (!profileResponse.ok || !recommendationsResponse.ok) {
            throw new Error("Adaptive API request failed.");
        }

        const profile = await profileResponse.json();
        const recommendationData = await recommendationsResponse.json();

        const skills = profile.skills || {};
        const observedSkills = Object.entries(skills)
            .filter(([, skill]) => Number(skill.observations) > 0);

        const average = observedSkills.length
            ? Math.round(
                observedSkills.reduce(
                    (sum, [, skill]) => sum + Number(skill.mastery || 0), 0
                ) / observedSkills.length
            )
            : null;

        document.getElementById("adaptiveMastery").textContent =
            average === null ? "—" : average + "%";

        document.getElementById("adaptiveAnswers").textContent =
            profile.total_answers ?? 0;

        const skillsContainer = document.getElementById("adaptiveSkills");
        skillsContainer.replaceChildren();

        if (!observedSkills.length) {
            const empty = document.createElement("p");
            empty.className = "empty-state";
            empty.textContent =
                "No skill observations yet. Complete a quiz to get started.";
            skillsContainer.append(empty);
        }

        observedSkills.forEach(([name, skill]) => {
            const item = document.createElement("div");
            item.className = "adaptive-skill";

            const header = document.createElement("div");
            header.className = "adaptive-skill-header";

            const label = document.createElement("span");
            label.textContent = name.replaceAll("_", " ");

            const value = document.createElement("strong");
            value.textContent = skill.mastery + "%";

            header.append(label, value);

            const track = document.createElement("div");
            track.className = "adaptive-track";

            const fill = document.createElement("div");
            fill.className = "adaptive-fill";
            fill.style.width =
                Math.max(0, Math.min(100, Number(skill.mastery))) + "%";

            track.append(fill);

            const note = document.createElement("small");
            note.className = "adaptive-muted";
            note.textContent =
                skill.observations + " observation(s) · " + skill.status;

            item.append(header, track, note);
            skillsContainer.append(item);
        });

        const recommendationsContainer =
            document.getElementById("adaptiveRecommendations");
        recommendationsContainer.replaceChildren();

        (recommendationData.recommendations || []).forEach(item => {
            const row = document.createElement("div");
            row.className = "adaptive-recommendation";

            const details = document.createElement("div");

            const title = document.createElement("strong");
            title.textContent = item.title;

            const reason = document.createElement("p");
            reason.className = "adaptive-muted";
            reason.style.marginTop = "6px";
            reason.textContent = item.reason;

            details.append(title, reason);

            const badge = document.createElement("span");
            badge.className = "adaptive-pill";
            badge.textContent = item.action.replaceAll("_", " ");

            row.append(details, badge);
            recommendationsContainer.append(row);
        });

        status.hidden = true;
        content.hidden = false;

    } catch (error) {
        console.error("Adaptive insights error:", error);
        status.textContent =
            "Could not load your adaptive profile. Check that the backend is running.";
    }
}

document.addEventListener("DOMContentLoaded", loadAdaptiveInsights);
