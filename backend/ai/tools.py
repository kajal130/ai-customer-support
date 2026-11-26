
from decimal import Decimal, InvalidOperation

from sqlalchemy import func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import Order, Refund, Ticket


# ==============================
# ORDER LOOKUP TOOL
# ==============================

def get_order_status(
    db: Session,
    user_id: int,
    order_id: int
):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user_id
    ).first()

    if order is None:
        return {
            "success": False,
            "message": "Order not found"
        }

    return {
        "success": True,
        "order_id": order.id,
        "product_name": order.product_name,
        "amount": str(order.amount),
        "status": order.status,
        "created_at": (
            order.created_at.isoformat()
            if order.created_at else None
        )
    }


# ==============================
# REFUND TOOL
# ==============================

REFUND_APPROVAL_LIMIT = Decimal("5000.00")


def request_refund(
    db: Session,
    user_id: int,
    order_id: int,
    ticket_id: int,
    amount: Decimal,
    reason: str
):

    # Validate refund amount
    try:
        amount = Decimal(str(amount))

        if (
            not amount.is_finite()
            or amount <= 0
            or amount > Decimal("9999999999.99")
            or amount != amount.quantize(Decimal("0.01"))
        ):
            return {
                "success": False,
                "message": "Invalid refund amount"
            }

    except (InvalidOperation, ValueError, TypeError):
        return {
            "success": False,
            "message": "Invalid refund amount"
        }

    # Validate refund reason
    reason = reason.strip()

    if not reason or len(reason) > 5000:
        return {
            "success": False,
            "message": "Valid refund reason is required"
        }

    # Verify ticket ownership
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == user_id,
        Ticket.order_id == order_id
    ).with_for_update().first()

    if ticket is None:
        return {
            "success": False,
            "message": "Valid order-linked ticket not found"
        }

    # Reject closed tickets
    if ticket.status == "closed":
        return {
            "success": False,
            "message": "Ticket is closed"
        }

    # Verify order ownership and lock order
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user_id
    ).with_for_update().first()

    if order is None:
        return {
            "success": False,
            "message": "Order not found"
        }

    # Check basic refund eligibility
    if order.status not in ["delivered", "cancelled"]:
        return {
            "success": False,
            "message": "Order is not eligible for refund"
        }

    # Refund cannot exceed order amount
    if amount > order.amount:
        return {
            "success": False,
            "message": "Refund exceeds order amount"
        }

    # Prevent duplicate refund requests
    existing_refund = db.query(Refund).filter(
        Refund.order_id == order_id,
        Refund.status.in_([
            "pending_approval",
            "approved",
            "processed"
        ])
    ).first()

    if existing_refund:
        return {
            "success": False,
            "message": "Refund already requested for this order"
        }

    # Check human approval requirement
    requires_approval = (
        amount > REFUND_APPROVAL_LIMIT
    )

    if requires_approval:
        refund_status = "pending_approval"
    else:
        refund_status = "approved"

    # Create refund record
    new_refund = Refund(
        order_id=order.id,
        user_id=user_id,
        ticket_id=ticket.id,
        amount=amount,
        reason=reason,
        status=refund_status,
        requires_approval=requires_approval,
        approved_by=None
    )

    try:
        db.add(new_refund)

        # Escalate high-value refunds
        if requires_approval:
            ticket.status = "escalated"

        db.commit()

    except IntegrityError:
        db.rollback()

        return {
            "success": False,
            "message": "Unable to create refund request"
        }

    db.refresh(new_refund)

    return {
        "success": True,
        "refund_id": new_refund.id,
        "order_id": order_id,
        "amount": str(new_refund.amount),
        "status": new_refund.status,
        "requires_approval": requires_approval,
        "message": (
            "Refund requires human approval"
            if requires_approval
            else "Simulated refund approved successfully"
        )
    }


# ==============================
# HUMAN ESCALATION TOOL
# ==============================

def escalate_to_human(
    db: Session,
    user_id: int,
    ticket_id: int,
    reason: str
):

    # Validate escalation reason
    reason = reason.strip()

    if not reason or len(reason) > 5000:
        return {
            "success": False,
            "message": "Valid escalation reason is required"
        }

    # Verify ticket ownership
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == user_id
    ).with_for_update().first()

    if ticket is None:
        return {
            "success": False,
            "message": "Ticket not found"
        }

    # Reject closed tickets
    if ticket.status == "closed":
        return {
            "success": False,
            "message": "Closed ticket cannot be escalated"
        }

    # Prevent duplicate escalation
    if ticket.status == "escalated":
        return {
            "success": True,
            "ticket_id": ticket.id,
            "status": ticket.status,
            "message": "Ticket is already escalated"
        }

    # Update ticket status
    ticket.status = "escalated"
    ticket.priority = "high"
    ticket.updated_at = func.now()

    try:
        db.flush()

    except IntegrityError:
        db.rollback()
        raise

    db.refresh(ticket)

    return {
        "success": True,
        "ticket_id": ticket.id,
        "status": ticket.status,
        "priority": ticket.priority,
        "reason": reason,
        "message": (
            "Your ticket has been escalated "
            "to a human support agent."
        )
    }
