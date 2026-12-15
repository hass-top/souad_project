"""Constantes du module d'authentification."""
import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD = 8

# Anti force brute : 5 échecs max par IP sur 10 minutes
MAX_FAILS, WINDOW = 5, 600
