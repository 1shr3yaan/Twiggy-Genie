from mcp.server.auth.provider import AccessToken
from mcp.server.auth.middleware.auth_context import get_access_token

from app.database import SessionLocal
from app.models import User
from app.utils.security import decode_access_token


class TwiggyTokenVerifier:

    async def verify_token(self, token: str):

        user_id = decode_access_token(token)

        if not user_id:
            return None

        with SessionLocal() as db:

            user = db.get(User, user_id)

            if user is None:
                return None

        return AccessToken(
            token=token,
            client_id=user_id,
            scopes=[]
        )


def get_mcp_user(db):

    token = get_access_token()

    if token is None:
        raise ValueError("Authentication required")

    user = db.get(User, token.client_id)

    if user is None:
        raise ValueError("User not found")

    return user