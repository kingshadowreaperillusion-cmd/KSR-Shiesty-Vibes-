"""
App Hub / Marketplace Service
Manages apps listing, pricing, and payments via Stripe, PayPal, and Coinbase
"""

import logging
import os
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field
import uuid

logger = logging.getLogger(__name__)

# App pricing tiers
class PriceTier(BaseModel):
    id: str
    name: str
    price: float
    currency: str = "USD"
    billing_type: str = "one_time"  # one_time, monthly, yearly
    features: List[str] = []


class AppListing(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    slug: str
    description: str
    short_description: str = ""
    icon_url: Optional[str] = None
    banner_url: Optional[str] = None
    category: str = "utility"
    tags: List[str] = []
    price_tiers: List[PriceTier] = []
    app_url: Optional[str] = None
    demo_url: Optional[str] = None
    screenshots: List[str] = []
    features: List[str] = []
    is_active: bool = True
    is_featured: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    creator_id: Optional[str] = None
    downloads: int = 0
    rating: float = 0.0
    reviews_count: int = 0


class AppHubService:
    """Service for managing app marketplace"""
    
    def __init__(self, db):
        self.db = db
        self.apps_collection = db.app_listings
        self.purchases_collection = db.app_purchases
        self.payment_transactions = db.payment_transactions
    
    async def create_app(self, app_data: Dict[str, Any], creator_id: str) -> Dict[str, Any]:
        """Create a new app listing"""
        app = AppListing(**app_data, creator_id=creator_id)
        app_dict = app.dict()
        app_dict["created_at"] = datetime.now(timezone.utc)
        app_dict["updated_at"] = datetime.now(timezone.utc)
        
        await self.apps_collection.insert_one(app_dict)
        # Remove MongoDB _id before returning
        app_dict.pop("_id", None)
        return app_dict
    
    async def update_app(self, app_id: str, updates: Dict[str, Any], user_id: str) -> Optional[Dict]:
        """Update an app listing"""
        # Verify ownership
        app = await self.apps_collection.find_one({"id": app_id})
        if not app:
            return None
        if app.get("creator_id") != user_id:
            raise PermissionError("You don't have permission to update this app")
        
        updates["updated_at"] = datetime.now(timezone.utc)
        
        await self.apps_collection.update_one(
            {"id": app_id},
            {"$set": updates}
        )
        
        return await self.apps_collection.find_one({"id": app_id})
    
    async def get_app(self, app_id: str) -> Optional[Dict]:
        """Get app by ID"""
        return await self.apps_collection.find_one({"id": app_id})
    
    async def get_app_by_slug(self, slug: str) -> Optional[Dict]:
        """Get app by slug"""
        return await self.apps_collection.find_one({"slug": slug})
    
    async def list_apps(self, category: str = None, featured: bool = None, 
                       search: str = None, page: int = 1, limit: int = 20) -> Dict:
        """List apps with filtering and pagination"""
        query = {"is_active": True}
        
        if category:
            query["category"] = category
        if featured is not None:
            query["is_featured"] = featured
        if search:
            query["$or"] = [
                {"name": {"$regex": search, "$options": "i"}},
                {"description": {"$regex": search, "$options": "i"}},
                {"tags": {"$in": [search.lower()]}}
            ]
        
        skip = (page - 1) * limit
        
        cursor = self.apps_collection.find(query).skip(skip).limit(limit).sort("created_at", -1)
        apps = []
        async for app in cursor:
            app.pop("_id", None)
            apps.append(app)
        
        total = await self.apps_collection.count_documents(query)
        
        return {
            "apps": apps,
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit
        }
    
    async def get_user_apps(self, user_id: str) -> List[Dict]:
        """Get apps created by a user"""
        cursor = self.apps_collection.find({"creator_id": user_id})
        apps = []
        async for app in cursor:
            app.pop("_id", None)
            apps.append(app)
        return apps
    
    async def get_user_purchases(self, user_id: str) -> List[Dict]:
        """Get apps purchased by a user"""
        cursor = self.purchases_collection.find({"user_id": user_id, "status": "completed"})
        purchases = []
        async for purchase in cursor:
            purchase.pop("_id", None)
            purchases.append(purchase)
        return purchases
    
    async def check_user_owns_app(self, user_id: str, app_id: str) -> bool:
        """Check if user has purchased an app"""
        purchase = await self.purchases_collection.find_one({
            "user_id": user_id,
            "app_id": app_id,
            "status": "completed"
        })
        return purchase is not None
    
    async def record_purchase(self, user_id: str, app_id: str, tier_id: str,
                            payment_method: str, transaction_id: str, 
                            amount: float, currency: str) -> Dict:
        """Record a successful purchase"""
        purchase = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "app_id": app_id,
            "tier_id": tier_id,
            "payment_method": payment_method,
            "transaction_id": transaction_id,
            "amount": amount,
            "currency": currency,
            "status": "completed",
            "purchased_at": datetime.now(timezone.utc)
        }
        
        await self.purchases_collection.insert_one(purchase)
        
        # Increment download count
        await self.apps_collection.update_one(
            {"id": app_id},
            {"$inc": {"downloads": 1}}
        )
        
        # Remove MongoDB _id before returning
        purchase.pop("_id", None)
        return purchase
    
    async def create_payment_transaction(self, user_id: str, app_id: str, 
                                        tier_id: str, payment_method: str,
                                        session_id: str, amount: float, 
                                        currency: str) -> Dict:
        """Create a pending payment transaction"""
        transaction = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "app_id": app_id,
            "tier_id": tier_id,
            "payment_method": payment_method,
            "session_id": session_id,
            "amount": amount,
            "currency": currency,
            "status": "pending",
            "created_at": datetime.now(timezone.utc)
        }
        
        await self.payment_transactions.insert_one(transaction)
        # Remove MongoDB _id before returning
        transaction.pop("_id", None)
        return transaction
    
    async def update_transaction_status(self, session_id: str, status: str, 
                                       payment_status: str = None) -> Optional[Dict]:
        """Update transaction status"""
        update = {"status": status, "updated_at": datetime.now(timezone.utc)}
        if payment_status:
            update["payment_status"] = payment_status
        
        await self.payment_transactions.update_one(
            {"session_id": session_id},
            {"$set": update}
        )
        
        return await self.payment_transactions.find_one({"session_id": session_id})
    
    async def get_transaction_by_session(self, session_id: str) -> Optional[Dict]:
        """Get transaction by session ID"""
        return await self.payment_transactions.find_one({"session_id": session_id})
    
    async def delete_app(self, app_id: str, user_id: str) -> bool:
        """Delete an app listing"""
        app = await self.apps_collection.find_one({"id": app_id})
        if not app:
            return False
        if app.get("creator_id") != user_id:
            raise PermissionError("You don't have permission to delete this app")
        
        await self.apps_collection.delete_one({"id": app_id})
        return True


# Sample apps for initial seeding
SAMPLE_APPS = [
    {
        "name": "KSR Shiesty Vibes IDE",
        "slug": "ksr-shiesty-vibes-ide",
        "description": "A powerful web-based IDE with AI assistants powered by GPT-4o. Features include Monaco Editor, AI Team chat, code execution in 20+ languages, and GitHub integration.",
        "short_description": "AI-powered web IDE with GPT-4o assistants",
        "category": "developer-tools",
        "tags": ["ide", "ai", "coding", "gpt"],
        "features": [
            "Monaco Editor with syntax highlighting",
            "AI Team with 4 personalities",
            "Code execution in 20+ languages",
            "GitHub import/export",
            "Real-time collaboration (coming soon)"
        ],
        "price_tiers": [
            {"id": "free", "name": "Free", "price": 0.0, "features": ["Basic IDE", "3 projects", "Limited AI calls"]},
            {"id": "pro", "name": "Pro", "price": 9.99, "billing_type": "monthly", "features": ["Unlimited projects", "Unlimited AI calls", "GitHub sync", "Priority support"]},
            {"id": "team", "name": "Team", "price": 29.99, "billing_type": "monthly", "features": ["Everything in Pro", "5 team members", "Collaboration", "Admin dashboard"]}
        ],
        "is_featured": True
    },
    {
        "name": "ShadowBeatz",
        "slug": "shadowbeatz",
        "description": "A beat-making and music production app with AI-assisted composition.",
        "short_description": "AI-powered beat making studio",
        "category": "music",
        "tags": ["music", "beats", "production", "ai"],
        "features": ["Beat library", "AI composition", "Export to MP3/WAV", "Stem separation"],
        "price_tiers": [
            {"id": "basic", "name": "Basic", "price": 4.99, "billing_type": "one_time", "features": ["10 beat templates", "Basic export"]},
            {"id": "pro", "name": "Pro", "price": 19.99, "billing_type": "one_time", "features": ["Unlimited beats", "AI composition", "All export formats"]}
        ],
        "is_featured": True
    },
    {
        "name": "AetherGuard",
        "slug": "aetherguard",
        "description": "Advanced security monitoring and threat detection for your applications.",
        "short_description": "Security monitoring & threat detection",
        "category": "security",
        "tags": ["security", "monitoring", "threats", "protection"],
        "features": ["Real-time monitoring", "Threat detection", "IP blocking", "Security reports"],
        "price_tiers": [
            {"id": "starter", "name": "Starter", "price": 14.99, "billing_type": "monthly", "features": ["1 app", "Basic monitoring"]},
            {"id": "business", "name": "Business", "price": 49.99, "billing_type": "monthly", "features": ["10 apps", "Advanced threats", "API access"]}
        ],
        "is_featured": False
    }
]


async def seed_sample_apps(db, creator_id: str = None):
    """Seed sample apps into database"""
    service = AppHubService(db)
    
    for app_data in SAMPLE_APPS:
        existing = await service.get_app_by_slug(app_data["slug"])
        if not existing:
            # Create a copy to avoid modifying the original
            data_copy = {k: v for k, v in app_data.items() if k != "creator_id"}
            await service.create_app(data_copy, creator_id or "system")
            logger.info(f"✅ Seeded app: {app_data['name']}")
