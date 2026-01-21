from typing import Annotated, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from clickhouse_driver import Client
from app.logging import logger
from app.api.models import AuthenticatedUser, DailyTelemetry, ReportResponse
from app.settings import settings
from app.logging import logger


router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

def get_chickhouse_client() -> Client:
    logger.info(f"Connecting to {settings.CLICKHOUSE_HOST}:{settings.CLICKHOUSE_PORT}, db {settings.CLICKHOUSE_DB}")
    return Client(
        host=settings.CLICKHOUSE_HOST,
        port=int(settings.CLICKHOUSE_PORT),
        user=settings.CLICKHOUSE_USER,
        password=settings.CLICKHOUSE_PASSWORD,
        database=settings.CLICKHOUSE_DB,
        settings={"use_numpy": False},
    )

def jwks_client() -> jwt.PyJWKClient:
    jwks_url = f"{settings.JWKS_BASE_URL}/realms/{settings.REALM}/protocol/openid-connect/certs"
    
    logger.info(f"jwks url is {jwks_url}")

    return jwt.PyJWKClient(jwks_url, timeout=30, cache_keys=True)

def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)]
) -> Dict[str, Any]:
    """
    Проверяет токен через JWKS → возвращает payload (sub, email, roles)
    """
    jwks = jwks_client()

    try:
        signing_key = jwks.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=[settings.JWT_ALGORITHM],
            audience=settings.CLIENT_ID,
            issuer=f"{settings.JWT_ISSUER_URL}/realms/{settings.REALM}",
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_iat": True,
                "verify_aud": False,
                "require": ["exp", "iat", "iss", "sub", "userid"],
            },
        )

        roles = payload.get("realm_access", {}).get("roles", [])
        return AuthenticatedUser(
            userid=payload["userid"],
            username=payload.get("preferred_username"),
            email=payload.get("email"),
            subject=payload["sub"],            
            roles=roles,
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.InvalidIssuerError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid issuer")
    except jwt.InvalidTokenError as e:
        logger.error({str(e)})
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Invalid token: {str(e)}")
    except Exception as e:
        logger.error({str(e)})
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Auth error: {str(e)}")

@router.get("/healthcheck")
async def healthcheck():
    logger.debug('Call healthcheck')
    return {"status": "OK"}

# response_model=ReportResponse
@router.get("/reports")
async def get_report(
    user: AuthenticatedUser = Depends(get_current_user),
):
    if settings.PROTHETIC_ROLE not in user.roles:
        logger.error(f"User {user.email} not in {settings.PROTHETIC_ROLE}. Jwt roles {', '.join(user.roles)}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Report access is allowed only for prosthetic users",
        )
    client = get_chickhouse_client()
    data = client.execute(
        """
        SELECT
            customer_id,
            event_date,
            prosthesis_id,
            events_cnt,
            error_events_cnt ,
            avg_response_ms,
            p95_response_ms,
            avg_battery_level,
            full_name,
            country
        FROM bionicpro.dm_user_daily_telemetry
        WHERE 
            customer_id = %(customer_id)s
        """,
        {"customer_id": user.userid},
    )

    if not data:
        return ReportResponse(
            customer_id=user.userid,
            full_name="",
            country="",
            details=[],
        )
    
    details: list[DailyTelemetry] = []    
    for row in data:
        (
            customer_id,
            event_date,
            prosthesis_id,
            events_cnt,
            error_events_cnt,
            avg_response_ms,
            p95_response_ms,
            avg_battery_level,
            full_name,
            country,
        ) = row

        details.append(
            DailyTelemetry(
                event_date=event_date,
                prosthesis_id=prosthesis_id,
                events=events_cnt,
                error_events=error_events_cnt,
                avg_response_ms=avg_response_ms,
                p95_response_ms=p95_response_ms,
                avg_battery_level=avg_battery_level,
            )
        )

    return ReportResponse(
        customer_id=customer_id,
        full_name=full_name,
        country=country,
        details=details,
    )
