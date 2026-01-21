from supabase import create_client, Client
from utils.config import settings


supabase_url = 'https://xfivbwynviaqzwcqwtjx.supabase.co'
supabase_key = 'sb_secret_rGjT4cXvwtzJnmCtN7lCtQ_r1n7wLCw'
supabase = create_client(supabase_url, supabase_key)

result = supabase.table('user').select('*').execute()
print(result)

