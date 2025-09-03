#endpoint that will be specified as my redirect_uri? will need to accept two query parameter strings.
# google sends in the two query parameters, an authorization code, and state
from fastapi import APIRouter

router = APIRouter()

# main.py or app/main.py
from fastapi import FastAPI, Depends, HTTPException, Query
from starlette.responses import RedirectResponse
import httpx # For making HTTP requests to Google's token endpoint
import secrets # For generating secure state
from typing import Optional

from core.config import settings # Assuming app/config.py

# In a real app, you'd store pending states, e.g., in a temporary cache or session
# For now, let's keep it simple (but remember this for production)
# Example: a dict to store expected states (user_session_id: expected_state)
# For this walkthrough, we'll assume state is passed through frontend for now,
# but reiterate the backend-managed state later.
# In a proper setup, state would be tied to a user session or a temporary cookie.
_pending_states = {} # DO NOT USE THIS IN PRODUCTION!

@router.get("/auth/google/login")
async def google_login():
    """Initiates the Google OAuth flow by redirecting the user."""
    # In a real app, you'd generate and store a secure state here
    # For now, we'll let the frontend handle the initial state
    # (but this should ideally be backend-generated and tracked)
    state = secrets.token_urlsafe(32)
    # Store state linked to user's session/cookie for verification later
    # _pending_states[session_id] = state # Example
    # For now, we'll just pass it through

    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={settings.GOOGLE_CLIENT_ID}&"
        f"redirect_uri={settings.GOOGLE_REDIRECT_URI}&"
        "scope=openid%20profile%20email&"
        "response_type=code&"
        f"state={state}"
    )
    return RedirectResponse(google_auth_url)


@router.get("/auth/google/callback")
async def google_callback(code: str = Query(...), state: str = Query(...)):
    """Handles the redirect from Google after user authentication."""
    print(f"Received code: {code}")
    print(f"Received state: {state}")

    # TODO: Verify the 'state' parameter against what was originally sent.
    # If using _pending_states:
    # if state not in _pending_states.values():
    #     raise HTTPException(status_code=400, detail="Invalid state parameter")
    # del _pending_states[some_session_id] # Clean up

    # This is the endpoint for Step 4 & 5
    # The rest of the logic for exchanging code for tokens will go here.
    # We'll cover that in detail in the next section!

    # For now, just a placeholder success message
    # return {"message": "Google callback received, code and state processed."}
    # Step 5: Exchange code for tokens
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "code": code,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code"
    }

    async with httpx.AsyncClient() as client:
      try:
        response = await client.post(token_url, data=token_data)
        response.raise_for_status() # Raise an exception for bad status codes
        google_tokens = response.json()
        print("Google Tokens Received:", google_tokens)

        # Extract id_token, access_token, (and refresh_token if available)
        id_token = google_tokens.get("id_token")
        access_token = google_tokens.get("access_token")
        refresh_token = google_tokens.get("refresh_token") # May not always be present

        if not id_token:
            raise HTTPException(status_code=500, detail="ID token not received from Google.")

        # TODO: Verify the ID Token (cryptographic signature)
        # For now, we'll parse it. In production, use a library like `python-jose`
        # and Google's public keys to verify the signature and audience.
        # Example (simplified, DO NOT USE IN PRODUCTION without verification!):
        import jwt
        # Google's ID tokens are standard JWTs
        # For full verification you'd need Google's certs and client_id in audience.
        decoded_id_token = jwt.decode(id_token, options={"verify_signature": False}) # Temp for inspection
        print("Decoded ID Token:", decoded_id_token)

        google_user_id = decoded_id_token.get("sub") # 'sub' is Google's unique user ID
        email = decoded_id_token.get("email")
        name = decoded_id_token.get("name")
        picture = decoded_id_token.get("picture")

        # This is where you would move to Step 6 and 7:
        # Fetch user info with access_token (optional, if id_token is enough)
        # Lookup/create user in your SQLite DB
        # Issue your own JWT
        # Redirect back to frontend with your JWT

        return {"message": "Successfully exchanged code for tokens!",
                "user_info": {"id": google_user_id, "email": email, "name": name, "picture": picture}}

      except httpx.HTTPStatusError as e:
        print(f"Error exchanging code: {e.response.text}")
        raise HTTPException(status_code=e.response.status_code, detail=f"Failed to exchange code: {e.response.text}")
      except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")