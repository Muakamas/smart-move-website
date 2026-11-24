"""Images de partage (Open Graph) : une par thème et par langue, 1200×630.

Le thème d'une page détermine le visuel qui accompagne un lien partagé sur
Facebook, WhatsApp, LinkedIn… Les images sont générées par la commande
`generate_share_images` à partir des textes du site (à relancer après une
modification des titres concernés).
"""

# Page -> thème. Les pages sans thème propre utilisent le visuel général.
SHARE_THEMES = {
    "fleet": "fleet", "marketplace": "marketplace", "services": "services", "drivers": "drivers",
    "owners": "owners", "business": "business", "careers": "careers", "app": "app",
}

# Thème -> (clé du sur-titre, clés du titre, couleur d'accent)
THEMES = {
    "default": ("home.hero.eyebrow", ["home.hero.title_a", "home.hero.title_b", "home.hero.title_c", "home.hero.title_d"], "blue"),
    "fleet": ("fleet.hero.eyebrow", ["fleet.hero.title"], "blue"),
    "marketplace": ("market.hero.eyebrow", ["market.hero.title"], "green"),
    "services": ("services.hero.eyebrow", ["services.hero.title"], "blue"),
    "drivers": ("drivers.hero.eyebrow", ["drivers.hero.title"], "green"),
    "owners": ("owners.hero.eyebrow", ["owners.hero.title"], "blue"),
    "business": ("business.hero.eyebrow", ["business.hero.title"], "blue"),
    "careers": ("careers.hero.eyebrow", ["careers.hero.title"], "green"),
    "app": ("app.hero.eyebrow", ["cta.app.title"], "blue"),
}


def theme_for(route):
    return SHARE_THEMES.get(route, "default")
