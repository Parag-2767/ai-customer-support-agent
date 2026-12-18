
import os
import traceback
import streamlit as st

from src.assistant import CustomerSupportAssistant
from src.tickets import get_all_tickets, update_ticket_status
from src.orders import initialize_demo_orders


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Customer Support Agent",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# LOAD CLOUD SECRETS
# --------------------------------------------------

try:
    if "OLLAMA_API_KEY" in st.secrets:
        os.environ["OLLAMA_API_KEY"] = st.secrets["OLLAMA_API_KEY"]

    if "OLLAMA_CLOUD_MODEL" in st.secrets:
        os.environ["OLLAMA_CLOUD_MODEL"] = st.secrets["OLLAMA_CLOUD_MODEL"]

except Exception:
    # Allows local development without a secrets file.
    pass


# --------------------------------------------------
# INITIALIZE DEMO ORDERS
# --------------------------------------------------

initialize_demo_orders()


# --------------------------------------------------
# LOAD AI ASSISTANT
# --------------------------------------------------

@st.cache_resource
def load_assistant():
    return CustomerSupportAssistant()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🤖 AI Customer Support")

if os.getenv("OLLAMA_API_KEY"):
    st.sidebar.success("Using Ollama Cloud")
    st.sidebar.caption(
        f"LLM Model: {os.getenv('OLLAMA_CLOUD_MODEL', 'gemma4:31b')}"
    )
    st.sidebar.caption("Embeddings: FastEmbed")
else:
    st.sidebar.info("Using Local Ollama")
    st.sidebar.caption("LLM Model: llama3.2")
    st.sidebar.caption("Embeddings: nomic-embed-text")

st.sidebar.divider()

if st.sidebar.button("Clear Conversation", use_container_width=True):
    st.session_state.messages = []
    st.rerun()


# --------------------------------------------------
# MAIN PAGE
# --------------------------------------------------

st.title("🤖 AI Customer Support Automation Agent")

st.markdown(
    "Welcome! Ask me about orders, delivery, returns, "
    "refunds and company policies."
)


# --------------------------------------------------
# LOAD ASSISTANT SAFELY
# --------------------------------------------------

try:
    assistant = load_assistant()

except Exception:
    st.error("Unable to initialize the AI assistant.")

    if os.getenv("OLLAMA_API_KEY"):
        st.warning(
            "Check your Ollama Cloud API key, cloud model availability, "
            "and application logs."
        )
    else:
        st.warning(
            "Check that Ollama is running and both local models "
            "are installed."
        )

    st.code(traceback.format_exc())
    st.stop()


st.success("Customer Support Assistant is ready!")


# --------------------------------------------------
# DISPLAY PREVIOUS CONVERSATION
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("intent"):

            st.caption(
                f"Intent: {message['intent']} | "
                f"Sentiment: {message['sentiment']}"
            )

        if message.get("escalation"):

            st.warning(
                "Human support escalation required. "
                f"Ticket ID: {message['ticket_id']}"
            )

        if message.get("sources"):

            with st.expander("View knowledge sources"):

                for source in message["sources"]:

                    if isinstance(source, dict):
                        st.write(
                            f"Document: {source.get('source', 'Unknown')} | "
                            f"Chunk: {source.get('chunk_id', 'N/A')} | "
                            f"Similarity: {source.get('score', 0):.3f}"
                        )
                    else:
                        st.write(source)


# --------------------------------------------------
# CUSTOMER INPUT
# --------------------------------------------------

question = st.chat_input(
    "Type your customer support question..."
)


# --------------------------------------------------
# GENERATE CHATBOT RESPONSE
# --------------------------------------------------

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Analyzing your question..."):

            try:

                conversation_history = [
                    {
                        "role": message["role"],
                        "content": message["content"]
                    }
                    for message in st.session_state.messages[:-1]
                    if message["role"] in ["user", "assistant"]
                ]

                result = assistant.generate_answer(
                    question,
                    conversation_history=conversation_history
                )

                answer = result["answer"]
                sources = result.get("sources", [])
                intent = result.get("intent", "general")
                sentiment = result.get("sentiment", "neutral")
                escalation = result.get("escalation", False)
                ticket_id = result.get("ticket_id")

                st.markdown(answer)

                # Customer analysis
                st.subheader("Customer Analysis")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Intent", intent.title())

                with col2:
                    st.metric("Sentiment", sentiment.title())

                # Escalation status
                if escalation:

                    st.warning(
                        "This conversation has been flagged "
                        "for human support."
                    )

                    st.success(
                        f"Support ticket created successfully! "
                        f"Ticket ID: {ticket_id}"
                    )

                else:

                    st.info(
                        "No human support escalation required."
                    )

                # Knowledge sources
                if sources:

                    with st.expander("View knowledge sources"):

                        for source in sources:

                            if isinstance(source, dict):
                                st.write(
                                    f"Document: {source.get('source', 'Unknown')} | "
                                    f"Chunk: {source.get('chunk_id', 'N/A')} | "
                                    f"Similarity: {source.get('score', 0):.3f}"
                                )
                            else:
                                st.write(source)

                # Save conversation
                st.session_state.messages.append({

                    "role": "assistant",
                    "content": answer,
                    "sources": sources,
                    "intent": intent,
                    "sentiment": sentiment,
                    "escalation": escalation,
                    "ticket_id": ticket_id

                })

                if escalation:
                    st.rerun()

            except Exception as error:

                st.error(
                    f"Error generating response: {error}"
                )

                st.code(traceback.format_exc())


# --------------------------------------------------
# CUSTOMER ANALYTICS
# --------------------------------------------------

st.divider()
st.header("📊 Customer Support Analytics")

try:

    analytics_tickets = get_all_tickets()

    if analytics_tickets:

        total = len(analytics_tickets)

        intent_counts = {}
        sentiment_counts = {}
        status_counts = {}
        daily_counts = {}

        for ticket in analytics_tickets:

            ticket_id, message, intent, sentiment, status, created_at = ticket

            intent_counts[intent] = intent_counts.get(intent, 0) + 1

            sentiment_counts[sentiment] = (
                sentiment_counts.get(sentiment, 0) + 1
            )

            status_counts[status] = (
                status_counts.get(status, 0) + 1
            )

            date = str(created_at)[:10]

            daily_counts[date] = daily_counts.get(date, 0) + 1

        negative_count = sentiment_counts.get("negative", 0)
        positive_count = sentiment_counts.get("positive", 0)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Tickets", total)
        col2.metric("Negative Sentiment", negative_count)
        col3.metric("Positive Sentiment", positive_count)

        st.subheader("Tickets by Intent")
        st.bar_chart(intent_counts)

        st.subheader("Tickets by Sentiment")
        st.bar_chart(sentiment_counts)

        st.subheader("Tickets by Status")
        st.bar_chart(status_counts)

        st.subheader("Daily Ticket Trend")
        st.line_chart(daily_counts)

    else:

        st.info("No customer analytics available yet.")

except Exception as error:

    st.warning("Unable to load customer analytics.")
    st.caption(str(error))


# --------------------------------------------------
# ADMIN TICKET DASHBOARD
# --------------------------------------------------

st.divider()
st.header("🎫 Admin Ticket Dashboard")

try:

    tickets = get_all_tickets()

    if tickets:

        # Ticket statistics
        total = len(tickets)

        open_count = sum(
            1 for ticket in tickets if ticket[4] == "Open"
        )

        progress_count = sum(
            1 for ticket in tickets if ticket[4] == "In Progress"
        )

        completed_count = sum(
            1 for ticket in tickets
            if ticket[4] in ["Resolved", "Closed"]
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Tickets", total)
        col2.metric("Open", open_count)
        col3.metric("In Progress", progress_count)
        col4.metric("Completed", completed_count)

        st.divider()

        # Filters
        col1, col2 = st.columns(2)

        with col1:

            status_filter = st.selectbox(
                "Filter by Status",
                [
                    "All",
                    "Open",
                    "In Progress",
                    "Resolved",
                    "Closed"
                ]
            )

        with col2:

            search_query = st.text_input(
                "Search by Ticket ID or Customer Message"
            )

        filtered_tickets = tickets

        if status_filter != "All":

            filtered_tickets = [
                ticket for ticket in filtered_tickets
                if ticket[4] == status_filter
            ]

        if search_query:

            search_query = search_query.lower()

            filtered_tickets = [
                ticket for ticket in filtered_tickets
                if search_query in str(ticket[0]).lower()
                or search_query in str(ticket[1]).lower()
            ]

        # Display tickets
        if filtered_tickets:

            for ticket in filtered_tickets:

                ticket_id = ticket[0]
                customer_message = ticket[1]
                intent = ticket[2]
                sentiment = ticket[3]
                status = ticket[4]
                created_at = ticket[5]

                with st.expander(
                    f"Ticket #{ticket_id} | {status} | {intent}"
                ):

                    st.write("**Customer Message:**")
                    st.write(customer_message)

                    st.write(f"**Intent:** {intent}")
                    st.write(f"**Sentiment:** {sentiment}")
                    st.write(f"**Created At:** {created_at}")
                    st.write(f"**Current Status:** {status}")

                    statuses = [
                        "Open",
                        "In Progress",
                        "Resolved",
                        "Closed"
                    ]

                    new_status = st.selectbox(
                        "Update Ticket Status",
                        statuses,
                        index=statuses.index(status),
                        key=f"status_{ticket_id}"
                    )

                    if st.button(
                        "Update Status",
                        key=f"update_{ticket_id}"
                    ):

                        update_ticket_status(
                            ticket_id,
                            new_status
                        )

                        st.success(
                            "Ticket status updated successfully!"
                        )

                        st.rerun()

        else:

            st.info("No tickets match the selected filters.")

    else:

        st.info("No support tickets have been created yet.")

except Exception as error:

    st.error("Unable to load the ticket dashboard.")
    st.caption(str(error))

