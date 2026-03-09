import os

from dotenv import load_dotenv


load_dotenv()


class Settings:
    supabase_url: str = os.getenv("SUPABASE_URL", "").strip()
    supabase_key: str = os.getenv("SUPABASE_KEY", "").strip()
    supabase_schema: str = os.getenv("SUPABASE_SCHEMA", "public").strip()
    use_supabase: bool = bool(supabase_url and supabase_key)


settings = Settings()
