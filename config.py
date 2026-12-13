"""Sovelluksen asetukset."""
import os
import secrets

secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
