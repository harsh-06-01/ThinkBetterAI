
import streamlit as st
import pandas as pd
import altair as alt

from database import (
    initialize_database,
    authenticate_user,
    get_learners,
    save_framework,
    get_active_framework,
    create_session,
    get_learner_sessions,
    get_session,
    get_framework_by_id,
    save_message,
    get_session_messages,
    initialize_evaluations_table,
    save_evaluation,
    get_evaluation,
    get_coach_learner_progress
)

from ai_coach import generate_coaching_response
from evaluation import evaluate_thinking



st.set_page_config(
    page_title="ThinkBetter AI",
    page_icon="🧠",
    layout="wide"
)


# Initialize database when the app starts
@st.cache_resource
def setup_database():
    initialize_database()
    initialize_evaluations_table()
    return True


setup_database()


# Store logged-in user
if "user" not in st.session_state:
    st.session_state.user = None


# Login page

def login_page():

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.title("🧠 ThinkBetter AI")

        st.markdown(
            "### Better thinking. Better decisions."
        )

        st.write(
            "An AI-powered coaching platform that "
            "helps people challenge assumptions, "
            "explore alternatives and develop "
            "independent reasoning."
        )

        st.divider()

        with st.form("login_form"):

            st.subheader("Welcome back")

            username = st.text_input(
                "Username",
                placeholder="Enter your username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Sign in",
                use_container_width=True,
                type="primary"
            )

            if submitted:

                user = authenticate_user(
                    username.strip(),
                    password
                )

                if user:

                    st.session_state.user = user
                    st.rerun()

                else:

                    st.error(
                        "Invalid username or password."
                    )

        with st.expander("Explore the demo accounts"):

            st.markdown(
                "**Coach**\n\n"
                "Username: `coach`\n\n"
                "Password: `coach123`"
            )

            st.divider()

            st.markdown(
                "**Learner**\n\n"
                "Username: `learner`\n\n"
                "Password: `learner123`"
            )

        st.divider()

        st.caption(
            "Research prototype | AI-assisted coaching"
        )

        st.caption(
            "Use fictional examples only. Learner "
            "inputs are processed by Google Gemini. "
            "This application is not a mental health "
            "assessment or therapy service."
        )


def display_coach_progress(
    coach_id,
    learner_id
):

    st.subheader("Learner progress")

    st.caption(
        "Monitor reasoning progress without "
        "accessing private learner conversations."
    )

    sessions = get_coach_learner_progress(
        coach_id,
        learner_id
    )

    if not sessions:

        st.info(
            "The learner has not started any "
            "coaching sessions yet."
        )

        return

    total_sessions = len(sessions)

    completed_sessions = [
        session for session in sessions
        if session["final_score"] is not None
        and session["baseline_score"] is not None
    ]

    completed_count = len(completed_sessions)

    completion_rate = (
        completed_count / total_sessions
    ) * 100

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total sessions",
        total_sessions
    )

    col2.metric(
        "Completed sessions",
        completed_count
    )

    col3.metric(
        "Completion rate",
        f"{completion_rate:.0f}%"
    )

    if not completed_sessions:

        st.info(
            "Reasoning scores will appear after "
            "the learner completes a session."
        )

        return

    average_baseline = sum(
        s["baseline_score"]
        for s in completed_sessions
    ) / completed_count

    average_final = sum(
        s["final_score"]
        for s in completed_sessions
    ) / completed_count

    average_improvement = (
        average_final - average_baseline
    )

    st.divider()

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Average baseline",
        f"{average_baseline:.1f}/100"
    )

    col5.metric(
        "Average final score",
        f"{average_final:.1f}/100"
    )

    col6.metric(
        "Average score change",
        f"{average_improvement:+.1f} points"
    )

    st.caption(
        "These are experimental AI-estimated "
        "reasoning scores, not scientifically "
        "validated measurements."
    )

    st.divider()

    st.subheader("Reasoning score comparison")

    comparison = pd.DataFrame({
        "Stage": [
            "Baseline",
            "Final"
        ],
        "Score": [
            average_baseline,
            average_final
        ]
    })

    
    chart = alt.Chart(comparison).mark_bar(
        cornerRadiusTopLeft=6,
        cornerRadiusTopRight=6,
        size=90
    ).encode(
        x=alt.X(
            "Stage:N",
            sort=["Baseline", "Final"],
            title=None,
            axis=alt.Axis(labelAngle=0)
        ),
        y=alt.Y(
            "Score:Q",
            title="Reasoning score",
            scale=alt.Scale(domain=[0, 100])
        ),
        color=alt.Color(
            "Stage:N",
            scale=alt.Scale(
                domain=["Baseline", "Final"],
                range=["#94A3B8", "#0F766E"]
            ),
            legend=None
        ),
        tooltip=[
            "Stage",
            alt.Tooltip("Score:Q", format=".1f")
        ]
    ).properties(
        height=280
    )

    labels = chart.mark_text(
        dy=-12,
        fontSize=14,
        fontWeight="bold"
    ).encode(
        text=alt.Text("Score:Q", format=".1f"),
        color=alt.value("#1E293B")
    )

    st.altair_chart(
        chart + labels,
        use_container_width=True
    )


    if completed_count > 1:

        st.subheader("Progress across sessions")

        trend = pd.DataFrame([
            {
                "Session": str(s["session_id"]),
                "Baseline": s["baseline_score"],
                "Final": s["final_score"]
            }
            for s in completed_sessions
        ])

        st.line_chart(
            trend,
            x="Session",
            y=["Baseline", "Final"]
        )

    st.divider()

    st.subheader("Session history")

    history = []

    for session in sessions:

        baseline = session["baseline_score"]
        final = session["final_score"]

        completed = (
            baseline is not None
            and final is not None
        )

        history.append({
            "Session": session["session_id"],
            "Framework": session["framework_id"],
            "Status": (
                "Completed"
                if completed
                else "In progress"
            ),
            "Baseline": baseline,
            "Final": final,
            "Score change": (
                final - baseline
                if completed
                else None
            ),
            "Created": session["created_at"]
        })

    st.dataframe(
        pd.DataFrame(history),
        hide_index=True,
        use_container_width=True
    )

    st.info(
        "Privacy by design: The coach can view "
        "session statistics and reasoning scores, "
        "but not the learner's private problems, "
        "messages or final reflections."
    )

# Coach dashboard

def coach_dashboard():

    st.title("🎓 Coach Dashboard")

    st.markdown("### Guide thinking, not decisions.")

    st.write(
        "Define coaching objectives and thinking "
        "principles. ThinkBetter AI translates your "
        "intent into personalised coaching questions."
    )

    st.info(
        "You can monitor learner progress without "
        "accessing their private conversations "
        "or final reflections."
    )

    st.divider()

    coach_id = st.session_state.user["id"]

    learners = get_learners()

    if not learners:
        st.warning("No learners are available.")
        return

    learner_options = {
        learner["username"]: learner["id"]
        for learner in learners
    }

    selected_learner = st.selectbox(
        "Select learner",
        options=list(learner_options.keys())
    )

    learner_id = learner_options[selected_learner]

    active_framework = get_active_framework(
        learner_id,
        coach_id
    )

    available_principles = [
        "Challenge assumptions",
        "Consider alternative solutions",
        "Evaluate evidence",
        "Avoid impulsive decisions",
        "Consider long-term consequences",
        "Identify potential biases",
        "Break complex problems into smaller parts"
    ]

    st.subheader("Create coaching framework")

    default_objective = (
        active_framework["objective"]
        if active_framework
        else ""
    )

    default_principles = (
        active_framework["principles"]
        if active_framework
        else available_principles[:3]
    )

    with st.form(f"framework_form_{learner_id}"):

        objective = st.text_area(
            "Coaching objective",
            value=default_objective,
            placeholder=(
                "Example: Improve critical thinking "
                "and decision-making."
            ),
            height=100
        )

        principles = st.multiselect(
            "Select thinking principles",
            options=available_principles,
            default=default_principles
        )

        st.caption(
            "The AI will use these principles to "
            "guide the learner's thinking."
        )

        save_button = st.form_submit_button(
            "Save coaching framework",
            use_container_width=True
        )

        if save_button:

            if not objective.strip():
                st.error("Please enter a coaching objective.")

            elif not principles:
                st.error("Select at least one thinking principle.")

            else:

                save_framework(
                    coach_id,
                    learner_id,
                    objective,
                    principles
                )

                st.session_state.framework_saved = True
                st.rerun()

    if st.session_state.pop("framework_saved", False):
        st.success("Coaching framework saved successfully!")

    st.divider()

    st.subheader("Active coaching framework")

    if active_framework:

        st.write("**Coaching objective:**")
        st.write(active_framework["objective"])

        st.write("**Thinking principles:**")

        for principle in active_framework["principles"]:
            st.write(f"• {principle}")

        st.caption(
            f"Framework version: {active_framework['id']}"
        )

    else:
        st.info("No coaching framework has been created yet.")

    st.divider()

    display_coach_progress(
        coach_id,
        learner_id
    )


def coaching_chat(session, learner_id):

    session_id = session["id"]

    framework = get_framework_by_id(
        session["framework_id"],
        learner_id
    )

    if framework is None:
        st.error("Coaching framework not found.")
        return

    st.subheader("AI Coaching Conversation")

    st.caption(
        "ThinkBetter AI helps you reflect and "
        "develop independent reasoning."
    )

    st.caption(
        f"Coaching framework version: "
        f"{framework['id']}"
    )

    with st.chat_message("user"):
        st.write(session["problem"])

    messages = get_session_messages(
        session_id,
        learner_id
    )

    for message in messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Generate the initial response or retry
    # an unanswered learner message.

    needs_response = (
        not messages
        or messages[-1]["role"] == "user"
    )

    if needs_response:

        button_label = (
            "Begin AI coaching"
            if not messages
            else "Generate AI response"
        )

        if st.button(
            button_label,
            key=f"generate_{session_id}"
        ):

            try:
                with st.spinner("AI Coach is thinking..."):

                    response = generate_coaching_response(
                        objective=framework["objective"],
                        principles=framework["principles"],
                        problem=session["problem"],
                        conversation_history=[
                            {
                                "role": m["role"],
                                "content": m["content"]
                            }
                            for m in messages
                        ]
                    )

                    save_message(
                        session_id,
                        learner_id,
                        "assistant",
                        response
                    )

                st.rerun()

            except Exception:
                st.error(
                    "Unable to generate an AI response. "
                    "Please try again."
                )

        return

    # Accept the learner's next response.

    user_input = st.chat_input(
        "Type your response...",
        key=f"chat_{session_id}",
        max_chars=2000
    )

    if user_input and user_input.strip():

        save_message(
            session_id,
            learner_id,
            "user",
            user_input
        )

        messages = get_session_messages(
            session_id,
            learner_id
        )

        try:
            with st.spinner("AI Coach is thinking..."):

                response = generate_coaching_response(
                    objective=framework["objective"],
                    principles=framework["principles"],
                    problem=session["problem"],
                    conversation_history=[
                        {
                            "role": m["role"],
                            "content": m["content"]
                        }
                        for m in messages
                    ]
                )

                save_message(
                    session_id,
                    learner_id,
                    "assistant",
                    response
                )

        except Exception:
            st.session_state[
                f"ai_error_{session_id}"
            ] = True

        st.rerun()

def display_evaluation(evaluation):

    baseline = evaluation["baseline_details"]
    final = evaluation["final_details"]

    improvement = (
        final["total_score"]
        - baseline["total_score"]
    )

    st.subheader("Your thinking progress")

    st.caption(
        "Experimental AI-estimated reasoning scores. "
        "These are not scientifically validated "
        "psychological assessments."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Baseline score",
        f"{baseline['total_score']}/100"
    )

    col2.metric(
        "Final score",
        f"{final['total_score']}/100"
    )

    col3.metric(
        "Score change",
        f"{improvement:+d} points"
    )

    st.divider()

    st.subheader("Detailed evaluation")

    dimensions = {
        "identifying_assumptions":
            "Identifying assumptions",
        "evidence_based_reasoning":
            "Evidence-based reasoning",
        "considering_alternatives":
            "Considering alternatives",
        "logical_reasoning":
            "Logical reasoning",
        "decision_clarity":
            "Decision clarity"
    }

    for key, label in dimensions.items():

        st.write(f"**{label}**")

        left, right = st.columns(2)

        with left:

            st.caption(
                f"Baseline: {baseline[key]}/20"
            )

            st.progress(baseline[key] / 20)

        with right:

            st.caption(
                f"Final: {final[key]}/20"
            )

            st.progress(final[key] / 20)

    st.subheader("AI feedback")

    st.info(final["feedback"])

    with st.expander("Your final reflection"):

        st.write(
            evaluation["final_reflection"]
        )


def session_evaluation(session, learner_id):

    session_id = session["id"]

    existing = get_evaluation(
        session_id,
        learner_id
    )

    if existing:

        st.success("Coaching session completed.")

        display_evaluation(existing)

        return

    messages = get_session_messages(
        session_id,
        learner_id
    )

    learner_messages = [
        message for message in messages
        if message["role"] == "user"
    ]

    st.divider()

    st.subheader("Complete coaching session")

    if len(learner_messages) < 2:

        st.caption(
            "Respond to at least two coaching "
            "questions before completing the session."
        )

        return

    st.caption(
        "Reflect independently on how your thinking "
        "has changed. Explain your assumptions, "
        "available evidence, alternative options "
        "and intended next steps."
    )

    with st.form(
        f"evaluation_form_{session_id}"
    ):

        reflection = st.text_area(
            "Your final reflection",
            height=200,
            max_chars=4000,
            placeholder=(
                "Initially I believed... "
                "After reflecting, I now think... "
                "My next steps are..."
            )
        )

        complete = st.form_submit_button(
            "Complete and evaluate session",
            use_container_width=True
        )

        if complete:

            if not reflection.strip():

                st.error(
                    "Please enter your final reflection."
                )

            else:

                try:

                    with st.spinner(
                        "Evaluating your thinking..."
                    ):

                        baseline = evaluate_thinking(
                            session["problem"],
                            session["problem"]
                        )

                        final = evaluate_thinking(
                            session["problem"],
                            reflection
                        )

                        save_evaluation(
                            session_id,
                            learner_id,
                            reflection,
                            baseline,
                            final
                        )

                    st.rerun()

                except Exception:

                    st.error(
                        "Evaluation could not be "
                        "completed. Please try again."
                    )

# Learner dashboard

def learner_dashboard():

    st.title("🧠 Learner Dashboard")

    st.markdown("### Think independently. Decide confidently.")

    st.write(
        "Explore your challenges through guided "
        "reflection, question your assumptions "
        "and discover alternative perspectives."
    )

    st.caption(
        "Your coach can see progress scores, "
        "but not your conversations or reflections "
        "through the coach dashboard. Your inputs "
        "are processed by Google Gemini."
    )

    learner_id = st.session_state.user["id"]

    framework = get_active_framework(learner_id)

    if framework is None:

        st.warning(
            "Your coaching framework has not been "
            "created yet."
        )

        return

    st.divider()

    st.subheader("Your coaching focus")

    st.info(framework["objective"])

    with st.expander("Your thinking principles"):

        for principle in framework["principles"]:
            st.write(f"• {principle}")

    st.divider()

    st.subheader("Start a new coaching session")

    st.caption(
        "Describe a problem or decision you would "
        "like to think through. Use fictional examples "
        "and avoid sharing sensitive personal information."
    )

    with st.form("new_session_form"):

        problem = st.text_area(
            "What is on your mind?",
            placeholder=(
                "Example: I am struggling to decide "
                "between two career opportunities."
            ),
            height=150,
            max_chars=2000
        )

        start_button = st.form_submit_button(
            "Start coaching session",
            use_container_width=True
        )

        if start_button:

            if not problem.strip():

                st.error("Please describe your problem.")

            else:

                session_id = create_session(
                    learner_id,
                    framework["id"],
                    problem
                )

                st.session_state.active_session_id = session_id

                st.session_state.session_created = True

                st.rerun()

    if st.session_state.pop("session_created", False):

        st.success("Coaching session created successfully!")

    if "active_session_id" in st.session_state:

        session = get_session(
            st.session_state.active_session_id,
            learner_id
        )

        if session:

            st.divider()

            st.subheader("Current coaching session")

            if st.session_state.pop(
                f"ai_error_{session['id']}", False
            ):

                st.warning(
                    "Your message was saved, but the AI "
                    "could not respond. Please try again."
                )

            if session["final_score"] is None:

                coaching_chat(session, learner_id)

            else:

                st.info(
                    "This coaching session is complete."
                )

                with st.expander("View conversation"):

                    with st.chat_message("user"):
                        st.write(session["problem"])

                    for message in get_session_messages(
                        session["id"], learner_id
                    ):
                        with st.chat_message(
                            message["role"]
                        ):
                            st.write(message["content"])

            session_evaluation(session, learner_id)

            if st.button("Close current session"):

                st.session_state.pop(
                    "active_session_id", None
                )

                st.rerun()

    st.divider()

    st.subheader("Previous coaching sessions")

    sessions = get_learner_sessions(learner_id)

    if not sessions:

        st.info("You have not started any sessions yet.")

    else:

        for session in sessions:

            with st.expander(
                f"Session #{session['id']} — "
                f"{session['created_at']}"
            ):

                st.write(session["problem"])

                st.caption(
                    f"Framework version: "
                    f"{session['framework_id']}"
                )

                if st.button(
                    "Open session",
                    key=f"open_session_{session['id']}"
                ):

                    st.session_state.active_session_id = (
                        session["id"]
                    )

                    st.rerun()


# Main application
if st.session_state.user is None:

    login_page()

else:

    user = st.session_state.user

    with st.sidebar:

        st.title("ThinkBetter AI")

        st.write(f"Welcome, **{user['username']}**")

        st.caption(f"Role: {user['role'].title()}")

        st.divider()

        if st.button("Logout", use_container_width=True):

            st.session_state.clear()
            st.rerun()

    if user["role"] == "coach":

        coach_dashboard()

    elif user["role"] == "learner":

        learner_dashboard()
