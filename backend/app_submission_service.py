"""
App Submission & Marketplace Service
Handles app submissions, security scanning, approval workflow, and commission tracking
"""

import os
import re
import logging
import uuid
import hashlib
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from enum import Enum

logger = logging.getLogger(__name__)

# Pricing constants
BASIC_SUBSCRIPTION = 5.00  # $5/month for app usage
LISTING_FEE = 2.00  # +$2/month to list apps ($7 total)
COMMISSION_RATE = 0.10  # 10% commission
FL_SALES_TAX = 0.085  # 8.5% Florida sales tax
MIN_APP_PRICE = 1.00
MAX_APP_PRICE = 30.00


class SubscriptionTier(Enum):
    FREE = "free"  # Can view/use free apps only
    BASIC = "basic"  # $5/month - can use KSR IDE
    SELLER = "seller"  # $7/month - can list apps
    ENTERPRISE = "enterprise"  # Custom pricing


class AppStatus(Enum):
    DRAFT = "draft"
    PENDING_SCAN = "pending_scan"
    SCANNING = "scanning"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    DELISTED = "delisted"


class SecurityScanner:
    """Basic security scanner for app submissions"""
    
    # Patterns that indicate potentially malicious code
    DANGEROUS_PATTERNS = [
        r'eval\s*\(',  # eval() calls
        r'exec\s*\(',  # exec() calls
        r'__import__\s*\(',  # dynamic imports
        r'subprocess\.',  # subprocess usage
        r'os\.system\s*\(',  # system calls
        r'os\.popen\s*\(',  # popen calls
        r'shutil\.rmtree',  # recursive delete
        r'rm\s+-rf',  # shell delete
        r'curl.*\|.*sh',  # curl pipe to shell
        r'wget.*\|.*sh',  # wget pipe to shell
        r'document\.cookie',  # cookie stealing
        r'localStorage\.',  # storage access (flag for review)
        r'window\.location\s*=',  # redirect
        r'<script.*>.*<\/script>',  # inline scripts in data
        r'javascript:',  # javascript protocol
        r'data:text/html',  # data URI injection
        r'atob\s*\(',  # base64 decode (often used to hide malicious code)
        r'String\.fromCharCode',  # char code obfuscation
        r'\\x[0-9a-fA-F]{2}',  # hex escapes
        r'crypto\s*\.\s*subtle',  # crypto API (flag for review)
        r'XMLHttpRequest',  # AJAX (flag for review)
        r'fetch\s*\([\'"]http',  # external fetch
    ]
    
    # Patterns that are likely malware signatures
    MALWARE_PATTERNS = [
        r'document\.write.*<iframe',  # iframe injection
        r'window\.opener',  # opener access
        r'\.innerHTML\s*=.*<script',  # script injection via innerHTML
        r'keylogger',
        r'ransomware',
        r'cryptominer',
        r'miner\.start',
        r'coinhive',
    ]
    
    @classmethod
    def scan_code(cls, code: str, filename: str) -> Dict[str, Any]:
        """Scan code for security issues"""
        issues = []
        severity = "clean"
        
        # Check for dangerous patterns
        for pattern in cls.DANGEROUS_PATTERNS:
            matches = re.findall(pattern, code, re.IGNORECASE)
            if matches:
                issues.append({
                    "type": "warning",
                    "pattern": pattern,
                    "count": len(matches),
                    "file": filename,
                    "message": f"Potentially dangerous pattern found: {pattern}"
                })
                if severity == "clean":
                    severity = "warning"
        
        # Check for malware patterns
        for pattern in cls.MALWARE_PATTERNS:
            matches = re.findall(pattern, code, re.IGNORECASE)
            if matches:
                issues.append({
                    "type": "critical",
                    "pattern": pattern,
                    "count": len(matches),
                    "file": filename,
                    "message": f"Malware signature detected: {pattern}"
                })
                severity = "critical"
        
        return {
            "severity": severity,
            "issues": issues,
            "scanned_at": datetime.now(timezone.utc).isoformat()
        }
    
    @classmethod
    def scan_project(cls, files: List[Dict]) -> Dict[str, Any]:
        """Scan all files in a project"""
        all_issues = []
        overall_severity = "clean"
        files_scanned = 0
        
        for file in files:
            content = file.get("content", "")
            filename = file.get("name", "unknown")
            
            # Skip binary/large files
            if len(content) > 500000:
                continue
                
            result = cls.scan_code(content, filename)
            all_issues.extend(result["issues"])
            
            if result["severity"] == "critical":
                overall_severity = "critical"
            elif result["severity"] == "warning" and overall_severity == "clean":
                overall_severity = "warning"
            
            files_scanned += 1
        
        return {
            "passed": overall_severity != "critical",
            "severity": overall_severity,
            "issues": all_issues,
            "files_scanned": files_scanned,
            "scanned_at": datetime.now(timezone.utc).isoformat()
        }


class AppSubmissionService:
    """Service for managing app submissions and marketplace"""
    
    def __init__(self, db):
        self.db = db
        self.apps = db.marketplace_apps
        self.submissions = db.app_submissions
        self.subscriptions = db.user_subscriptions
        self.transactions = db.marketplace_transactions
        self.commissions = db.commission_records
    
    async def get_user_subscription(self, user_id: str) -> Dict:
        """Get user's current subscription status"""
        sub = await self.subscriptions.find_one({"user_id": user_id}, {"_id": 0})
        if not sub:
            return {
                "user_id": user_id,
                "tier": SubscriptionTier.FREE.value,
                "active": False,
                "can_use_ide": False,
                "can_list_apps": False
            }
        return sub
    
    async def update_subscription(self, user_id: str, tier: str, payment_id: str = None) -> Dict:
        """Update user's subscription tier"""
        now = datetime.now(timezone.utc)
        
        sub_data = {
            "user_id": user_id,
            "tier": tier,
            "active": True,
            "can_use_ide": tier in [SubscriptionTier.BASIC.value, SubscriptionTier.SELLER.value, SubscriptionTier.ENTERPRISE.value],
            "can_list_apps": tier in [SubscriptionTier.SELLER.value, SubscriptionTier.ENTERPRISE.value],
            "payment_id": payment_id,
            "updated_at": now.isoformat(),
            "next_billing": None  # Set by payment processor
        }
        
        await self.subscriptions.update_one(
            {"user_id": user_id},
            {"$set": sub_data},
            upsert=True
        )
        
        return sub_data
    
    async def submit_app_for_review(
        self,
        user_id: str,
        project_id: str,
        app_name: str,
        description: str,
        price: float,
        category: str,
        files: List[Dict]
    ) -> Dict:
        """Submit an app for security scan and admin review"""
        
        # Validate price
        if price < MIN_APP_PRICE or price > MAX_APP_PRICE:
            raise ValueError(f"Price must be between ${MIN_APP_PRICE} and ${MAX_APP_PRICE}")
        
        # Check user has seller subscription
        sub = await self.get_user_subscription(user_id)
        if not sub.get("can_list_apps"):
            raise ValueError("Seller subscription ($7/month) required to list apps")
        
        submission_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        
        # Run security scan
        scan_result = SecurityScanner.scan_project(files)
        
        submission = {
            "id": submission_id,
            "user_id": user_id,
            "project_id": project_id,
            "app_name": app_name,
            "description": description,
            "requested_price": price,
            "category": category,
            "status": AppStatus.PENDING_APPROVAL.value if scan_result["passed"] else AppStatus.REJECTED.value,
            "security_scan": scan_result,
            "submitted_at": now.isoformat(),
            "updated_at": now.isoformat(),
            "admin_notes": None,
            "rejection_reason": "Security scan failed - malicious code detected" if not scan_result["passed"] else None
        }
        
        await self.submissions.insert_one(submission)
        
        return {
            "submission_id": submission_id,
            "status": submission["status"],
            "security_scan": scan_result,
            "message": "App submitted for review" if scan_result["passed"] else "App rejected due to security concerns"
        }
    
    async def get_pending_submissions(self) -> List[Dict]:
        """Get all apps pending admin approval"""
        cursor = self.submissions.find(
            {"status": AppStatus.PENDING_APPROVAL.value},
            {"_id": 0}
        ).sort("submitted_at", 1)
        return await cursor.to_list(length=100)
    
    async def approve_app(
        self,
        submission_id: str,
        admin_id: str,
        approved_price: float = None,
        admin_notes: str = None
    ) -> Dict:
        """Admin approves an app for listing"""
        
        submission = await self.submissions.find_one({"id": submission_id})
        if not submission:
            raise ValueError("Submission not found")
        
        if submission["status"] != AppStatus.PENDING_APPROVAL.value:
            raise ValueError(f"App is not pending approval (status: {submission['status']})")
        
        now = datetime.now(timezone.utc)
        final_price = approved_price or submission["requested_price"]
        
        # Create marketplace listing
        app_id = str(uuid.uuid4())
        app_slug = submission["app_name"].lower().replace(" ", "-")[:30]
        
        app_listing = {
            "id": app_id,
            "slug": app_slug,
            "name": submission["app_name"],
            "description": submission["description"],
            "price": final_price,
            "price_display": f"${final_price:.2f}/month",
            "category": submission["category"],
            "owner_id": submission["user_id"],
            "project_id": submission["project_id"],
            "submission_id": submission_id,
            "status": "active",
            "approved_by": admin_id,
            "approved_at": now.isoformat(),
            "created_at": now.isoformat(),
            "downloads": 0,
            "rating": 0,
            "reviews": []
        }
        
        await self.apps.insert_one(app_listing)
        
        # Update submission status
        await self.submissions.update_one(
            {"id": submission_id},
            {"$set": {
                "status": AppStatus.APPROVED.value,
                "approved_price": final_price,
                "app_id": app_id,
                "admin_notes": admin_notes,
                "approved_by": admin_id,
                "approved_at": now.isoformat(),
                "updated_at": now.isoformat()
            }}
        )
        
        return {
            "success": True,
            "app_id": app_id,
            "message": f"App '{submission['app_name']}' approved and listed at ${final_price}/month"
        }
    
    async def reject_app(
        self,
        submission_id: str,
        admin_id: str,
        reason: str
    ) -> Dict:
        """Admin rejects an app"""
        
        submission = await self.submissions.find_one({"id": submission_id})
        if not submission:
            raise ValueError("Submission not found")
        
        now = datetime.now(timezone.utc)
        
        await self.submissions.update_one(
            {"id": submission_id},
            {"$set": {
                "status": AppStatus.REJECTED.value,
                "rejection_reason": reason,
                "rejected_by": admin_id,
                "rejected_at": now.isoformat(),
                "updated_at": now.isoformat()
            }}
        )
        
        return {
            "success": True,
            "message": f"App rejected: {reason}"
        }
    
    async def record_sale(
        self,
        app_id: str,
        buyer_id: str,
        amount: float,
        payment_method: str,
        payment_id: str
    ) -> Dict:
        """Record a sale and calculate commission"""
        
        app = await self.apps.find_one({"id": app_id})
        if not app:
            raise ValueError("App not found")
        
        now = datetime.now(timezone.utc)
        
        # Calculate commission
        commission = amount * COMMISSION_RATE
        seller_amount = amount - commission
        
        # Record transaction
        transaction_id = str(uuid.uuid4())
        transaction = {
            "id": transaction_id,
            "app_id": app_id,
            "app_name": app["name"],
            "seller_id": app["owner_id"],
            "buyer_id": buyer_id,
            "gross_amount": amount,
            "commission": commission,
            "seller_amount": seller_amount,
            "payment_method": payment_method,
            "payment_id": payment_id,
            "created_at": now.isoformat()
        }
        
        await self.transactions.insert_one(transaction)
        
        # Record commission
        commission_record = {
            "id": str(uuid.uuid4()),
            "transaction_id": transaction_id,
            "app_id": app_id,
            "seller_id": app["owner_id"],
            "amount": commission,
            "rate": COMMISSION_RATE,
            "created_at": now.isoformat()
        }
        
        await self.commissions.insert_one(commission_record)
        
        # Update app stats
        await self.apps.update_one(
            {"id": app_id},
            {"$inc": {"downloads": 1}}
        )
        
        return {
            "transaction_id": transaction_id,
            "gross_amount": amount,
            "commission": commission,
            "seller_receives": seller_amount
        }
    
    async def get_commission_summary(self, start_date: str = None, end_date: str = None) -> Dict:
        """Get commission summary for admin dashboard"""
        
        query = {}
        if start_date:
            query["created_at"] = {"$gte": start_date}
        if end_date:
            query.setdefault("created_at", {})["$lte"] = end_date
        
        cursor = self.commissions.find(query, {"_id": 0})
        records = await cursor.to_list(length=1000)
        
        total_commission = sum(r["amount"] for r in records)
        
        return {
            "total_commission": total_commission,
            "transaction_count": len(records),
            "records": records[:50]  # Limit for response size
        }
    
    async def get_seller_earnings(self, user_id: str) -> Dict:
        """Get earnings summary for a seller"""
        
        cursor = self.transactions.find(
            {"seller_id": user_id},
            {"_id": 0}
        ).sort("created_at", -1)
        
        transactions = await cursor.to_list(length=100)
        
        total_gross = sum(t["gross_amount"] for t in transactions)
        total_commission = sum(t["commission"] for t in transactions)
        total_earnings = sum(t["seller_amount"] for t in transactions)
        
        return {
            "total_gross": total_gross,
            "total_commission_paid": total_commission,
            "total_earnings": total_earnings,
            "transaction_count": len(transactions),
            "recent_transactions": transactions[:10]
        }


def calculate_monthly_charge(base_amount: float, include_tax: bool = True) -> Dict:
    """Calculate monthly charge with FL sales tax"""
    subtotal = base_amount
    tax = subtotal * FL_SALES_TAX if include_tax else 0
    total = subtotal + tax
    
    return {
        "subtotal": round(subtotal, 2),
        "tax_rate": FL_SALES_TAX,
        "tax_amount": round(tax, 2),
        "total": round(total, 2)
    }
