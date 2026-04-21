from dotenv import dotenv_values,load_dotenv
import os
config = dotenv_values(".env")
# Load .env into process env without overriding variables already exported in shell.
load_dotenv(".env", override=False)

# Allow runtime env vars (e.g., $env:DATABASE_URL) to take precedence over .env values.
file_config = {k: v for k, v in dotenv_values(".env").items() if v not in (None, "")}
env_config = {k: v for k, v in os.environ.items() if v not in (None, "")}
config = {**file_config, **env_config}
"""
Config is
ic| config: OrderedDict([('DATABASE_HOST', 'aws-1-ap-northeast-1.pooler.supabase.com'),
                         ('DATABASE_PORT', '5432'),
                         ('DATABASE', 'postgres'),
                         ('DATABASE_USER', 'postgres.ezqeadgxlscjrmjgxgii'),
                         ('DATABASE_PASSWORD', 'KxZfGR9sekXahj0z'),
                         ('DATABASE_URL',
                          'postgresql://postgres.ezqeadgxlscjrmjgxgii:KxZfGR9sekXahj0z@aws-1-ap-northeast-1.pooler.supabase.com:5432/postgres')])
"""
