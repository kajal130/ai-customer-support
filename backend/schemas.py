
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from decimal import Decimal
from typing import Literal


# ==============================
# USER SCHEMAS
# ==============================

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ==============================
# ORDER SCHEMAS
# ==============================

class OrderCreate(BaseModel):
    product_name: str = Field(
        min_length=1,
        max_length=255
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )


class OrderResponse(BaseModel):
    id: int
    user_id: int
    product_name: str
    amount: Decimal
    status: str
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class OrderStatusUpdate(BaseModel):
    status: Literal[
        "pending",
        "confirmed",
        "shipped",
        "delivered",
        "cancelled"
    ]


# ==============================
# SUPPORT TICKET SCHEMAS
# ==============================

class TicketCreate(BaseModel):
    order_id: int | None = Field(default=None, gt=0)

    subject: str = Field(
        min_length=3,
        max_length=255
    )

    description: str = Field(
        min_length=10,
        max_length=5000
    )

    priority: Literal[
        "low",
        "medium",
        "high"
    ] = "medium"


class TicketResponse(BaseModel):
    id: int
    user_id: int
    order_id: int | None
    subject: str
    description: str
    status: str
    priority: str
    created_at: datetime | None
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class TicketStatusUpdate(BaseModel):
    status: Literal[
        "open",
        "in_progress",
        "escalated",
        "resolved",
        "closed"
    ]

# ==============================
# CHAT MESSAGE SCHEMAS
# ==============================

class MessageCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=5000
    )


class MessageResponse(BaseModel):
    id: int
    ticket_id: int
    sender_id: int | None
    sender_type: str
    content: str
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

class MessageCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=5000
    )


class MessageResponse(BaseModel):
    id: int
    ticket_id: int
    sender_id: int | None
    sender_type: str
    content: str
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


# ==============================
# AI CHAT SCHEMAS
# ==============================

class AIChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=5000
    )


class AIChatResponse(BaseModel):

    success: bool
    ticket_id: int
    intent: str
    response: str

    tool_used: str | None = None

    sources: list[str] = Field(
        default_factory=list
    )

    requires_confirmation: bool = False


# ==============================
# REFUND SCHEMAS
# ==============================

class RefundRequest(BaseModel):

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    reason: str = Field(
        min_length=5,
        max_length=5000
    )

    confirm: bool = Field(strict=True)


class RefundResponse(BaseModel):

    id: int
    order_id: int
    user_id: int
    ticket_id: int | None
    amount: Decimal
    reason: str
    status: str
    requires_approval: bool
    approved_by: int | None
    created_at: datetime | None
    updated_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True
    )


class RefundDecision(BaseModel):

    decision: Literal["approved", "rejected"]
