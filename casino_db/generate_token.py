from pathlib import Path
import secrets
p=Path(__file__).resolve().with_name('access_token.txt')
p.write_text(secrets.token_urlsafe(32),encoding='utf-8')
print('Token generado en',p)
