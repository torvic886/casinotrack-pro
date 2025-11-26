import sys
sys.path.insert(0, '/app')

from app.core.security import get_usuario_from_token

# Pega aquí tu token
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c3VhcmlvX2lkIjoxLCJ1c2VybmFtZSI6ImFkbWluIiwicm9sIjoiYWRtaW4iLCJleHAiOjE3NjQ0NTQzODAsInR5cGUiOiJhY2Nlc3MifQ.OVpsn1OPBM5G40NVFMYB-gx3GUaRGYtDplO0grcJ_Vk"  # ← Pega el access_token que obtuviste del login

resultado = get_usuario_from_token(token)
print("Resultado:", resultado)