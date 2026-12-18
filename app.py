
import traceback
import streamlit as st

from src.assistant import CustomerSupportAssistant
from src.tickets import get_all_tickets, update_ticket_status


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Customer Support Agent",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# LOAD AI ASSISTANT
# --------------------------------------------------

@st.cache_resource
def load_assistant():
    return CustomerSupportAssistant()


# --------------------------------------------------
# INITIALIZE CONVERSATION HISTORY
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# MAIN PAGE
# --------------------------------------------------

st.title("🤖 AI Customer Support Automation Agent")

st.markdown(
    "Welcome! Ask me about orders, delivery, returns, "
    "refunds and company policies."
)


# --------------------------------------------------
# SIDEBAR INFORMATION
# --------------------------------------------------

st.sidebar.title("About this project")

st.sidebar.write("**LLM:** Llama 3.2")
st.sidebar.write("**Embeddings:** Nomic Embed")
st.sidebar.write("**Vector Database:** FAISS")
st.sidebar.write("**Architecture:** RAG + Customer Analysis")


# --------------------------------------------------
# CLEAR CONVERSATION
# --------------------------------------------------

if st.sidebar.button("Clear conversation"):
    st.session_state.messages = []
    st.rerun()


# --------------------------------------------------
# SUPPORT TICKET DASHBOARD
# --------------------------------------------------

st.sidebar.divider()
st.sidebar.subheader("🎫 Support Ticket Dashboard")

try:

    tickets = get_all_tickets()

    # Ticket statistics
    total_tickets = len(tickets)

    open_tickets = sum(
        1 for ticket in tickets
        if ticket[4] == "Open"
    )

    in_progress_tickets = sum(
        1 for ticket in tickets
        if ticket[4] == "In Progress"
    )

    completed_tickets = sum(
        1 for ticket in tickets
        if ticket[4] in ["Resolved", "Closed"]
    )

    st.sidebar.metric("Total Tickets", total_tickets)
    st.sidebar.metric("Open Tickets", open_tickets)
    st.sidebar.metric("In Progress", in_progress_tickets)
    st.sidebar.metric("Completed Tickets", completed_tickets)

    st.sidebar.divider()

    with st.sidebar.expander("View and manage tickets", expanded=True):

        if tickets:

            # Status filter
            status_filter = st.selectbox(
                "Filter by status",
                [
                    "All",
                    "Open",
                    "In Progress",
                    "Resolved",
                    "Closed"
                ]
            )

            # Ticket search
            search_query = st.text_input(
                "Search by ticket ID or message",
                placeholder="Example: 10 or damaged product"
            )

            # Apply filters
            filtered_tickets = []

            for ticket in tickets:

                (
                    ticket_id,
                    message,
                    intent,
                    sentiment,
                    status,
                    created_at
                ) = ticket

                # Status filtering
                if status_filter != "All" and status != status_filter:
                    continue

                # Search filtering
                if search_query:

                    search_text = search_query.lower()

                    id_match = search_text in str(ticket_id)

                    message_match = search_text in message.lower()

                    if not id_match and not message_match:
                        continue

                filtered_tickets.append(ticket)

            st.write(
                f"Showing {len(filtered_tickets)} of {total_tickets} tickets"
            )

            if filtered_tickets:

                for ticket in filtered_tickets:

                    (
                        ticket_id,
                        message,
                        intent,
                        sentiment,
                        status,
                        created_at
                    ) = ticket

                    st.markdown(f"### Ticket #{ticket_id}")

                    st.write("Message:", message)
                    st.write("Intent:", intent)
                    st.write("Sentiment:", sentiment)
                    st.write("Current status:", status)

                    st.caption(f"Created: {created_at}")

                    status_options = [
                        "Open",
                        "In Progress",
                        "Resolved",
                        "Closed"
                    ]

                    current_index = (
                        status_options.index(status)
                        if status in status_options
                        else 0
                    )

                    new_status = st.selectbox(
                        "Update ticket status",
                        status_options,
                        index=current_index,
                        key=f"status_{ticket_id}"
                    )

                    if st.button(
                        "Save status",
                        key=f"save_{ticket_id}"
                    ):

                        update_ticket_status(
                            ticket_id,
                            new_status
                        )

                        st.success(
                            f"Ticket #{ticket_id} updated to {new_status}"
                        )

                        st.rerun()

                    st.divider()

            else:

                st.info("No tickets match your search or filter.")

        else:

            st.info("No support tickets yet.")

except Exception as error:

    st.sidebar.error(
        f"Could not load tickets: {error}"
    )


# --------------------------------------------------
# CUSTOMER ANALYTICS DASHBOARD
# --------------------------------------------------

st.divider()
st.header("📊 Customer Support Analytics")

try:

    analytics_tickets = get_all_tickets()

    if analytics_tickets:

        # Calculate ticket statistics
        total = len(analytics_tickets)

        intent_counts = {}
        sentiment_counts = {}
        status_counts = {}
        daily_counts = {}

        for ticket in analytics_tickets:

            ticket_id, message, intent, sentiment, status, created_at = ticket

            intent = intent or "Unknown"
            sentiment = sentiment or "Unknown"
            status = status or "Unknown"

            intent_counts[intent] = intent_counts.get(intent, 0) + 1
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
            status_counts[status] = status_counts.get(status, 0) + 1

            # Group tickets by creation date
            date = created_at[:10] if created_at else "Unknown"
            daily_counts[date] = daily_counts.get(date, 0) + 1

        # Summary metrics
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Tickets", total)

        with col2:
            st.metric(
                "Negative Sentiment",
                sentiment_counts.get("negative", 0)
            )

        with col3:
            st.metric(
                "Positive Sentiment",
                sentiment_counts.get("positive", 0)
            )

        st.divider()

        # Intent and sentiment charts
        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Tickets by Intent")

            intent_data = [
                {"Intent": key, "Tickets": value}
                for key, value in intent_counts.items()
            ]

            st.bar_chart(
                intent_data,
                x="Intent",
                y="Tickets"
            )

        with col2:

            st.subheader("Customer Sentiment")

            sentiment_data = [
                {"Sentiment": key, "Tickets": value}
                for key, value in sentiment_counts.items()
            ]

            st.bar_chart(
                sentiment_data,
                x="Sentiment",
                y="Tickets"
            )

        # Status and daily trend charts
        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Tickets by Status")

            status_data = [
                {"Status": key, "Tickets": value}
                for key, value in status_counts.items()
            ]

            st.bar_chart(
                status_data,
                x="Status",
                y="Tickets"
            )

        with col2:

            st.subheader("Daily Ticket Trend")

            daily_data = [
                {"Date": key, "Tickets": value}
                for key, value in sorted(daily_counts.items())
            ]

            st.line_chart(
                daily_data,
                x="Date",
                y="Tickets"
            )

    else:

        st.info("Analytics will appear when support tickets are created.")

except Exception as error:

    st.error(f"Could not load analytics: {error}")

# --------------------------------------------------
# LOAD AI ASSISTANT
# --------------------------------------------------

try:

    with st.spinner("Loading AI assistant..."):

        assistant = load_assistant()

except Exception as error:

    st.error(f"Could not load assistant: {error}")

    st.info(
        "Check that Ollama is running and both models "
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
                f"Human support escalation required. "
                f"Ticket ID: {message['ticket_id']}"
            )

        if message.get("sources"):

            with st.expander("View knowledge sources"):

                for source in message["sources"]:

                    st.write(
                        f"Document: {source['source']} | "
                        f"Chunk: {source['chunk_id']} | "
                        f"Similarity: {source['score']:.3f}"
                    )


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
                sources = result["sources"]
                intent = result["intent"]
                sentiment = result["sentiment"]
                escalation = result["escalation"]
                ticket_id = result["ticket_id"]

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
                with st.expander("View knowledge sources"):

                    for source in sources:

                        st.write(
                            f"Document: {source['source']} | "
                            f"Chunk: {source['chunk_id']} | "
                            f"Similarity: {source['score']:.3f}"
                        )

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
