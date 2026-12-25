
import streamlit as st
from scripts.lessons import LESSONS
from scripts.lesson_ui import render_nova_intro
from scripts.diagnostic import (
    DIAGNOSTIC_QUESTIONS,
    evaluate_diagnostic,
)
from scripts.rag_service_pdf_only_v1 import (
    initialize_rag,
    answer_question,
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PromptLab",
    page_icon="🎓",
    layout="wide"
)


# ==========================================
# 2. STYLE
# ==========================================

st.markdown("""
<style>
.main-title {
    font-size: 2.5rem;
    font-weight: 700;
    color: #2563EB;
}
.subtitle {
    color: #64748b;
    font-size: 1rem;
}
</style>
""", unsafe_allow_html=True)


# ==========================================

# ==========================================
# GLOBAL THEME
# ==========================================
with open("assets/theme.css", "r", encoding="utf-8") as theme_file:
    st.markdown(
        f"<style>{theme_file.read()}</style>",
        unsafe_allow_html=True,
    )


# 3. INITIALISATION
# ==========================================

@st.cache_resource
def load_rag():
    return initialize_rag()


if "messages" not in st.session_state:
    st.session_state.messages = []

if "diagnostic_answers" not in st.session_state:
    st.session_state.diagnostic_answers = {}

if "diagnostic_result" not in st.session_state:
    st.session_state.diagnostic_result = None

if "current_question_index" not in st.session_state:
    st.session_state.current_question_index = 0

# ==========================================
# 4. AFFICHAGE DES SOURCES
# ==========================================

# ==========================================
# 3.1. NOVA — ÉCRAN DE BIENVENUE
# ==========================================

if "onboarding_complete" not in st.session_state:
    st.session_state.onboarding_complete = False

if "nova_voice" not in st.session_state:
    st.session_state.nova_voice = "Voix féminine"

if "navigation" not in st.session_state:
    st.session_state.navigation = "🏠 Accueil"
if "selected_lesson" not in st.session_state:
    st.session_state.selected_lesson = None

if "lesson_quiz_answers" not in st.session_state:
    st.session_state.lesson_quiz_answers = {}

if "lesson_quiz_submitted" not in st.session_state:
    st.session_state.lesson_quiz_submitted = {}
if not st.session_state.onboarding_complete:

    st.markdown("""
    <style>
    .nova-container {
        display: flex;
        justify-content: center;
        margin: 35px 0 25px 0;
    }
    .nova-orb {
        width: 145px;
        height: 145px;
        border-radius: 42%;
        background: linear-gradient(135deg, #DCEBE2, #A8D5B8, #174C3C);
        box-shadow: 0 0 30px rgba(23,76,60,0.18);
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 22px;
        animation: nova-float 3s ease-in-out infinite;
    }
    .nova-eye {
        width: 13px;
        height: 22px;
        background: white;
        border-radius: 50%;
        box-shadow: 0 0 8px rgba(255,255,255,0.7);
    }
    @keyframes nova-float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    </style>
    <div class="nova-container">
        <div class="nova-orb">
            <div class="nova-eye"></div>
            <div class="nova-eye"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    _, center, _ = st.columns([1, 2, 1])

    with center:
        st.markdown(
            "<h1 style='text-align:center;color:#174C3C'>"
            "Hi! I'm Nova</h1>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<p style='text-align:center'>"
            "Ton compagnon d'apprentissage intelligent. "
            "Ensemble, nous allons progresser à ton rythme."
            "</p>",
            unsafe_allow_html=True
        )

        st.write("")
        st.markdown("**Choisis la voix de Nova :**")

        voice = st.radio(
            "Voix",
            ["Voix féminine", "Voix masculine"],
            horizontal=True,
            key="nova_voice",
            label_visibility="collapsed"
        )

        st.write("")

        if st.button(
            "Commencer mon apprentissage",
            type="primary",
            use_container_width=True
        ):
            st.session_state.onboarding_complete = True
            st.session_state.navigation = "📝 Diagnostic"
            st.rerun()

    st.stop()

def display_sources(sources, show_text=True):

    for source in sources:

        source_type = source.get("source_type", "unknown")
        chunk_id = source.get("chunk_id", "N/A")

        st.markdown(
            f"**Source {source.get('rank', '?')} — {chunk_id}**"
        )

        st.caption(
            f"Type : {source_type.upper()} | "
            f"Langue : {source.get('language', 'N/A')}"
        )

        st.write(
            f"Section : {source.get('section', 'Non précisée')}"
        )

        if source_type == "pdf":

            page_start = source.get("page_start")
            page_end = source.get("page_end")

            if page_start is not None:

                if page_end is not None and page_end != page_start:
                    st.write(f"Pages : {page_start}–{page_end}")
                else:
                    st.write(f"Page : {page_start}")

            st.write(
                f"Document : {source.get('source', 'N/A')}"
            )

        elif source_type == "youtube":

            start = source.get("start", source.get("location_start"))
            end = source.get("end", source.get("location_end"))

            if start is not None and end is not None:
                st.write(
                    f"Timestamp : {float(start):.2f}s – "
                    f"{float(end):.2f}s"
                )

            if source.get("url"):
                st.markdown(
                    f"[Regarder la vidéo]({source['url']})"
                )

            elif source.get("video_id"):
                video_url = (
                    "https://www.youtube.com/watch?v="
                    + source["video_id"]
                )
                st.markdown(
                    f"[Regarder la vidéo]({video_url})"
                )

        st.write(
            f"Score RRF : {source.get('rrf_score', 0):.6f}"
        )

        st.write(
            f"Rang E5 : {source.get('dense_rank', '-')} "
            f"| Rang BM25 : {source.get('bm25_rank', '-')}"
        )

        if source.get("similarity") is not None:
            st.write(
                f"Similarité E5 : {source['similarity']:.4f}"
            )

        if show_text and source.get("text"):
            with st.expander("Voir le contenu récupéré"):
                st.write(source["text"])

        st.divider()


# ==========================================
# 5. SIDEBAR ET NAVIGATION
# ==========================================

with st.sidebar:

    st.title("🎓 PromptLab")
    st.caption("Intelligent Learning Assistant")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "🏠 Accueil",
            "📝 Diagnostic",
            "🗺️ Mon parcours",
            "🤖 Tuteur IA",
        ],
        key="navigation"
    )

    st.divider()

    st.subheader("À propos")

    st.write(
        "Une plateforme intelligente pour "
        "apprendre le Prompt Engineering."
    )

    st.caption(
        "E5 · BM25 · RRF · ChromaDB · Gemini · Streamlit"
    )

    st.divider()

    if st.button(
        "➕ Nouvelle conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()


# ==========================================
# 6. ACCUEIL
# ==========================================

if page == "🏠 Accueil":

    st.markdown(
        '<p class="main-title">PromptLab</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">'
        'Apprends intelligemment, progresse à ton rythme.'
        '</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Bienvenue dans ton espace d'apprentissage !")

    st.write(
        "PromptLab est une plateforme pédagogique "
        "qui combine intelligence artificielle, "
        "apprentissage personnalisé et ressources documentaires."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📝")
        st.markdown("**Diagnostic**")
        st.write("Évalue tes connaissances initiales.")

    with col2:
        st.markdown("### 🗺️")
        st.markdown("**Parcours personnalisé**")
        st.write("Identifie les compétences à renforcer.")

    with col3:
        st.markdown("### 🤖")
        st.markdown("**Tuteur IA**")
        st.write("Pose tes questions et consulte les sources.")

    st.divider()

    if st.session_state.diagnostic_result is None:
        st.info(
            "Commence par le diagnostic pour découvrir ton niveau."
        )

        if st.button("Commencer le diagnostic", type="primary"):
            st.session_state.diagnostic_started = True
            st.rerun()

    else:

        result = st.session_state.diagnostic_result
        st.success(
            f"Ton niveau estimé : {result['level']} "
            f"({result['score']} %)"
        )

        if st.button("Consulter mon parcours"):
            st.session_state.go_to_path = True
            st.rerun()


# ==========================================
# 7. DIAGNOSTIC
# ==========================================

# ==========================================
# 7. DIAGNOSTIC — UNE QUESTION À LA FOIS
# ==========================================

elif page == "📝 Diagnostic":

    st.title("📝 Diagnostic avec Nova")

    questions = DIAGNOSTIC_QUESTIONS
    total_questions = len(questions)

    if st.session_state.diagnostic_result is not None:

        result = st.session_state.diagnostic_result

        st.success("Bravo ! Ton diagnostic est terminé.")

        st.metric("Ton score", f"{result['score']} %")
        st.metric("Ton niveau", result["level"])

        if st.button("Recommencer le diagnostic"):
            st.session_state.diagnostic_answers = {}
            st.session_state.diagnostic_result = None
            st.session_state.current_question_index = 0

            for question in questions:
                key = f"question_{question['id']}"
                if key in st.session_state:
                    del st.session_state[key]

            st.rerun()

    else:

        current_index = st.session_state.current_question_index

        st.progress((current_index + 1) / total_questions)

        st.caption(
            f"Question {current_index + 1} sur {total_questions}"
        )

        question = questions[current_index]
        question_id = question["id"]

        st.subheader(f"🎯 {question['theme']}")

        st.write(question["question"])

        previous_answer = st.session_state.diagnostic_answers.get(
            question_id
        )

        selected = st.radio(
            "Choisis une réponse :",
            options=list(range(len(question["options"]))),
            format_func=lambda x, opts=question["options"]: opts[x],
            index=previous_answer,
            key=f"question_{question_id}"
        )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "← Précédent",
                disabled=(current_index == 0),
                use_container_width=True
            ):
                if selected is not None:
                    st.session_state.diagnostic_answers[question_id] = selected

                st.session_state.current_question_index -= 1
                st.rerun()

        with col2:

            if current_index < total_questions - 1:

                if st.button(
                    "Suivant →",
                    type="primary",
                    use_container_width=True
                ):

                    if selected is None:
                        st.warning("Choisis une réponse avant de continuer.")

                    else:
                        st.session_state.diagnostic_answers[question_id] = selected
                        st.session_state.current_question_index += 1
                        st.rerun()

            else:

                if st.button(
                    "Terminer le diagnostic ✓",
                    type="primary",
                    use_container_width=True
                ):

                    if selected is None:
                        st.warning("Choisis une réponse avant de terminer.")

                    else:
                        st.session_state.diagnostic_answers[question_id] = selected

                        if len(st.session_state.diagnostic_answers) != total_questions:
                            st.warning("Certaines questions restent sans réponse.")

                        else:
                            result = evaluate_diagnostic(
                                st.session_state.diagnostic_answers
                            )

                            st.session_state.diagnostic_result = result
                            st.rerun()


# ==========================================
# 8. PARCOURS PERSONNALISÉ
# ==========================================

elif page == "🗺️ Mon parcours":

    st.title("🗺️ Mon parcours d'apprentissage")

    result = st.session_state.diagnostic_result

    if result is None:

        st.warning(
            "Tu dois d'abord effectuer le diagnostic "
            "pour obtenir ton parcours personnalisé."
        )

        st.info("Rends-toi dans l'espace Diagnostic.")

    else:

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Score obtenu",
                f"{result['score']} %"
            )

        with col2:
            st.metric(
                "Niveau estimé",
                result["level"]
            )

        st.progress(result["score"] / 100)

        st.write(result["description"])

        st.divider()

        st.subheader("📊 Analyse de tes compétences")

        for theme, data in result["themes"].items():

            percentage = round(
                data["correct"] / data["total"] * 100
            )

            st.write(f"**{theme} : {percentage} %**")
            st.progress(percentage / 100)

        st.divider()

        st.subheader("🎯 Tes points forts")

        if result["strengths"]:

            for theme in result["strengths"]:
                st.success(f"Bonne maîtrise : {theme}")

        else:
            st.write(
                "Aucun thème ne dépasse encore le seuil "
                "de maîtrise défini."
            )

        st.subheader("📚 Compétences à renforcer")

        if result["weaknesses"]:

            for theme in result["weaknesses"]:
                st.warning(f"À approfondir : {theme}")

        else:
            st.success(
                "Toutes les compétences évaluées sont maîtrisées."
            )

        st.divider()

        st.subheader("🚀 Ton parcours recommandé")


        level = result["level"]
        modules = LESSONS[level]

        recommended = modules

        for index, module in enumerate(recommended, start=1):

            st.markdown(f"**Step {index} — {module['title']}**")
            st.write(module["description"])

            if st.button("Start lesson", key=f"lesson_{module['id']}"):
                 st.session_state.selected_lesson = module["id"]
                 st.rerun()

        st.info(
            "This learning path is a first recommendation "
            "based on your diagnostic. It may evolve "
            "as you complete the exercises."
        )

        if st.button("Réinitialiser mon diagnostic"):
            st.session_state.diagnostic_answers = {}
            st.session_state.diagnostic_result = None

            for question in DIAGNOSTIC_QUESTIONS:
                key = f"question_{question['id']}"
                if key in st.session_state:
                    del st.session_state[key]

            st.rerun()
        # ==========================================
        # 8.1. AFFICHAGE DES LEÇONS
        # ==========================================

        selected_id = st.session_state.selected_lesson

        if selected_id is not None:

            selected_module = next(
                (
                    module
                    for module in LESSONS[result["level"]]
                    if module["id"] == selected_id
                ),
                None
            )

            if selected_module is not None:

                st.divider()

                render_nova_intro(
                    selected_module,
                    st.session_state.nova_voice
                )
# ==========================================
# 9. TUTEUR IA
# ==========================================

elif page == "🤖 Tuteur IA":

    st.title("🤖 Ton tuteur intelligent")

    st.caption(
        "Pose tes questions sur le Prompt Engineering "
        "en français ou en anglais."
    )

    try:

        with st.spinner(
            "Initialisation de l'assistant pédagogique..."
        ):
            resources = load_rag()

        st.success("Assistant pédagogique prêt.")

    except Exception as error:

        st.error(
            f"Erreur d'initialisation : {error}"
        )

        st.stop()

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if (
                message["role"] == "assistant"
                and message.get("sources")
            ):

                with st.expander("📚 Sources documentaires"):
                    display_sources(message["sources"])

    question = st.chat_input(
        "Pose ta question en français ou en anglais..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Recherche documentaire et génération..."
                ):

                    result = answer_question(
                        question,
                        resources
                    )

                st.markdown(result["answer"])

                with st.expander("📚 Sources documentaires"):
                    display_sources(result["sources"])

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"]
                })

            except Exception as error:

                st.error(
                    f"Une erreur est survenue : {error}"
                )
