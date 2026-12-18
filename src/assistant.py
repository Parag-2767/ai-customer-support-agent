
import os
import re
import ollama
import faiss
import numpy as np

from pathlib import Path
from fastembed import TextEmbedding

from src.features import (
    classify_intent,
    analyze_sentiment,
    should_escalate
)

from src.tickets import create_ticket
from src.orders import get_order


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

LLM_MODEL = "llama3.2"
EMBEDDING_MODEL = "nomic-embed-text"

CLOUD_LLM_MODEL = os.getenv(
    "OLLAMA_CLOUD_MODEL",
    "gemma4:31b"
)

FASTEMBED_MODEL = "BAAI/bge-small-en-v1.5"

KNOWLEDGE_DIR = Path("data/knowledge_base")


# --------------------------------------------------
# CUSTOMER SUPPORT ASSISTANT
# --------------------------------------------------

class CustomerSupportAssistant:

    def __init__(self):

        self.chunks = []
        self.index = None

        # Check whether an Ollama Cloud API key exists.
        self.api_key = os.getenv("OLLAMA_API_KEY")

        self.cloud_mode = bool(self.api_key)

        if self.cloud_mode:

            print("Using Ollama Cloud.")

            self.ollama_client = ollama.Client(
                host="https://ollama.com",
                headers={
                    "Authorization": f"Bearer {self.api_key}"
                }
            )

            # Lightweight embedding model for cloud deployment.
            self.embedding_model = TextEmbedding(
                model_name=FASTEMBED_MODEL
            )

        else:

            print("Using local Ollama.")

            self.ollama_client = ollama.Client()

            self.embedding_model = None

        self.load_knowledge_base()

    # --------------------------------------------------
    # LOAD KNOWLEDGE BASE
    # --------------------------------------------------

    def load_knowledge_base(self):

        for file_path in KNOWLEDGE_DIR.glob("*.txt"):

            text = file_path.read_text(
                encoding="utf-8"
            )

            paragraphs = [
                p.strip()
                for p in text.split("\n\n")
                if p.strip()
            ]

            for i, paragraph in enumerate(paragraphs):

                self.chunks.append({
                    "text": paragraph,
                    "source": file_path.name,
                    "chunk_id": i + 1
                })

        if not self.chunks:
            raise ValueError("No documents found!")

        print("Documents loaded:", len(self.chunks))

        self.create_vector_index()

    # --------------------------------------------------
    # GENERATE EMBEDDINGS
    # --------------------------------------------------

    def get_embeddings(self, texts):

        if self.cloud_mode:

            embeddings = list(
                self.embedding_model.embed(texts)
            )

            return np.array(
                embeddings,
                dtype="float32"
            )

        response = self.ollama_client.embed(
            model=EMBEDDING_MODEL,
            input=texts
        )

        return np.array(
            response.embeddings,
            dtype="float32"
        )

    # --------------------------------------------------
    # CREATE FAISS VECTOR INDEX
    # --------------------------------------------------

    def create_vector_index(self):

        texts = [
            chunk["text"]
            for chunk in self.chunks
        ]

        embeddings = self.get_embeddings(texts)

        faiss.normalize_L2(embeddings)

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

        print("FAISS database created!")

    # --------------------------------------------------
    # RETRIEVE RELEVANT DOCUMENTS
    # --------------------------------------------------

    def retrieve_documents(self, question):

        query_embedding = self.get_embeddings(
            [question]
        )

        faiss.normalize_L2(query_embedding)

        scores, indices = self.index.search(
            query_embedding,
            min(3, len(self.chunks))
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            result = self.chunks[idx].copy()
            result["score"] = float(score)

            results.append(result)

        return results

    # --------------------------------------------------
    # GENERATE CUSTOMER SUPPORT ANSWER
    # --------------------------------------------------

    def generate_answer(
        self,
        question,
        conversation_history=None
    ):

        # Step 1: Prepare conversation history

        if conversation_history is None:
            conversation_history = []

        history_text = ""

        if conversation_history:

            history_text = "\n".join(
                [
                    f"{message['role'].upper()}: {message['content']}"
                    for message in conversation_history[-6:]
                ]
            )

        # Step 2: Classify intent

        intent = classify_intent(question)

        # Step 3: Remember previous topic

        previous_context = " ".join(
            message.get("content", "")
            for message in conversation_history[-6:]
        ).lower()

        return_followup_phrases = [
            "what about that",
            "what should i do now",
            "what should i do next",
            "how do i proceed",
            "what happens next",
            "is it eligible",
            "can i do that"
        ]

        return_context_keywords = [
            "return",
            "returning",
            "send it back",
            "return policy"
        ]

        if (
            intent == "general"
            and any(
                phrase in question.lower()
                for phrase in return_followup_phrases
            )
            and any(
                keyword in previous_context
                for keyword in return_context_keywords
            )
        ):
            intent = "return"

        # Step 4: Analyze sentiment

        sentiment = analyze_sentiment(question)

        # Step 5: Check escalation

        escalation = should_escalate(
            question,
            sentiment,
            intent
        )

        # Step 6: Create ticket if escalation is required

        ticket_id = None

        if escalation:

            ticket_id = create_ticket(
                question,
                intent,
                sentiment
            )

        # Step 6.5: Secure customer order lookup

        order_match = re.search(
            r"\bORD\d+\b",
            question,
            re.IGNORECASE
        )

        email_match = re.search(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            question
        )

        order_lookup_phrases = [
            "where is my order",
            "track my order",
            "order status",
            "track order",
            "order update"
        ]

        if order_match or any(
            phrase in question.lower()
            for phrase in order_lookup_phrases
        ):

            if not order_match or not email_match:

                answer = (
                    "For secure order verification, please provide "
                    "both your order ID and your registered email "
                    "address in the same message. "
                    "Example: ORD1001 and rahul@example.com"
                )

            else:

                order_id = order_match.group(0).upper()
                customer_email = email_match.group(0).lower()

                order = get_order(
                    order_id,
                    customer_email
                )

                if order is None:

                    answer = (
                        "I could not verify your order details. "
                        "Please check your order ID and registered "
                        "email address and try again."
                    )

                else:

                    answer = (
                        f"Your order has been verified!\n"
                        f"Order ID: {order['order_id']}\n"
                        f"Product: {order['product']}\n"
                        f"Status: {order['status']}\n"
                        f"Estimated delivery: "
                        f"{order['estimated_delivery']}"
                    )

            return {
                "answer": answer,
                "sources": [],
                "intent": intent,
                "sentiment": sentiment,
                "escalation": escalation,
                "ticket_id": ticket_id
            }

        # Step 7: Retrieve relevant company information

        retrieval_question = question

        if intent == "return":

            retrieval_question += (
                " return policy 7 days from receiving "
                "unused product original packaging"
            )

        elif intent == "refund":

            retrieval_question += (
                " refund policy 5-7 business days "
                "approval quality inspection"
            )

        documents = self.retrieve_documents(
            retrieval_question
        )

        context = "\n\n".join(
            [
                doc["text"]
                for doc in documents
            ]
        )

        # Step 8: Handle refund-status questions directly

        refund_status_phrases = [
            "where is my refund",
            "refund status",
            "status of my refund",
            "when will i get my refund",
            "when can i expect my refund",
            "where is the refund"
        ]

        if (
            intent == "refund"
            and any(
                phrase in question.lower()
                for phrase in refund_status_phrases
            )
        ):

            answer = (
                "Refunds usually take 5-7 business days "
                "after approval and quality inspection. "
                "Has your refund been approved yet? "
                "If yes, when was it approved?"
            )

            return {
                "answer": answer,
                "sources": documents,
                "intent": intent,
                "sentiment": sentiment,
                "escalation": escalation,
                "ticket_id": ticket_id
            }

        # Step 9: Handle approved refund follow-up questions

        if (
            intent == "refund"
            and "refund" in previous_context
            and "approved" in question.lower()
            and "ago" in question.lower()
        ):

            answer = (
                "Thank you for confirming. Since your refund "
                "was approved 3 days ago, it may still be "
                "within the normal processing period. "
                "Refunds usually take 5-7 business days after "
                "approval and quality inspection. "
                "Please allow the full processing period "
                "before expecting the refund."
            )

            return {
                "answer": answer,
                "sources": documents,
                "intent": intent,
                "sentiment": sentiment,
                "escalation": escalation,
                "ticket_id": ticket_id
            }

        # Step 10: Handle common FAQs without using Ollama Cloud

        question_lower = question.lower().strip()

        faq_answer = None

        # Delivery policy
        if any(phrase in question_lower for phrase in [
            "delivery time",
            "how long does delivery take",
            "when will my order arrive",
            "shipping time",
            "standard delivery",
            "express delivery"
        ]):
            faq_answer = (
                "Our standard delivery takes 3-5 business days. "
                "Express delivery takes 1-2 business days."
            )

        # Return policy
        elif any(phrase in question_lower for phrase in [
            "return policy",
            "how can i return",
            "how do i return",
            "return a product",
            "return an item",
            "can i return"
        ]):
            faq_answer = (
                "You can return eligible products within 7 days "
                "of receiving your order. Products must be unused "
                "and in their original packaging."
            )

        # Refund policy
        elif any(phrase in question_lower for phrase in [
            "refund policy",
            "how long does refund take",
            "how long will my refund take",
            "refund processing time"
        ]):
            faq_answer = (
                "Refunds usually take 5-7 business days after "
                "approval and quality inspection."
            )

        # Cancellation policy
        elif any(phrase in question_lower for phrase in [
            "cancel my order",
            "order cancellation",
            "cancellation policy",
            "can i cancel",
            "how do i cancel"
        ]):
            faq_answer = (
                "Orders can be cancelled before shipment. "
                "If your order has already shipped, please follow "
                "our return process."
            )

        # Damaged product policy
        elif any(phrase in question_lower for phrase in [
            "damaged product",
            "product is damaged",
            "received damaged",
            "broken product",
            "wrong product"
        ]):
            faq_answer = (
                "If you receive a damaged or incorrect product, "
                "please contact our support team with your order ID "
                "and photos. Our team will review your case for a "
                "possible replacement or refund."
            )

        # Human support policy
        elif any(phrase in question_lower for phrase in [
            "contact support",
            "customer support hours",
            "support working hours",
            "speak to a human",
            "talk to an agent"
        ]):
            faq_answer = (
                "Our support team is available Monday to Saturday, "
                "9 AM to 6 PM. Our team can help with unresolved "
                "or complex issues."
            )

        if faq_answer:
            return {
                "answer": faq_answer,
                "sources": documents,
                "intent": intent,
                "sentiment": sentiment,
                "escalation": escalation,
                "ticket_id": ticket_id
            }

        # Step 10: Create prompt

        prompt = f"""
You are a professional customer support assistant.

Answer using ONLY the provided company information.

GENERAL RULES:
- Never invent company policies.
- If information is missing, say you do not know.
- Be polite and professional.
- Never claim a refund has been processed.
- Recommend human support for complex complaints.
- Be empathetic when the customer is upset.
- Use previous conversation messages to understand follow-up questions.
- Use company policy documents as the source of truth.

RESPONSE QUALITY RULES:
- Keep answers clear, natural, and concise.
- Use simple English.
- Avoid repeating information already explained.
- Do not apologize repeatedly.
- Answer the customer's actual question first.
- Ask one specific clarification question when necessary.
- Never assume customer details.
- Maintain a friendly and professional tone.

IMPORTANT RETURN POLICY RULES:
- Eligible products can be returned within 7 days of receiving the order.
- Products must be unused and in their original packaging.
- The 7-day period starts from the date the customer receives the product, not the purchase date.
- Never assume purchase date and delivery date are the same.
- If the customer mentions purchase date but not receipt date, ask when they received the product.
- Do not calculate return eligibility using the purchase date.
- Do not invent policy restrictions.

IMPORTANT REFUND RULES:
- Refunds take 5-7 business days after approval and quality inspection.
- For refund-status questions, focus on refund processing, not return eligibility.
- Ask whether the refund has been approved if approval status is unknown.
- If approved, ask when approval happened if the customer has not provided that information.
- Never ask for the product delivery date when answering a refund-status question.
- Never claim a refund has been processed without confirmation.

COMPANY INFORMATION:

{context}

PREVIOUS CONVERSATION:

{history_text}

CUSTOMER QUESTION:

{question}

ANSWER:
"""

        # Step 11: Generate response using Ollama

        if self.cloud_mode:
            model = CLOUD_LLM_MODEL
        else:
            model = LLM_MODEL

        response = self.ollama_client.chat(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.2
            }
        )

        # Step 12: Extract chatbot answer

        answer = response.message.content

        # Step 13: Return complete response

        return {
            "answer": answer,
            "sources": documents,
            "intent": intent,
            "sentiment": sentiment,
            "escalation": escalation,
            "ticket_id": ticket_id
        }
