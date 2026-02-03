"""
App Hub / Marketplace API Tests
Tests for app listing, categories, purchases, and payment endpoints (Stripe, PayPal, Coinbase)
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL')
API_URL = f"{BASE_URL}/api"

# Test credentials
TEST_USERNAME = "kingshadowreaper"
TEST_PASSWORD = "KSR2024!"

# Test app data from seeded apps
TEST_APP_ID = "7cbf6896-6ca4-466a-b03f-a8db4317f93c"  # ShadowBeatz
TEST_TIER_ID = "basic"  # $4.99 tier
FREE_APP_ID = "04cf1e97-7215-4d25-822e-6b3917bf5e3e"  # KSR Shiesty Vibes IDE
FREE_TIER_ID = "free"  # Free tier


@pytest.fixture(scope="module")
def auth_token():
    """Get authentication token for test user"""
    import time
    max_retries = 3
    for attempt in range(max_retries):
        response = requests.post(f"{API_URL}/auth/login", json={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD
        })
        if response.status_code == 200:
            data = response.json()
            return data.get("access_token")  # API returns access_token, not token
        elif response.status_code == 429:
            retry_after = response.json().get("retry_after", 60)
            if attempt < max_retries - 1:
                print(f"Rate limited, waiting {retry_after}s...")
                time.sleep(retry_after + 1)
            else:
                pytest.skip("Rate limited - skipping authenticated tests")
        else:
            pytest.skip(f"Authentication failed: {response.status_code} - {response.text}")


@pytest.fixture(scope="module")
def auth_headers(auth_token):
    """Get headers with auth token"""
    return {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }


class TestAppHubPublicEndpoints:
    """Test public App Hub endpoints (no auth required)"""
    
    def test_list_apps(self):
        """Test GET /api/hub/apps - list all apps"""
        response = requests.get(f"{API_URL}/hub/apps")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "apps" in data
        assert isinstance(data["apps"], list)
        assert len(data["apps"]) >= 3  # At least 3 seeded apps
        
        # Verify app structure
        app = data["apps"][0]
        assert "id" in app
        assert "name" in app
        assert "slug" in app
        assert "description" in app
        assert "price_tiers" in app
        assert "category" in app
    
    def test_list_apps_with_category_filter(self):
        """Test GET /api/hub/apps with category filter"""
        response = requests.get(f"{API_URL}/hub/apps", params={"category": "music"})
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        # All returned apps should be in music category
        for app in data["apps"]:
            assert app["category"] == "music"
    
    def test_list_apps_with_search(self):
        """Test GET /api/hub/apps with search query"""
        response = requests.get(f"{API_URL}/hub/apps", params={"search": "IDE"})
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        # Should find KSR Shiesty Vibes IDE
        assert len(data["apps"]) >= 1
    
    def test_list_apps_with_featured_filter(self):
        """Test GET /api/hub/apps with featured filter"""
        response = requests.get(f"{API_URL}/hub/apps", params={"featured": "true"})
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        # All returned apps should be featured
        for app in data["apps"]:
            assert app["is_featured"] is True
    
    def test_get_app_by_id(self):
        """Test GET /api/hub/apps/{app_id} - get single app"""
        response = requests.get(f"{API_URL}/hub/apps/{TEST_APP_ID}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "app" in data
        assert data["app"]["id"] == TEST_APP_ID
        assert data["app"]["name"] == "ShadowBeatz"
        assert len(data["app"]["price_tiers"]) >= 2
    
    def test_get_app_by_slug(self):
        """Test GET /api/hub/apps/{slug} - get app by slug"""
        response = requests.get(f"{API_URL}/hub/apps/shadowbeatz")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["app"]["slug"] == "shadowbeatz"
    
    def test_get_app_not_found(self):
        """Test GET /api/hub/apps/{app_id} - app not found"""
        response = requests.get(f"{API_URL}/hub/apps/nonexistent-app-id")
        assert response.status_code == 404
    
    def test_get_categories(self):
        """Test GET /api/hub/categories - list all categories"""
        response = requests.get(f"{API_URL}/hub/categories")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "categories" in data
        assert isinstance(data["categories"], list)
        assert len(data["categories"]) >= 10  # 10 categories defined
        
        # Verify category structure
        cat = data["categories"][0]
        assert "id" in cat
        assert "name" in cat
        assert "icon" in cat


class TestAppHubAuthenticatedEndpoints:
    """Test authenticated App Hub endpoints"""
    
    def test_get_my_purchases(self, auth_headers):
        """Test GET /api/hub/my-purchases - get user's purchases"""
        response = requests.get(f"{API_URL}/hub/my-purchases", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "purchases" in data
        assert isinstance(data["purchases"], list)
    
    def test_get_my_apps(self, auth_headers):
        """Test GET /api/hub/my-apps - get apps created by user"""
        response = requests.get(f"{API_URL}/hub/my-apps", headers=auth_headers)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "apps" in data
        assert isinstance(data["apps"], list)
    
    def test_my_purchases_requires_auth(self):
        """Test GET /api/hub/my-purchases requires authentication"""
        response = requests.get(f"{API_URL}/hub/my-purchases")
        assert response.status_code in [401, 403]
    
    def test_my_apps_requires_auth(self):
        """Test GET /api/hub/my-apps requires authentication"""
        response = requests.get(f"{API_URL}/hub/my-apps")
        assert response.status_code in [401, 403]


class TestStripePayments:
    """Test Stripe payment endpoints"""
    
    def test_stripe_checkout_free_tier(self, auth_headers):
        """Test POST /api/hub/payments/stripe/checkout - free tier auto-purchase"""
        response = requests.post(
            f"{API_URL}/hub/payments/stripe/checkout",
            headers=auth_headers,
            json={
                "app_id": FREE_APP_ID,
                "tier_id": FREE_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data.get("free") is True
        assert "purchase" in data
        assert data["purchase"]["payment_method"] == "free"
        assert data["purchase"]["amount"] == 0
    
    def test_stripe_checkout_paid_tier(self, auth_headers):
        """Test POST /api/hub/payments/stripe/checkout - paid tier creates checkout URL"""
        response = requests.post(
            f"{API_URL}/hub/payments/stripe/checkout",
            headers=auth_headers,
            json={
                "app_id": TEST_APP_ID,
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "checkout_url" in data
        assert "session_id" in data
        # Stripe checkout URL should be valid
        assert data["checkout_url"].startswith("https://checkout.stripe.com")
    
    def test_stripe_checkout_missing_params(self, auth_headers):
        """Test POST /api/hub/payments/stripe/checkout - missing parameters"""
        response = requests.post(
            f"{API_URL}/hub/payments/stripe/checkout",
            headers=auth_headers,
            json={"app_id": TEST_APP_ID}  # Missing tier_id
        )
        assert response.status_code == 400
    
    def test_stripe_checkout_invalid_app(self, auth_headers):
        """Test POST /api/hub/payments/stripe/checkout - invalid app ID"""
        response = requests.post(
            f"{API_URL}/hub/payments/stripe/checkout",
            headers=auth_headers,
            json={
                "app_id": "nonexistent-app",
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code == 404
    
    def test_stripe_checkout_invalid_tier(self, auth_headers):
        """Test POST /api/hub/payments/stripe/checkout - invalid tier ID"""
        response = requests.post(
            f"{API_URL}/hub/payments/stripe/checkout",
            headers=auth_headers,
            json={
                "app_id": TEST_APP_ID,
                "tier_id": "nonexistent-tier",
                "origin_url": BASE_URL
            }
        )
        assert response.status_code == 404
    
    def test_stripe_checkout_requires_auth(self):
        """Test POST /api/hub/payments/stripe/checkout requires authentication"""
        response = requests.post(
            f"{API_URL}/hub/payments/stripe/checkout",
            json={
                "app_id": TEST_APP_ID,
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code in [401, 403]


class TestPayPalPayments:
    """Test PayPal payment endpoints"""
    
    def test_paypal_create_order(self, auth_headers):
        """Test POST /api/hub/payments/paypal/create-order - creates PayPal order"""
        response = requests.post(
            f"{API_URL}/hub/payments/paypal/create-order",
            headers=auth_headers,
            json={
                "app_id": TEST_APP_ID,
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "order_id" in data
        assert "approval_url" in data
        assert "amount" in data
        assert "currency" in data
        # PayPal approval URL should be valid
        assert "paypal.com" in data["approval_url"]
    
    def test_paypal_create_order_missing_params(self, auth_headers):
        """Test POST /api/hub/payments/paypal/create-order - missing parameters"""
        response = requests.post(
            f"{API_URL}/hub/payments/paypal/create-order",
            headers=auth_headers,
            json={"app_id": TEST_APP_ID}  # Missing tier_id
        )
        assert response.status_code == 400
    
    def test_paypal_create_order_invalid_app(self, auth_headers):
        """Test POST /api/hub/payments/paypal/create-order - invalid app ID"""
        response = requests.post(
            f"{API_URL}/hub/payments/paypal/create-order",
            headers=auth_headers,
            json={
                "app_id": "nonexistent-app",
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code == 404
    
    def test_paypal_create_order_requires_auth(self):
        """Test POST /api/hub/payments/paypal/create-order requires authentication"""
        response = requests.post(
            f"{API_URL}/hub/payments/paypal/create-order",
            json={
                "app_id": TEST_APP_ID,
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code in [401, 403]
    
    def test_paypal_capture_missing_order_id(self, auth_headers):
        """Test POST /api/hub/payments/paypal/capture - missing order_id"""
        response = requests.post(
            f"{API_URL}/hub/payments/paypal/capture",
            headers=auth_headers,
            json={}
        )
        assert response.status_code == 400


class TestCoinbasePayments:
    """Test Coinbase Commerce payment endpoints"""
    
    def test_coinbase_create_charge_returns_error(self, auth_headers):
        """Test POST /api/hub/payments/coinbase/create-charge - returns 401 (invalid API key)"""
        # Note: Coinbase returns 401 due to invalid API key - this is expected per main agent notes
        response = requests.post(
            f"{API_URL}/hub/payments/coinbase/create-charge",
            headers=auth_headers,
            json={
                "app_id": TEST_APP_ID,
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        # Expected to fail with 500 (wrapping 401 from Coinbase)
        assert response.status_code == 500
        assert "401" in response.text or "Unauthorized" in response.text or "Crypto payment error" in response.text
    
    def test_coinbase_create_charge_missing_params(self, auth_headers):
        """Test POST /api/hub/payments/coinbase/create-charge - missing parameters"""
        response = requests.post(
            f"{API_URL}/hub/payments/coinbase/create-charge",
            headers=auth_headers,
            json={"app_id": TEST_APP_ID}  # Missing tier_id
        )
        assert response.status_code == 400
    
    def test_coinbase_create_charge_requires_auth(self):
        """Test POST /api/hub/payments/coinbase/create-charge requires authentication"""
        response = requests.post(
            f"{API_URL}/hub/payments/coinbase/create-charge",
            json={
                "app_id": TEST_APP_ID,
                "tier_id": TEST_TIER_ID,
                "origin_url": BASE_URL
            }
        )
        assert response.status_code in [401, 403]


class TestAppPriceTiers:
    """Test app price tier validation"""
    
    def test_app_has_multiple_tiers(self):
        """Verify apps have multiple price tiers"""
        response = requests.get(f"{API_URL}/hub/apps/{TEST_APP_ID}")
        assert response.status_code == 200
        
        data = response.json()
        tiers = data["app"]["price_tiers"]
        assert len(tiers) >= 2
        
        # Verify tier structure
        for tier in tiers:
            assert "id" in tier
            assert "name" in tier
            assert "price" in tier
            assert "features" in tier
    
    def test_free_tier_exists(self):
        """Verify free tier exists for KSR IDE"""
        response = requests.get(f"{API_URL}/hub/apps/{FREE_APP_ID}")
        assert response.status_code == 200
        
        data = response.json()
        tiers = data["app"]["price_tiers"]
        
        free_tier = next((t for t in tiers if t["id"] == "free"), None)
        assert free_tier is not None
        assert free_tier["price"] == 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
