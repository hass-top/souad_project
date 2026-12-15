"""Constantes de l'espace d'administration."""
import re

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
ICONS = ["heart", "child", "woman", "grad", "home", "users", "family", "book", "compass",
         "rise", "link", "pen", "chip", "chat", "moon", "hand", "star", "pin", "mail", "globe"]
STATUSES = ("pending", "accepted", "rejected")
REQUEST_STATUSES = ("new", "studying", "accepted", "rejected")
