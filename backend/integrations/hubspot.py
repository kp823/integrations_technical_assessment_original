import json
import os
import httpx
from fastapi import Request, HTTPException

HUBSPOT_CLIENT_ID="b1fb8618-a71b-4276-b137-b51c10d93c8f"
HUBSPOT_CLIENT_SECRET="745f1e88-8ac9-4433-a8bf-fe4a886c3063"
HUBSPOT_REDIRECT_URI="http://localhost:8000/integrations/hubspot/oauth2callback"

HUBSPOT_AUTH_URL = "https://app.hubspot.com/oauth/authorize"
HUBSPOT_TOKEN_URL = "https://api.hubapi.com/oauth/v1/token"
HUBSPOT_CONTACTS_URL = "https://api.hubapi.com/crm/v3/objects/contacts"

user_tokens = {}

async def authorize_hubspot(user_id, org_id):
    auth_url = (
        f"{HUBSPOT_AUTH_URL}?client_id={HUBSPOT_CLIENT_ID}"
        f"&redirect_uri={HUBSPOT_REDIRECT_URI}&scope=oauth%20crm.objects.contacts.read"
    )
    return {"redirect_url": auth_url}

async def oauth2callback_hubspot(request: Request):
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Authorization code missing.")

    data = {
        "grant_type": "authorization_code",
        "client_id": HUBSPOT_CLIENT_ID,
        "client_secret": HUBSPOT_CLIENT_SECRET,
        "redirect_uri": HUBSPOT_REDIRECT_URI,
        "code": code,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(HUBSPOT_TOKEN_URL, data=data)

    if response.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to get access token.")

    token_data = response.json()
    user_tokens["access_token"] = token_data["access_token"]

    return {"message": "Authorization successful", "access_token": token_data["access_token"]}

async def get_hubspot_credentials(user_id, org_id):
    if "access_token" not in user_tokens:
        raise HTTPException(status_code=404, detail="No credentials found.")
    
    return {"access_token": user_tokens["access_token"]}

async def create_integration_item_metadata_object(response_json):
    items = []
    for contact in response_json.get("results", []):
        items.append({
            "id": contact.get("id"),
            "name": contact.get("properties", {}).get("firstname", "Unknown"),
            "email": contact.get("properties", {}).get("email", "No email"),
        })
    return items

async def get_items_hubspot(credentials):
    access_token = json.loads(credentials)
    if not access_token:
        raise HTTPException(status_code=401, detail="Missing HubSpot access token.")

    headers = {"Authorization": f"Bearer {access_token}"}

    async with httpx.AsyncClient() as client:
        response = await client.get(HUBSPOT_CONTACTS_URL, headers=headers)

    if response.status_code != 200:
        raise HTTPException(status_code=400, detail="Failed to fetch HubSpot items.")

    response_json = response.json()
    return await create_integration_item_metadata_object(response_json)
