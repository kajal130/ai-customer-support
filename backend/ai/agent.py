
import re

from sqlalchemy.orm import Session

from models import Ticket

from ai.tools import (
    get_order_status,
    escalate_to_human
)

from ai.rag import (
    retrieve_policies,
    get_policy_context
)


# ==============================
# INTENT DETECTION
# ==============================

def detect_intent(message: str):

    message = message.lower().strip()

    if message in [
        "hi", "hello", "hey",
        "good morning", "good evening"
    ]:
        return "greeting"

    if any(phrase in message for phrase in [
        "talk to a human",
        "human agent",
        "human support",
        "connect me to",
        "talk to an agent",
        "escalate my ticket"
    ]):
        return "escalation"

    if "refund" in message:

        if any(phrase in message for phrase in [
            "i want a refund",
            "request a refund",
            "refund my order",
            "give me a refund",
            "refund my money"
        ]):
            return "refund_request"

        return "policy"

    if any(phrase in message for phrase in [
        "order status",
        "track my order",
        "where is my order",
        "where is order",
        "my order status",
        "has my order shipped",
        "when will my order",
        "when will my headphones"
    ]):
        return "order_status"

    return "policy"


# ==============================
# MAIN AI AGENT
# ==============================

def run_agent(
    db: Session,
    user_id: int,
    ticket_id: int,
    message: str
):

    message = message.strip()

    if not message or len(message) > 5000:
        return {
            "success": False,
            "response": "Invalid message."
        }

    # Verify ticket ownership
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == user_id
    ).first()

    if ticket is None:
        return {
            "success": False,
            "response": "Ticket not found."
        }

    if ticket.status == "closed":
        return {
            "success": False,
            "response": "This ticket is closed."
        }

    intent = detect_intent(message)

    # GREETING
    if intent == "greeting":

        return {
            "success": True,
            "intent": intent,
            "response": (
                "Hello! I am your customer support "
                "assistant. How can I help you today?"
            )
        }

    # ORDER STATUS
    if intent == "order_status":

        order_id = ticket.order_id

        # Check whether an order ID was mentioned
        match = re.search(
            r"\border\s*#?\s*(\d+)\b",
            message.lower()
        )

        if match:
            order_id = int(match.group(1))

        if order_id is None:
            return {
                "success": True,
                "intent": intent,
                "response": (
                    "Please provide your order ID."
                )
            }

        result = get_order_status(
            db,
            user_id,
            order_id
        )

        if not result["success"]:
            return {
                "success": False,
                "intent": intent,
                "response": result["message"]
            }

        response = (
            f"Your order #{result['order_id']} "
            f"for {result['product_name']} "
            f"is currently {result['status']}. "
            f"Order amount: INR {result['amount']}."
        )

        return {
            "success": True,
            "intent": intent,
            "response": response,
            "tool_used": "get_order_status"
        }

    # HUMAN ESCALATION
    if intent == "escalation":

        result = escalate_to_human(
            db,
            user_id,
            ticket_id,
            message
        )

        return {
            "success": result["success"],
            "intent": intent,
            "response": result["message"],
            "tool_used": "escalate_to_human"
        }

    # REFUND REQUEST
    if intent == "refund_request":

        if ticket.order_id is None:
            return {
                "success": False,
                "intent": intent,
                "response": (
                    "Please use a ticket linked "
                    "to your order."
                )
            }

        return {
            "success": True,
            "intent": intent,
            "response": (
                f"You requested a refund for "
                f"order #{ticket.order_id}. "
                "Please provide the refund amount "
                "and reason, and confirm your request. "
                "Refunds above INR 5000 require "
                "human approval."
            ),
            "requires_confirmation": True
        }

    # POLICY RETRIEVAL
    policies = retrieve_policies(message)

    if policies:

        context = get_policy_context(message)

        return {
            "success": True,
            "intent": "policy",
            "response": context,
            "tool_used": "get_policy_context",
            "sources": [
                policy["title"]
                for policy in policies
            ]
        }

    # FALLBACK RESPONSE
    return {
        "success": True,
        "intent": "unknown",
        "response": (
            "I could not find relevant information "
            "for your question. Please provide more "
            "details or request human assistance."
        )
    }
