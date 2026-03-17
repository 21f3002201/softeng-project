from dotenv import dotenv_values

config = dotenv_values(".env")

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
