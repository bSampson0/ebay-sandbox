"""
eBay API OAuth Flow and Listings Retrieval
===========================================

This script demonstrates:
1. OAuth 2.0 authorization flow for eBay API
2. Getting user consent from your friend
3. Retrieving active listings from their store

Prerequisites:
- eBay Developer Account with App Keys
- Your friend needs to authorize your app
"""
import os
import requests
import base64
import json
from urllib.parse import urlencode, parse_qs
import webbrowser
from datetime import datetime, timedelta
from dotenv import load_dotenv
load_dotenv()  # Loads variables from .env

class EbayAuth:
    def __init__(self, client_id=None, client_secret=None, redirect_uri=None, sandbox=None):
        self.client_id = client_id or os.getenv("CLIENT_ID")
        self.client_secret = client_secret or os.getenv("CLIENT_SECRET")
        self.redirect_uri = redirect_uri or os.getenv("REDIRECT_URI")
        self.sandbox = sandbox if sandbox is not None else (os.getenv("SANDBOX", "False") == "True")
        # eBay endpoints
        if self.sandbox:
            self.auth_endpoint = "https://auth.sandbox.ebay.com/oauth2/authorize"
            self.token_endpoint = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"
            self.api_base = "https://api.sandbox.ebay.com"
        else:
            self.auth_endpoint = "https://auth.ebay.com/oauth2/authorize"
            self.token_endpoint = "https://api.ebay.com/identity/v1/oauth2/token"
            self.api_base = "https://api.ebay.com"
    
    def get_auth_url(self, scopes=None):
        """
        Generate the authorization URL for your friend to visit
        
        Common scopes:
        - https://api.ebay.com/oauth/api_scope/sell.marketing.readonly
        - https://api.ebay.com/oauth/api_scope/sell.inventory.readonly
        - https://api.ebay.com/oauth/api_scope/sell.account.readonly
        - https://api.ebay.com/oauth/api_scope/sell.fulfillment.readonly
        """
        if scopes is None:
            scopes = [
                "https://api.ebay.com/oauth/api_scope",
                "https://api.ebay.com/oauth/api_scope/sell.marketing",
                "https://api.ebay.com/oauth/api_scope/sell.inventory.readonly",
                "https://api.ebay.com/oauth/api_scope/sell.inventory",
                "https://api.ebay.com/oauth/api_scope/sell.account.readonly",
                "https://api.ebay.com/oauth/api_scope/sell.account",
                "https://api.ebay.com/oauth/api_scope/sell.fulfillment.readonly",
                "https://api.ebay.com/oauth/api_scope/sell.fulfillment",
                "https://api.ebay.com/oauth/api_scope/sell.analytics.readonly",
                "https://api.ebay.com/oauth/api_scope/sell.finances",
                "https://api.ebay.com/oauth/api_scope/sell.payment.dispute",
                "https://api.ebay.com/oauth/api_scope/commerce.identity.readonly",
                "https://api.ebay.com/oauth/api_scope/sell.reputation",
                "https://api.ebay.com/oauth/api_scope/sell.reputation.readonly",
                "https://api.ebay.com/oauth/api_scope/commerce.notification.subscription",
                "https://api.ebay.com/oauth/api_scope/commerce.notification.subscription.readonly",
                "https://api.ebay.com/oauth/api_scope/sell.stores",
                "https://api.ebay.com/oauth/api_scope/sell.stores.readonly",
                "https://api.ebay.com/oauth/scope/sell.edelivery",
                "https://api.ebay.com/oauth/api_scope/commerce.vero"
            ]
        
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'response_type': 'code',
            'scope': ' '.join(scopes),
            'state': 'your-random-state-string'  # Use a random string for security
        }
        
        url = f"{self.auth_endpoint}?{urlencode(params)}"
        print(f"Authorization URL: {url}")
        return url
    
    def exchange_code_for_token(self, authorization_code):
        """Exchange the authorization code for access token"""
        
        # Create credentials for basic auth
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Authorization': f'Basic {encoded_credentials}'
        }
        
        data = {
            'grant_type': 'authorization_code',
            'code': authorization_code,
            'redirect_uri': self.redirect_uri
        }
        
        response = requests.post(self.token_endpoint, headers=headers, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            print("Token received successfully!")
            return token_data
        else:
            print(f"Error getting token: {response.status_code}")
            print(response.text)
            return None

class EbayAPI:
    def __init__(self, access_token, sandbox=False):
        self.access_token = access_token
        self.sandbox = sandbox
        
        if sandbox:
            self.api_base = "https://api.sandbox.ebay.com"
        else:
            self.api_base = "https://api.ebay.com"
    
    def get_headers(self):
        """Common headers for API requests"""
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def get_inventory_items(self, limit=50, offset=0):
        """
        Get inventory items (listings) from the seller's account
        Uses the Sell Inventory API
        """
        url = f"{self.api_base}/sell/inventory/v1/inventory_item"
        
        params = {
            'limit': limit,
            'offset': offset
        }
        
        response = requests.get(url, headers=self.get_headers(), params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error getting inventory: {response.status_code}")
            print(response.text)
            return None
    
    def get_offers(self, limit=50, offset=0):
        """
        Get active offers (listings) from the seller's account
        Uses the Sell Inventory API
        """
        url = f"{self.api_base}/sell/inventory/v1/offer"
        
        params = {
            'limit': limit,
            'offset': offset
        }
        
        response = requests.get(url, headers=self.get_headers(), params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error getting offers: {response.status_code}")
            print(response.text)
            return None
    
    def get_listings_using_trading_api(self):
        """
        Alternative method using Trading API (older but sometimes more reliable)
        Note: This requires a different authentication method (User Token)
        """
        # This is just for reference - you'd need to implement Trading API auth separately
        pass

def main():
    # Step 1: Configure your app credentials from environment
    CLIENT_ID = os.getenv("CLIENT_ID")
    CLIENT_SECRET = os.getenv("CLIENT_SECRET")
    REDIRECT_URI = os.getenv("REDIRECT_URI")
    SANDBOX = os.getenv("SANDBOX", "False") == "True"

    # Initialize auth helper
    auth = EbayAuth(CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, SANDBOX)

    print("=== eBay OAuth Flow ===")
    print("Step 1: Get authorization from your friend")

    # Generate auth URL
    auth_url = auth.get_auth_url()
    print(f"\nSend this URL to your friend to authorize your app:")
    print(auth_url)
    print("\nAfter they authorize, they'll be redirected to a URL with a 'code' parameter")

    # In a real app, you'd handle the redirect automatically
    # For now, we'll ask the user to paste the code
    authorization_code = input("\nPaste the authorization code here: ")

    # Step 2: Exchange code for token
    print("\nStep 2: Exchanging code for access token...")
    token_data = auth.exchange_code_for_token(authorization_code)

    if token_data:
        access_token = token_data.get('access_token')
        print(f"Access token: {access_token[:20]}...")

        # Step 3: Make API calls
        print("\nStep 3: Getting listings from your friend's store...")
        api = EbayAPI(access_token, sandbox=SANDBOX)

        # Try to get inventory items
        inventory = api.get_inventory_items()
        if inventory:
            print(f"\nFound {len(inventory.get('inventoryItems', []))} inventory items:")
            for item in inventory.get('inventoryItems', [])[:5]:  # Show first 5
                print(f"- SKU: {item.get('sku', 'N/A')}")
                product = item.get('product', {})
                print(f"  Title: {product.get('title', 'N/A')}")
                print(f"  Condition: {product.get('condition', 'N/A')}")
                print()

        # Try to get active offers
        offers = api.get_offers()
        if offers:
            print(f"\nFound {len(offers.get('offers', []))} active offers:")
            for offer in offers.get('offers', [])[:5]:  # Show first 5
                print(f"- Offer ID: {offer.get('offerId', 'N/A')}")
                print(f"  SKU: {offer.get('sku', 'N/A')}")
                listing = offer.get('listing', {})
                print(f"  Title: {listing.get('title', 'N/A')}")
                print(f"  Price: {offer.get('pricingSummary', {}).get('price', {}).get('value', 'N/A')}")
                print(f"  Status: {offer.get('status', 'N/A')}")
                print()

def save_token_data(token_data, filename="ebay_tokens.json"):
    """Save token data for future use"""
    with open(filename, 'w') as f:
        json.dump(token_data, f, indent=2)
    print(f"Token data saved to {filename}")

def load_token_data(filename="ebay_tokens.json"):
    """Load previously saved token data"""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

if __name__ == "__main__":
    # Check if we have saved tokens
    saved_tokens = load_token_data()
    if saved_tokens:
        print("Found saved tokens. Using existing access token...")
        # You might want to check if the token is still valid/refresh if needed
        SANDBOX = os.getenv("SANDBOX", "False") == "True"
        api = EbayAPI(saved_tokens['access_token'], sandbox=SANDBOX)
        # Make your API calls here
    else:
        main()