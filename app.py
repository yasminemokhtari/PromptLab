
import streamlit as st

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


# ==========================================
# 4. AFFICHAGE DES SOURCES
# ==========================================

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
        ]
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

elif page == "📝 Diagnostic":

    st.title("📝 Diagnostic initial")

    st.write(
        "Réponds aux huit questions suivantes pour "
        "évaluer tes connaissances en Prompt Engineering."
    )

    st.progress(
        len(st.session_state.diagnostic_answers)
        / len(DIAGNOSTIC_QUESTIONS)
    )

    with st.form("diagnostic_form"):

        answers = {}

        for question in DIAGNOSTIC_QUESTIONS:

            st.markdown(
                f"**Question {question['id']} — "
                f"{question['theme']}**"
            )

            st.write(question["question"])

            previous_answer = st.session_state.diagnostic_answers.get(
                question["id"]
            )

            selected = st.radio(
                "Choisis une réponse :",
                options=list(range(len(question["options"]))),
                format_func=lambda x, opts=question["options"]: opts[x],
                index=previous_answer,
                key=f"question_{question['id']}",
                label_visibility="collapsed"
            )

            answers[question["id"]] = selected

            st.divider()

        submitted = st.form_submit_button(
            "Valider mes réponses",
            type="primary",
            use_container_width=True
        )

    if submitted:

        st.session_state.diagnostic_answers = answers

        result = evaluate_diagnostic(answers)

        st.session_state.diagnostic_result = result

        st.success("Diagnostic terminé !")

        st.rerun()

    if st.session_state.diagnostic_result is not None:

        if st.button("Recommencer le diagnostic"):

            st.session_state.diagnostic_answers = {}
            st.session_state.diagnostic_result = None

            for question in DIAGNOSTIC_QUESTIONS:
                key = f"question_{question['id']}"
                if key in st.session_state:
                    del st.session_state[key]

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

        modules = {
            "Fondamentaux": (
                "Comprendre le Prompt Engineering, "
                "ses objectifs et son utilité."
            ),
            "Structure": (
                "Maîtriser le rôle, le contexte, la tâche, "
                "les contraintes et le format."
            ),
            "Techniques": (
                "Découvrir le Few-shot prompting et "
                "la décomposition des tâches."
            ),
            "Amélioration": (
                "Apprendre à tester, évaluer et améliorer "
                "progressivement ses prompts."
            ),
        }

        if result["level"] == "Débutant":
            recommended = list(modules.keys())

        elif result["level"] == "Intermédiaire":
            recommended = result["weaknesses"] or [
                "Techniques",
                "Amélioration"
            ]

        else:
            recommended = result["weaknesses"] or [
                "Techniques",
                "Amélioration"
            ]

        for index, theme in enumerate(recommended, start=1):

            st.markdown(f"**Étape {index} — {theme}**")
            st.write(modules[theme])

        st.info(
            "Ce parcours est une première recommandation "
            "basée sur le diagnostic. Il pourra évoluer "
            "avec les résultats des exercices."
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
