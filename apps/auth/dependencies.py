from supabase import acreate_client, AsyncClient
from utils.config import settings

async def get_supabase_client():
    supabase: AsyncClient = acreate_client(settings.SUPABASE_URL, settings.SUPABASE_SECRET_KEY)
    return supabase