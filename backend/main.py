from fastapi.middleware.cors import CORSMiddleware
from models import Refund
from schemas import RefundRequest, RefundResponse, RefundDecision
from ai.tools import request_refund
from schemas import AIChatRequest, AIChatResponse
from ai.agent import run_agent
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from contextlib import asynccontextmanager
from database import Base, engine, get_db
from models import User, Order, Ticket, Message
from schemas import (
    UserCreate,
    UserResponse,
    UserLogin,
    Token,
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate,
    TicketCreate,
    TicketResponse,
    TicketStatusUpdate,
    MessageCreate,
    MessageResponse
)
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    get_current_admin
)
import models
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
app = FastAPI(
    title="AI Customer Support System",
    version="1.0.0",
    lifespan=lifespan
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def home():
    return {
        "message": "Welcome to AI Customer Support System"
    }
@app.get("/health")
def health():
    return {"status": "ok"}
@app.get("/db-health")
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "database": "connected"
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
@app.post(
    "/register",
    response_model=UserResponse,
    status_code=201
)
def register(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    email = user.email.lower()
    existing_user = db.query(User).filter(
        User.email == email
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )
    new_user = User(
        name=user.name,
        email=email,
        password_hash=hash_password(user.password),
        role="customer"
    )
    try:
        db.add(new_user)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to register user"
        )
    db.refresh(new_user)
    return new_user
@app.post("/login", response_model=Token)
def login(
    user: UserLogin,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == user.email.lower()
    ).first()
    if not existing_user or not verify_password(
        user.password,
        existing_user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    access_token = create_access_token(
        data={
            "sub": str(existing_user.id)
        }
    )
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
@app.get("/me", response_model=UserResponse)
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user
@app.get("/admin/dashboard")
def admin_dashboard(
    current_admin: User = Depends(get_current_admin)
):
    return {
        "message": "Welcome to Admin Dashboard",
        "admin_name": current_admin.name,
        "role": current_admin.role
    }
@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=201
)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can create orders"
        )
    new_order = Order(
        user_id=current_user.id,
        product_name=order.product_name,
        amount=order.amount,
        status="pending"
    )
    try:
        db.add(new_order)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to create order"
        )
    db.refresh(new_order)
    return new_order
@app.get(
    "/orders",
    response_model=list[OrderResponse]
)
def get_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access this API"
        )
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).order_by(
        Order.id.desc()
    ).all()
    return orders
@app.get(
    "/orders/{order_id}",
    response_model=OrderResponse
)
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access this API"
        )
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )
    return order
@app.get(
    "/admin/orders",
    response_model=list[OrderResponse]
)
def admin_get_all_orders(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    orders = db.query(Order).order_by(
        Order.id.desc()
    ).all()
    return orders
@app.patch(
    "/admin/orders/{order_id}",
    response_model=OrderResponse
)
def admin_update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).with_for_update().first()
    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )
    allowed_transitions = {
        "pending": ["confirmed", "cancelled"],
        "confirmed": ["shipped", "cancelled"],
        "shipped": ["delivered"],
        "delivered": [],
        "cancelled": []
    }
    new_status = status_update.status
    if order.status == new_status:
        return order
    if new_status not in allowed_transitions.get(
        order.status, []
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid order status transition"
        )
    order.status = new_status
    db.commit()
    db.refresh(order)
    return order
@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=201
)
def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can create tickets"
        )
    if ticket.order_id is not None:
        order = db.query(Order).filter(
            Order.id == ticket.order_id,
            Order.user_id == current_user.id
        ).first()
        if order is None:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )
    new_ticket = Ticket(
        user_id=current_user.id,
        order_id=ticket.order_id,
        subject=ticket.subject,
        description=ticket.description,
        status="open",
        priority=ticket.priority
    )
    try:
        db.add(new_ticket)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to create ticket"
        )
    db.refresh(new_ticket)
    return new_ticket
@app.get("/tickets", response_model=list[TicketResponse])
def get_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access this API"
        )
    tickets = db.query(Ticket).filter(
        Ticket.user_id == current_user.id
    ).order_by(Ticket.id.desc()).all()
    return tickets
@app.get(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def get_ticket_details(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access this API"
        )
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == current_user.id
    ).first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    return ticket
@app.get(
    "/admin/tickets",
    response_model=list[TicketResponse]
)
def admin_get_all_tickets(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    tickets = db.query(Ticket).order_by(
        Ticket.id.desc()
    ).all()
    return tickets
@app.patch(
    "/admin/tickets/{ticket_id}",
    response_model=TicketResponse
)
def admin_update_ticket_status(
    ticket_id: int,
    status_update: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).with_for_update().first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    allowed_transitions = {
        "open": ["in_progress", "escalated"],
        "in_progress": ["resolved", "escalated"],
        "escalated": ["in_progress", "resolved"],
        "resolved": ["closed", "in_progress"],
        "closed": []
    }
    new_status = status_update.status
    if ticket.status == new_status:
        return ticket
    if new_status not in allowed_transitions.get(
        ticket.status, []
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid ticket status transition"
        )
    ticket.status = new_status
    ticket.updated_at = text("CURRENT_TIMESTAMP")
    db.commit()
    db.refresh(ticket)
    return ticket
@app.post(
    "/tickets/{ticket_id}/messages",
    response_model=MessageResponse,
    status_code=201
)
def send_message(
    ticket_id: int,
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access this API"
        )
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == current_user.id
    ).with_for_update().first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    if ticket.status == "closed":
        raise HTTPException(
            status_code=400,
            detail="Cannot send message to a closed ticket"
        )
    content = message.content.strip()
    if not content:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )
    new_message = Message(
        ticket_id=ticket.id,
        sender_id=current_user.id,
        sender_type="customer",
        content=content
    )
    try:
        db.add(new_message)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to send message"
        )
    db.refresh(new_message)
    return new_message
@app.get(
    "/tickets/{ticket_id}/messages",
    response_model=list[MessageResponse]
)
def get_ticket_messages(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access this API"
        )
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == current_user.id
    ).first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    messages = db.query(Message).filter(
        Message.ticket_id == ticket_id
    ).order_by(Message.id.asc()).all()
    return messages
@app.post(
    "/admin/tickets/{ticket_id}/messages",
    response_model=MessageResponse,
    status_code=201
)
def admin_send_reply(
    ticket_id: int,
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).with_for_update().first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    if ticket.status == "closed":
        raise HTTPException(
            status_code=400,
            detail="Cannot send message to a closed ticket"
        )
    content = message.content.strip()
    if not content:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )
    new_message = Message(
        ticket_id=ticket.id,
        sender_id=current_admin.id,
        sender_type="admin",
        content=content
    )
    try:
        db.add(new_message)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to send reply"
        )
    db.refresh(new_message)
    return new_message
@app.get(
    "/admin/tickets/{ticket_id}/messages",
    response_model=list[MessageResponse]
)
def admin_get_ticket_messages(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    messages = db.query(Message).filter(
        Message.ticket_id == ticket_id
    ).order_by(Message.id.asc()).all()
    return messages
@app.post(
    "/tickets/{ticket_id}/ai-chat",
    response_model=AIChatResponse
)
def ai_chat(
    ticket_id: int,
    request: AIChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access AI chat"
        )
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == current_user.id
    ).with_for_update().first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    if ticket.status == "closed":
        raise HTTPException(
            status_code=400,
            detail="Ticket is closed"
        )
    message = request.message.strip()
    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )
    try:
        result = run_agent(
            db=db,
            user_id=current_user.id,
            ticket_id=ticket_id,
            message=message
        )
        customer_message = Message(
            ticket_id=ticket_id,
            sender_id=current_user.id,
            sender_type="customer",
            content=message
        )
        ai_message = Message(
            ticket_id=ticket_id,
            sender_id=None,
            sender_type="ai",
            content=result["response"]
        )
        db.add_all([
            customer_message,
            ai_message
        ])
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process AI chat"
        )
    return AIChatResponse(
        success=result["success"],
        ticket_id=ticket_id,
        intent=result.get("intent", "unknown"),
        response=result["response"],
        tool_used=result.get("tool_used"),
        sources=result.get("sources", []),
        requires_confirmation=result.get(
            "requires_confirmation",
            False
        )
    )
@app.post(
    "/tickets/{ticket_id}/refund",
    response_model=RefundResponse,
    status_code=201
)
def execute_refund(
    ticket_id: int,
    request: RefundRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can request refunds"
        )
    if not request.confirm:
        raise HTTPException(
            status_code=400,
            detail="Refund confirmation is required"
        )
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.user_id == current_user.id
    ).with_for_update().first()
    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )
    if ticket.status == "closed":
        raise HTTPException(
            status_code=400,
            detail="Ticket is closed"
        )
    if ticket.order_id is None:
        raise HTTPException(
            status_code=400,
            detail="Ticket must be linked to an order"
        )
    result = request_refund(
        db=db,
        user_id=current_user.id,
        order_id=ticket.order_id,
        ticket_id=ticket.id,
        amount=request.amount,
        reason=request.reason
    )
    if not result["success"]:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )
    refund = db.query(Refund).filter(
        Refund.id == result["refund_id"],
        Refund.user_id == current_user.id
    ).first()
    if refund is None:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve refund"
        )
    return refund
@app.get(
    "/refunds",
    response_model=list[RefundResponse]
)
def get_customer_refunds(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access refund history"
        )
    refunds = db.query(Refund).filter(
        Refund.user_id == current_user.id
    ).order_by(Refund.id.desc()).all()
    return refunds
@app.get(
    "/refunds/{refund_id}",
    response_model=RefundResponse
)
def get_customer_refund(
    refund_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can access refunds"
        )
    refund = db.query(Refund).filter(
        Refund.id == refund_id,
        Refund.user_id == current_user.id
    ).first()
    if refund is None:
        raise HTTPException(
            status_code=404,
            detail="Refund not found"
        )
    return refund
@app.get(
    "/admin/refunds",
    response_model=list[RefundResponse]
)
def get_admin_refunds(
    status: str | None = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    query = db.query(Refund)
    if status is not None:
        allowed_statuses = [
            "pending_approval",
            "approved",
            "rejected",
            "processed"
        ]
        if status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid refund status"
            )
        query = query.filter(
            Refund.status == status
        )
    refunds = query.order_by(
        Refund.id.desc()
    ).all()
    return refunds
@app.get(
    "/admin/refunds/{refund_id}",
    response_model=RefundResponse
)
def get_admin_refund(
    refund_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    refund = db.query(Refund).filter(
        Refund.id == refund_id
    ).first()
    if refund is None:
        raise HTTPException(
            status_code=404,
            detail="Refund not found"
        )
    return refund
@app.patch(
    "/admin/refunds/{refund_id}/decision",
    response_model=RefundResponse
)
def decide_refund(
    refund_id: int,
    request: RefundDecision,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    refund = db.query(Refund).filter(
        Refund.id == refund_id
    ).with_for_update().first()
    if refund is None:
        raise HTTPException(
            status_code=404,
            detail="Refund not found"
        )
    if refund.status != "pending_approval":
        raise HTTPException(
            status_code=400,
            detail="Refund is not pending approval"
        )
    if request.decision == "approved":
        refund.status = "approved"
        refund.approved_by = current_admin.id
    else:
        refund.status = "rejected"
        refund.approved_by = None
    refund.updated_at = text("CURRENT_TIMESTAMP")
    try:
        db.commit()
        db.refresh(refund)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update refund"
        )
    return refund