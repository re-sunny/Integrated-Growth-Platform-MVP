from supabase import Client, create_client
from supabase.client import ClientOptions

from .config import settings


def get_supabase() -> Client | None:
    if not settings.use_supabase:
        return None

    return create_client(
        settings.supabase_url,
        settings.supabase_key,
        options=ClientOptions(schema=settings.supabase_schema, postgrest_client_timeout=10),
    )
