"""
App Hub Routes - Marketplace and Payment Endpoints
Supports Stripe, PayPal, and Coinbase Commerce
"""

import os
import logging
from fastapi import APIRouter, HTTPException, Depends, Request, status
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from auth import get_current_user
from app_hub_service import AppHubService, seed_sample_apps

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/hub", tags=["App Hub"])

# Global service instance (set by init function)
hub_service: AppHubService = None
db = None

def init_app_hub_routes(database):
    """Initialize routes with database connection"""
    global hub_service, db
    db = database
    hub_service = AppHubService(database)


# ============= App Listing Endpoints =============

@router.get("/apps")
async def list_apps(
    category: Optional[str] = None,
    featured: Optional[bool] = None,
    search: Optional[str] = None,
    page: int = 1,
    limit: int = 20
):
    """List all apps with optional filtering"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    result = await hub_service.list_apps(
        category=category,
        featured=featured,
        search=search,
        page=page,
        limit=limit
    )
    return {"success": True, **result}


@router.get("/apps/{app_id}")
async def get_app(app_id: str):
    """Get app details by ID"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    app = await hub_service.get_app(app_id)
    if not app:
        app = await hub_service.get_app_by_slug(app_id)
    
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    app.pop("_id", None)
    return {"success": True, "app": app}


@router.post("/apps")
async def create_app(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a new app listing"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    try:
        app = await hub_service.create_app(data, current_user["id"])
        app.pop("_id", None)
        return {"success": True, "app": app}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/apps/{app_id}")
async def update_app(
    app_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Update an app listing"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    try:
        app = await hub_service.update_app(app_id, data, current_user["id"])
        if not app:
            raise HTTPException(status_code=404, detail="App not found")
        app.pop("_id", None)
        return {"success": True, "app": app}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/apps/{app_id}")
async def delete_app(
    app_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete an app listing"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    try:
        success = await hub_service.delete_app(app_id, current_user["id"])
        if not success:
            raise HTTPException(status_code=404, detail="App not found")
        return {"success": True, "message": "App deleted"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.get("/my-apps")
async def get_my_apps(current_user: dict = Depends(get_current_user)):
    """Get apps created by current user"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    apps = await hub_service.get_user_apps(current_user["id"])
    return {"success": True, "apps": apps}


@router.get("/my-purchases")
async def get_my_purchases(current_user: dict = Depends(get_current_user)):
    """Get apps purchased by current user"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    purchases = await hub_service.get_user_purchases(current_user["id"])
    return {"success": True, "purchases": purchases}


@router.get("/seed")
async def seed_apps():
    """Seed sample apps (dev only)"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    await seed_sample_apps(db)
    return {"success": True, "message": "Sample apps seeded"}


# ============= Stripe Payment Endpoints =============

@router.post("/payments/stripe/checkout")
async def create_stripe_checkout(
    data: dict,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Create a Stripe checkout session"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    app_id = data.get("app_id")
    tier_id = data.get("tier_id")
    origin_url = data.get("origin_url", str(request.base_url).rstrip("/"))
    
    if not app_id or not tier_id:
        raise HTTPException(status_code=400, detail="app_id and tier_id required")
    
    # Get app and tier
    app = await hub_service.get_app(app_id)
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    tier = next((t for t in app.get("price_tiers", []) if t["id"] == tier_id), None)
    if not tier:
        raise HTTPException(status_code=404, detail="Price tier not found")
    
    if tier["price"] == 0:
        # Free tier - auto-purchase
        purchase = await hub_service.record_purchase(
            user_id=current_user["id"],
            app_id=app_id,
            tier_id=tier_id,
            payment_method="free",
            transaction_id=f"free_{app_id}_{current_user['id']}",
            amount=0,
            currency="USD"
        )
        return {"success": True, "free": True, "purchase": purchase}
    
    try:
        from emergentintegrations.payments.stripe.checkout import (
            StripeCheckout, CheckoutSessionRequest
        )
        
        api_key = os.environ.get("STRIPE_API_KEY", "sk_test_emergent")
        webhook_url = f"{origin_url}/api/webhook/stripe"
        
        stripe_checkout = StripeCheckout(api_key=api_key, webhook_url=webhook_url)
        
        success_url = f"{origin_url}/hub/payment-success?session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{origin_url}/hub/apps/{app_id}"
        
        checkout_request = CheckoutSessionRequest(
            amount=float(tier["price"]),
            currency="usd",
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                "app_id": app_id,
                "tier_id": tier_id,
                "user_id": current_user["id"],
                "app_name": app["name"],
                "tier_name": tier["name"]
            }
        )
        
        session = await stripe_checkout.create_checkout_session(checkout_request)
        
        # Record pending transaction
        await hub_service.create_payment_transaction(
            user_id=current_user["id"],
            app_id=app_id,
            tier_id=tier_id,
            payment_method="stripe",
            session_id=session.session_id,
            amount=float(tier["price"]),
            currency="usd"
        )
        
        return {
            "success": True,
            "checkout_url": session.url,
            "session_id": session.session_id
        }
        
    except Exception as e:
        logger.error(f"Stripe checkout error: {e}")
        raise HTTPException(status_code=500, detail=f"Payment error: {str(e)}")


@router.get("/payments/stripe/status/{session_id}")
async def get_stripe_status(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get Stripe checkout session status"""
    try:
        from emergentintegrations.payments.stripe.checkout import StripeCheckout
        
        api_key = os.environ.get("STRIPE_API_KEY", "sk_test_emergent")
        stripe_checkout = StripeCheckout(api_key=api_key)
        
        status = await stripe_checkout.get_checkout_status(session_id)
        
        # Update transaction if paid
        if status.payment_status == "paid":
            transaction = await hub_service.get_transaction_by_session(session_id)
            if transaction and transaction.get("status") != "completed":
                await hub_service.update_transaction_status(session_id, "completed", "paid")
                
                # Record purchase
                await hub_service.record_purchase(
                    user_id=transaction["user_id"],
                    app_id=transaction["app_id"],
                    tier_id=transaction["tier_id"],
                    payment_method="stripe",
                    transaction_id=session_id,
                    amount=transaction["amount"],
                    currency=transaction["currency"]
                )
        
        return {
            "success": True,
            "status": status.status,
            "payment_status": status.payment_status,
            "amount": status.amount_total / 100,  # Convert from cents
            "currency": status.currency
        }
        
    except Exception as e:
        logger.error(f"Stripe status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= PayPal Payment Endpoints =============

@router.post("/payments/paypal/create-order")
async def create_paypal_order(
    data: dict,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Create a PayPal order"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    app_id = data.get("app_id")
    tier_id = data.get("tier_id")
    
    if not app_id or not tier_id:
        raise HTTPException(status_code=400, detail="app_id and tier_id required")
    
    # Get app and tier
    app = await hub_service.get_app(app_id)
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    tier = next((t for t in app.get("price_tiers", []) if t["id"] == tier_id), None)
    if not tier:
        raise HTTPException(status_code=404, detail="Price tier not found")
    
    # For PayPal, we return order details for frontend SDK to create order
    order_id = f"paypal_{app_id}_{tier_id}_{current_user['id']}_{datetime.now().timestamp()}"
    
    # Record pending transaction
    await hub_service.create_payment_transaction(
        user_id=current_user["id"],
        app_id=app_id,
        tier_id=tier_id,
        payment_method="paypal",
        session_id=order_id,
        amount=float(tier["price"]),
        currency="USD"
    )
    
    return {
        "success": True,
        "order_id": order_id,
        "amount": str(tier["price"]),
        "currency": "USD",
        "description": f"{app['name']} - {tier['name']}"
    }


@router.post("/payments/paypal/capture")
async def capture_paypal_order(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Capture a PayPal order after approval"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    order_id = data.get("order_id")
    paypal_order_id = data.get("paypal_order_id")
    
    if not order_id:
        raise HTTPException(status_code=400, detail="order_id required")
    
    # Get the transaction
    transaction = await hub_service.get_transaction_by_session(order_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Mark as completed
    await hub_service.update_transaction_status(order_id, "completed", "paid")
    
    # Record purchase
    purchase = await hub_service.record_purchase(
        user_id=transaction["user_id"],
        app_id=transaction["app_id"],
        tier_id=transaction["tier_id"],
        payment_method="paypal",
        transaction_id=paypal_order_id or order_id,
        amount=transaction["amount"],
        currency=transaction["currency"]
    )
    
    return {"success": True, "purchase": purchase}


# ============= Coinbase Commerce Payment Endpoints =============

@router.post("/payments/coinbase/create-charge")
async def create_coinbase_charge(
    data: dict,
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Create a Coinbase Commerce charge for crypto payment"""
    if not hub_service:
        raise HTTPException(status_code=500, detail="Hub service not initialized")
    
    app_id = data.get("app_id")
    tier_id = data.get("tier_id")
    origin_url = data.get("origin_url", str(request.base_url).rstrip("/"))
    
    if not app_id or not tier_id:
        raise HTTPException(status_code=400, detail="app_id and tier_id required")
    
    # Get app and tier
    app = await hub_service.get_app(app_id)
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    
    tier = next((t for t in app.get("price_tiers", []) if t["id"] == tier_id), None)
    if not tier:
        raise HTTPException(status_code=404, detail="Price tier not found")
    
    coinbase_api_key = os.environ.get("COINBASE_API_KEY")
    if not coinbase_api_key:
        raise HTTPException(status_code=500, detail="Coinbase not configured")
    
    try:
        import httpx
        
        charge_data = {
            "name": f"{app['name']} - {tier['name']}",
            "description": f"Purchase of {tier['name']} tier for {app['name']}",
            "pricing_type": "fixed_price",
            "local_price": {
                "amount": str(tier["price"]),
                "currency": "USD"
            },
            "metadata": {
                "app_id": app_id,
                "tier_id": tier_id,
                "user_id": current_user["id"]
            },
            "redirect_url": f"{origin_url}/hub/payment-success?provider=coinbase"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.commerce.coinbase.com/charges",
                headers={
                    "X-CC-Api-Key": coinbase_api_key,
                    "Content-Type": "application/json"
                },
                json=charge_data,
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
        
        charge = result.get("data", {})
        
        # Record pending transaction
        await hub_service.create_payment_transaction(
            user_id=current_user["id"],
            app_id=app_id,
            tier_id=tier_id,
            payment_method="coinbase",
            session_id=charge.get("id"),
            amount=float(tier["price"]),
            currency="USD"
        )
        
        return {
            "success": True,
            "charge_id": charge.get("id"),
            "charge_code": charge.get("code"),
            "hosted_url": charge.get("hosted_url"),
            "expires_at": charge.get("expires_at")
        }
        
    except Exception as e:
        logger.error(f"Coinbase charge error: {e}")
        raise HTTPException(status_code=500, detail=f"Crypto payment error: {str(e)}")


@router.get("/payments/coinbase/status/{charge_id}")
async def get_coinbase_status(
    charge_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get Coinbase Commerce charge status"""
    coinbase_api_key = os.environ.get("COINBASE_API_KEY")
    if not coinbase_api_key:
        raise HTTPException(status_code=500, detail="Coinbase not configured")
    
    try:
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.commerce.coinbase.com/charges/{charge_id}",
                headers={"X-CC-Api-Key": coinbase_api_key},
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
        
        charge = result.get("data", {})
        timeline = charge.get("timeline", [])
        
        # Get latest status
        status = "pending"
        if timeline:
            latest = timeline[-1]
            status = latest.get("status", "pending")
        
        # Update transaction if completed
        if status in ["COMPLETED", "RESOLVED"]:
            transaction = await hub_service.get_transaction_by_session(charge_id)
            if transaction and transaction.get("status") != "completed":
                await hub_service.update_transaction_status(charge_id, "completed", "paid")
                
                await hub_service.record_purchase(
                    user_id=transaction["user_id"],
                    app_id=transaction["app_id"],
                    tier_id=transaction["tier_id"],
                    payment_method="coinbase",
                    transaction_id=charge_id,
                    amount=transaction["amount"],
                    currency=transaction["currency"]
                )
        
        return {
            "success": True,
            "status": status,
            "charge_code": charge.get("code"),
            "pricing": charge.get("pricing"),
            "timeline": timeline
        }
        
    except Exception as e:
        logger.error(f"Coinbase status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============= Stripe Webhook =============

@router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks"""
    try:
        from emergentintegrations.payments.stripe.checkout import StripeCheckout
        
        api_key = os.environ.get("STRIPE_API_KEY", "sk_test_emergent")
        stripe_checkout = StripeCheckout(api_key=api_key)
        
        body = await request.body()
        signature = request.headers.get("Stripe-Signature")
        
        event = await stripe_checkout.handle_webhook(body, signature)
        
        if event.event_type == "checkout.session.completed":
            session_id = event.session_id
            
            # Update transaction
            transaction = await hub_service.get_transaction_by_session(session_id)
            if transaction and transaction.get("status") != "completed":
                await hub_service.update_transaction_status(session_id, "completed", "paid")
                
                await hub_service.record_purchase(
                    user_id=transaction["user_id"],
                    app_id=transaction["app_id"],
                    tier_id=transaction["tier_id"],
                    payment_method="stripe",
                    transaction_id=session_id,
                    amount=transaction["amount"],
                    currency=transaction["currency"]
                )
                
                logger.info(f"✅ Stripe payment completed: {session_id}")
        
        return {"received": True}
        
    except Exception as e:
        logger.error(f"Stripe webhook error: {e}")
        return {"received": True, "error": str(e)}


# ============= Categories =============

@router.get("/categories")
async def get_categories():
    """Get available app categories"""
    categories = [
        {"id": "developer-tools", "name": "Developer Tools", "icon": "code"},
        {"id": "music", "name": "Music & Audio", "icon": "music"},
        {"id": "security", "name": "Security", "icon": "shield"},
        {"id": "productivity", "name": "Productivity", "icon": "briefcase"},
        {"id": "design", "name": "Design & Graphics", "icon": "palette"},
        {"id": "ai", "name": "AI & ML", "icon": "brain"},
        {"id": "games", "name": "Games", "icon": "gamepad"},
        {"id": "finance", "name": "Finance", "icon": "dollar-sign"},
        {"id": "education", "name": "Education", "icon": "book"},
        {"id": "social", "name": "Social", "icon": "users"}
    ]
    return {"success": True, "categories": categories}
