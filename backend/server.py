from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta, timezone
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class PolicyStatus(str, Enum):
    ACTIVE = "active"
    LAPSED = "lapsed" 
    COMPLETED = "completed"

class PremiumFrequency(str, Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    HALF_YEARLY = "half_yearly"
    YEARLY = "yearly"

class PaymentStatus(str, Enum):
    PAID = "paid"
    PENDING = "pending"
    OVERDUE = "overdue"

# Models
class Policy(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    policy_number: str
    provider: str
    start_date: str  # ISO date string
    end_date: str    # ISO date string
    premium_frequency: PremiumFrequency
    premium_amount: float
    grace_period_days: int = 30
    payment_portal_url: str = ""
    status: PolicyStatus = PolicyStatus.ACTIVE
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class PolicyCreate(BaseModel):
    policy_number: str
    provider: str
    start_date: str
    end_date: str
    premium_frequency: PremiumFrequency
    premium_amount: float
    grace_period_days: int = 30
    payment_portal_url: str = ""

class PolicyUpdate(BaseModel):
    policy_number: Optional[str] = None
    provider: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    premium_frequency: Optional[PremiumFrequency] = None
    premium_amount: Optional[float] = None
    grace_period_days: Optional[int] = None
    payment_portal_url: Optional[str] = None
    status: Optional[PolicyStatus] = None

class PremiumSchedule(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    policy_id: str
    due_date: str
    amount: float
    payment_status: PaymentStatus = PaymentStatus.PENDING
    paid_date: Optional[str] = None
    is_grace_period: bool = False
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class NotificationPreferences(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    days_before_due: List[int] = [7, 3, 1]
    grace_period_reminders: bool = True
    browser_notifications: bool = True
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

# Helper functions
def calculate_next_premium_dates(start_date: str, frequency: PremiumFrequency, end_date: str) -> List[str]:
    """Calculate all premium due dates for a policy using proper date arithmetic"""
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    
    due_dates = []
    current_date = start
    
    while current_date < end:  # Changed <= to < to avoid extra premium at end date
        due_dates.append(current_date.isoformat())
        
        # Use proper date arithmetic instead of fixed day intervals
        if frequency == PremiumFrequency.MONTHLY:
            # Add one month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)
                
        elif frequency == PremiumFrequency.QUARTERLY:
            # Add three months
            new_month = current_date.month + 3
            new_year = current_date.year
            if new_month > 12:
                new_year += 1
                new_month -= 12
            current_date = current_date.replace(year=new_year, month=new_month)
            
        elif frequency == PremiumFrequency.HALF_YEARLY:
            # Add six months
            new_month = current_date.month + 6
            new_year = current_date.year
            if new_month > 12:
                new_year += 1
                new_month -= 12
            current_date = current_date.replace(year=new_year, month=new_month)
            
        elif frequency == PremiumFrequency.YEARLY:
            # Add one year
            current_date = current_date.replace(year=current_date.year + 1)
    
    return due_dates

def get_policy_status(end_date: str, last_payment_date: Optional[str] = None, grace_period_days: int = 30) -> PolicyStatus:
    """Determine policy status based on dates and payments"""
    end = datetime.fromisoformat(end_date)
    now = datetime.now(timezone.utc)
    
    # Policy completed if end date has passed
    if now > end:
        return PolicyStatus.COMPLETED
    
    # Check if policy is lapsed due to missed payments
    if last_payment_date:
        last_payment = datetime.fromisoformat(last_payment_date)
        grace_end = last_payment + timedelta(days=grace_period_days)
        if now > grace_end:
            return PolicyStatus.LAPSED
    
    return PolicyStatus.ACTIVE

# Routes
@api_router.get("/")
async def root():
    return {"message": "Policy Management API"}

# Policy Routes
@api_router.post("/policies", response_model=Policy)
async def create_policy(policy_data: PolicyCreate):
    policy_dict = policy_data.dict()
    policy_obj = Policy(**policy_dict)
    
    # Insert policy
    await db.policies.insert_one(policy_obj.dict())
    
    # Generate premium schedule
    due_dates = calculate_next_premium_dates(
        policy_obj.start_date, 
        policy_obj.premium_frequency, 
        policy_obj.end_date
    )
    
    # Create premium schedules
    for due_date in due_dates:
        schedule = PremiumSchedule(
            policy_id=policy_obj.id,
            due_date=due_date,
            amount=policy_obj.premium_amount
        )
        await db.premium_schedules.insert_one(schedule.dict())
    
    return policy_obj

@api_router.get("/policies", response_model=List[Policy])
async def get_policies():
    policies = await db.policies.find({}, {"_id": 0}).to_list(1000)
    return [Policy(**policy) for policy in policies]

@api_router.get("/policies/{policy_id}", response_model=Policy)
async def get_policy(policy_id: str):
    policy = await db.policies.find_one({"id": policy_id}, {"_id": 0})
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return Policy(**policy)

@api_router.put("/policies/{policy_id}", response_model=Policy)
async def update_policy(policy_id: str, policy_update: PolicyUpdate):
    # Get existing policy
    existing_policy = await db.policies.find_one({"id": policy_id}, {"_id": 0})
    if not existing_policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Update only provided fields
    update_data = {k: v for k, v in policy_update.dict(exclude_unset=True).items()}
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    # Update policy
    await db.policies.update_one({"id": policy_id}, {"$set": update_data})
    
    # Get updated policy
    updated_policy = await db.policies.find_one({"id": policy_id}, {"_id": 0})
    return Policy(**updated_policy)

@api_router.delete("/policies/{policy_id}")
async def delete_policy(policy_id: str):
    # Delete policy
    result = await db.policies.delete_one({"id": policy_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Delete associated premium schedules
    await db.premium_schedules.delete_many({"policy_id": policy_id})
    
    return {"message": "Policy deleted successfully"}

# Premium Routes
@api_router.get("/policies/{policy_id}/premiums", response_model=List[PremiumSchedule])
async def get_policy_premiums(policy_id: str):
    premiums = await db.premium_schedules.find({"policy_id": policy_id}, {"_id": 0}).to_list(1000)
    return [PremiumSchedule(**premium) for premium in premiums]

@api_router.put("/premiums/{premium_id}/pay")
async def mark_premium_paid(premium_id: str):
    # Update premium as paid
    update_data = {
        "payment_status": PaymentStatus.PAID,
        "paid_date": datetime.now(timezone.utc).isoformat()
    }
    
    result = await db.premium_schedules.update_one(
        {"id": premium_id}, 
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Premium not found")
    
    return {"message": "Premium marked as paid"}

# Dashboard Routes
@api_router.get("/dashboard")
async def get_dashboard():
    # Get all policies
    policies = await db.policies.find({}, {"_id": 0}).to_list(1000)
    
    # Get all upcoming premiums (next 30 days)
    now = datetime.now(timezone.utc)
    next_month = now + timedelta(days=30)
    
    upcoming_premiums = await db.premium_schedules.find({
        "due_date": {
            "$gte": now.isoformat(),
            "$lte": next_month.isoformat()
        },
        "payment_status": PaymentStatus.PENDING
    }, {"_id": 0}).to_list(1000)
    
    # Get overdue premiums
    overdue_premiums = await db.premium_schedules.find({
        "due_date": {"$lt": now.isoformat()},
        "payment_status": PaymentStatus.PENDING
    }, {"_id": 0}).to_list(1000)
    
    # Enhance policies with next payment information
    enhanced_policies = []
    for policy in policies:
        policy_obj = Policy(**policy)
        
        # Get next unpaid premium for this policy
        next_premium = await db.premium_schedules.find_one({
            "policy_id": policy["id"],
            "payment_status": PaymentStatus.PENDING,
            "due_date": {"$gte": now.isoformat()}
        }, {"_id": 0}, sort=[("due_date", 1)])  # Get earliest unpaid premium
        
        # Get overdue premium for this policy (if any)
        overdue_premium = await db.premium_schedules.find_one({
            "policy_id": policy["id"],
            "payment_status": PaymentStatus.PENDING,
            "due_date": {"$lt": now.isoformat()}
        }, {"_id": 0}, sort=[("due_date", 1)])  # Get earliest overdue premium
        
        # Calculate payment status and dates
        payment_info = {
            "next_payment_date": None,
            "next_payment_amount": None,
            "grace_period_days": policy.get("grace_period_days", 30),
            "absolute_deadline": None,
            "days_until_due": None,
            "days_until_deadline": None,
            "payment_status": "current",  # current, due_soon, overdue, in_grace_period, lapsed
            "is_in_grace_period": False
        }
        
        current_premium = next_premium or overdue_premium
        
        if current_premium:
            due_date = datetime.fromisoformat(current_premium["due_date"])
            if due_date.tzinfo is None:
                due_date = due_date.replace(tzinfo=timezone.utc)
                
            grace_period_end = due_date + timedelta(days=policy.get("grace_period_days", 30))
            
            payment_info.update({
                "next_payment_date": current_premium["due_date"],
                "next_payment_amount": current_premium["amount"],
                "absolute_deadline": grace_period_end.isoformat(),
                "days_until_due": (due_date - now).days,
                "days_until_deadline": (grace_period_end - now).days
            })
            
            # Determine payment status
            if overdue_premium:
                if now <= grace_period_end:
                    payment_info["payment_status"] = "in_grace_period"
                    payment_info["is_in_grace_period"] = True
                else:
                    payment_info["payment_status"] = "lapsed"
            elif next_premium:
                # We have a future premium, check if it's due soon
                if payment_info["days_until_due"] is not None and payment_info["days_until_due"] <= 7:
                    payment_info["payment_status"] = "due_soon"
                else:
                    payment_info["payment_status"] = "current"
            else:
                # No premiums found - policy might be completed or have no schedule
                payment_info["payment_status"] = "current"
        
        # Add payment info to policy
        enhanced_policy = {**policy, "payment_info": payment_info}
        enhanced_policies.append(enhanced_policy)
    
    # Calculate stats
    active_policies = [p for p in policies if p.get("status") == PolicyStatus.ACTIVE]
    lapsed_policies = [p for p in policies if p.get("status") == PolicyStatus.LAPSED]
    completed_policies = [p for p in policies if p.get("status") == PolicyStatus.COMPLETED]
    
    return {
        "total_policies": len(policies),
        "active_policies": len(active_policies),
        "lapsed_policies": len(lapsed_policies),
        "completed_policies": len(completed_policies),
        "upcoming_premiums": len(upcoming_premiums),
        "overdue_premiums": len(overdue_premiums),
        "upcoming_payments": [PremiumSchedule(**p) for p in upcoming_premiums],
        "overdue_payments": [PremiumSchedule(**p) for p in overdue_premiums],
        "policies": enhanced_policies
    }

# Notification Routes
@api_router.get("/notifications/preferences", response_model=NotificationPreferences)
async def get_notification_preferences():
    prefs = await db.notification_preferences.find_one({}, {"_id": 0})
    if not prefs:
        # Create default preferences
        default_prefs = NotificationPreferences()
        await db.notification_preferences.insert_one(default_prefs.dict())
        return default_prefs
    return NotificationPreferences(**prefs)

@api_router.put("/notifications/preferences", response_model=NotificationPreferences)
async def update_notification_preferences(prefs: NotificationPreferences):
    prefs.updated_at = datetime.now(timezone.utc).isoformat()
    
    # Upsert preferences
    await db.notification_preferences.replace_one(
        {}, 
        prefs.dict(), 
        upsert=True
    )
    
    return prefs

@api_router.get("/notifications/pending")
async def get_pending_notifications():
    """Get all notifications that should be sent"""
    now = datetime.now(timezone.utc)
    
    # Get notification preferences
    prefs = await db.notification_preferences.find_one({}, {"_id": 0})
    if not prefs:
        prefs = NotificationPreferences().dict()
    
    notifications = []
    
    # Get pending premiums
    pending_premiums = await db.premium_schedules.find({
        "payment_status": PaymentStatus.PENDING
    }, {"_id": 0}).to_list(1000)
    
    for premium in pending_premiums:
        due_date = datetime.fromisoformat(premium["due_date"])
        # Ensure both datetimes have the same timezone awareness
        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=timezone.utc)
        days_until_due = (due_date - now).days
        
        # Check if we should send notification
        should_notify = False
        notification_type = ""
        
        if days_until_due in prefs.get("days_before_due", [7, 3, 1]):
            should_notify = True
            notification_type = f"reminder_{days_until_due}_days"
        elif days_until_due < 0 and prefs.get("grace_period_reminders", True):
            should_notify = True
            notification_type = "overdue"
        
        if should_notify:
            # Get policy details
            policy = await db.policies.find_one({"id": premium["policy_id"]}, {"_id": 0})
            if policy:
                notifications.append({
                    "id": str(uuid.uuid4()),
                    "type": notification_type,
                    "title": f"Premium Due - {policy['provider']}",
                    "message": f"Premium of ₹{premium['amount']} due on {premium['due_date'][:10]}",
                    "policy_id": premium["policy_id"],
                    "premium_id": premium["id"],
                    "due_date": premium["due_date"],
                    "amount": premium["amount"]
                })
    
    return notifications

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()