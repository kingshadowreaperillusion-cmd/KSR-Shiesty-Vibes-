"""
OmniUI - Customizable AI-Powered UI System
First-login UI customization wizard

Features:
- Natural language UI customization
- Preset themes
- AI-generated UI configurations
- User preference persistence
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from uuid import uuid4

logger = logging.getLogger(__name__)

# Predefined UI Themes
UI_THEMES = {
    "default": {
        "name": "KSR Default",
        "description": "The classic Shiesty Vibes experience",
        "colors": {
            "primary": "#a855f7",
            "secondary": "#1e293b",
            "accent": "#f59e0b",
            "background": "#0f172a",
            "surface": "#1e293b",
            "text": "#f8fafc",
            "muted": "#64748b"
        },
        "layout": {
            "sidebar_position": "left",
            "ai_panel_position": "right",
            "console_position": "bottom",
            "file_tree_collapsed": False,
            "ai_panel_collapsed": False
        },
        "typography": {
            "font_family": "Inter, system-ui, sans-serif",
            "code_font": "JetBrains Mono, monospace",
            "base_size": "14px"
        },
        "effects": {
            "glassmorphism": True,
            "animations": True,
            "glow_effects": True
        }
    },
    "midnight_emperor": {
        "name": "Midnight Emperor",
        "description": "Dark and powerful, fit for royalty",
        "colors": {
            "primary": "#dc2626",
            "secondary": "#0c0a09",
            "accent": "#fbbf24",
            "background": "#030712",
            "surface": "#0c0a09",
            "text": "#fafaf9",
            "muted": "#78716c"
        },
        "layout": {
            "sidebar_position": "left",
            "ai_panel_position": "right",
            "console_position": "bottom"
        },
        "effects": {
            "glassmorphism": True,
            "animations": True,
            "glow_effects": True,
            "emperor_mode": True
        }
    },
    "cyber_neon": {
        "name": "Cyber Neon",
        "description": "Futuristic cyberpunk aesthetics",
        "colors": {
            "primary": "#06b6d4",
            "secondary": "#0f172a",
            "accent": "#f0abfc",
            "background": "#020617",
            "surface": "#0f172a",
            "text": "#e0f2fe",
            "muted": "#475569"
        },
        "effects": {
            "glassmorphism": True,
            "animations": True,
            "glow_effects": True,
            "scan_lines": True
        }
    },
    "forest_sage": {
        "name": "Forest Sage",
        "description": "Calm and focused, inspired by nature",
        "colors": {
            "primary": "#22c55e",
            "secondary": "#14532d",
            "accent": "#a3e635",
            "background": "#052e16",
            "surface": "#14532d",
            "text": "#dcfce7",
            "muted": "#4ade80"
        },
        "effects": {
            "glassmorphism": False,
            "animations": True,
            "glow_effects": False
        }
    },
    "ocean_depths": {
        "name": "Ocean Depths",
        "description": "Deep blue serenity",
        "colors": {
            "primary": "#3b82f6",
            "secondary": "#1e3a5f",
            "accent": "#38bdf8",
            "background": "#0c1929",
            "surface": "#1e3a5f",
            "text": "#e0f2fe",
            "muted": "#64748b"
        },
        "effects": {
            "glassmorphism": True,
            "animations": True,
            "glow_effects": True
        }
    },
    "minimal_light": {
        "name": "Minimal Light",
        "description": "Clean and bright for day coding",
        "colors": {
            "primary": "#6366f1",
            "secondary": "#f1f5f9",
            "accent": "#f59e0b",
            "background": "#ffffff",
            "surface": "#f8fafc",
            "text": "#0f172a",
            "muted": "#94a3b8"
        },
        "effects": {
            "glassmorphism": False,
            "animations": True,
            "glow_effects": False
        }
    }
}

# UI Component Presets
UI_COMPONENTS = {
    "ai_panel": {
        "variants": ["compact", "standard", "expanded"],
        "features": ["chat", "code_review", "orchestration", "all"]
    },
    "sidebar": {
        "variants": ["minimal", "standard", "detailed"],
        "position": ["left", "right", "hidden"]
    },
    "console": {
        "variants": ["minimal", "standard", "split"],
        "position": ["bottom", "right", "floating"]
    },
    "editor": {
        "variants": ["focused", "standard", "multi_pane"],
        "minimap": [True, False],
        "line_numbers": [True, False]
    }
}

# User UI configurations (in-memory, would be in DB)
USER_UI_CONFIGS: Dict[str, Dict] = {}


def get_available_themes() -> Dict:
    """Get all available UI themes"""
    return {
        "success": True,
        "themes": {
            name: {
                "name": theme["name"],
                "description": theme["description"],
                "preview_colors": {
                    "primary": theme["colors"]["primary"],
                    "background": theme["colors"]["background"],
                    "accent": theme["colors"]["accent"]
                }
            }
            for name, theme in UI_THEMES.items()
        }
    }


def get_theme(theme_name: str) -> Dict:
    """Get full theme configuration"""
    theme = UI_THEMES.get(theme_name)
    if not theme:
        return {"error": f"Theme not found: {theme_name}"}
    return {"success": True, "theme": theme}


def get_user_ui_config(user_id: str) -> Dict:
    """Get user's UI configuration"""
    config = USER_UI_CONFIGS.get(user_id)
    if not config:
        # Return default
        return {
            "success": True,
            "configured": False,
            "config": UI_THEMES["default"],
            "theme_name": "default"
        }
    return {
        "success": True,
        "configured": True,
        "config": config
    }


def save_user_ui_config(user_id: str, config: Dict) -> Dict:
    """Save user's UI configuration"""
    USER_UI_CONFIGS[user_id] = {
        **config,
        "user_id": user_id,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    return {"success": True, "message": "UI configuration saved"}


def apply_theme(user_id: str, theme_name: str, customizations: Optional[Dict] = None) -> Dict:
    """Apply a theme with optional customizations"""
    base_theme = UI_THEMES.get(theme_name)
    if not base_theme:
        return {"error": f"Theme not found: {theme_name}"}
    
    # Merge customizations
    final_config = {**base_theme}
    if customizations:
        if "colors" in customizations:
            final_config["colors"] = {**base_theme["colors"], **customizations["colors"]}
        if "layout" in customizations:
            final_config["layout"] = {**base_theme.get("layout", {}), **customizations["layout"]}
        if "effects" in customizations:
            final_config["effects"] = {**base_theme.get("effects", {}), **customizations["effects"]}
    
    final_config["base_theme"] = theme_name
    final_config["customized"] = bool(customizations)
    
    return save_user_ui_config(user_id, final_config)


def generate_ui_from_description(description: str) -> Dict:
    """
    Generate UI configuration from natural language description
    This would use AI in production, here we do keyword matching
    """
    description_lower = description.lower()
    
    # Detect theme preferences
    suggested_theme = "default"
    customizations = {"colors": {}, "effects": {}, "layout": {}}
    
    # Color keywords
    if any(word in description_lower for word in ["dark", "night", "midnight"]):
        suggested_theme = "midnight_emperor"
    elif any(word in description_lower for word in ["cyber", "neon", "futuristic"]):
        suggested_theme = "cyber_neon"
    elif any(word in description_lower for word in ["green", "nature", "forest", "calm"]):
        suggested_theme = "forest_sage"
    elif any(word in description_lower for word in ["blue", "ocean", "sea", "water"]):
        suggested_theme = "ocean_depths"
    elif any(word in description_lower for word in ["light", "bright", "minimal", "clean"]):
        suggested_theme = "minimal_light"
    elif any(word in description_lower for word in ["red", "emperor", "power", "royal"]):
        suggested_theme = "midnight_emperor"
    
    # Effect preferences
    if any(word in description_lower for word in ["glass", "blur", "transparent"]):
        customizations["effects"]["glassmorphism"] = True
    if any(word in description_lower for word in ["no animation", "static", "simple"]):
        customizations["effects"]["animations"] = False
    if any(word in description_lower for word in ["glow", "neon", "bright"]):
        customizations["effects"]["glow_effects"] = True
    
    # Layout preferences
    if any(word in description_lower for word in ["sidebar right", "right sidebar"]):
        customizations["layout"]["sidebar_position"] = "right"
    if any(word in description_lower for word in ["no sidebar", "hide sidebar", "minimal"]):
        customizations["layout"]["sidebar_collapsed"] = True
    if any(word in description_lower for word in ["ai left", "assistant left"]):
        customizations["layout"]["ai_panel_position"] = "left"
    
    # Specific color mentions
    color_map = {
        "purple": "#a855f7", "red": "#dc2626", "blue": "#3b82f6",
        "green": "#22c55e", "yellow": "#fbbf24", "orange": "#f59e0b",
        "pink": "#ec4899", "cyan": "#06b6d4", "teal": "#14b8a6"
    }
    for color_name, color_hex in color_map.items():
        if f"primary {color_name}" in description_lower or f"{color_name} primary" in description_lower:
            customizations["colors"]["primary"] = color_hex
        if f"accent {color_name}" in description_lower or f"{color_name} accent" in description_lower:
            customizations["colors"]["accent"] = color_hex
    
    # Clean empty customizations
    customizations = {k: v for k, v in customizations.items() if v}
    
    return {
        "success": True,
        "suggested_theme": suggested_theme,
        "customizations": customizations if customizations else None,
        "preview": {
            **UI_THEMES[suggested_theme],
            **({"colors": {**UI_THEMES[suggested_theme]["colors"], **customizations.get("colors", {})}} if customizations.get("colors") else {})
        },
        "description_understood": f"I understood you want a {suggested_theme.replace('_', ' ')} theme" + 
            (f" with custom {', '.join(customizations.keys())}" if customizations else "")
    }


def get_first_time_setup_prompts() -> Dict:
    """Get prompts for first-time UI setup wizard"""
    return {
        "success": True,
        "wizard": {
            "welcome": "Welcome to OmniUI! Let's customize your coding environment.",
            "steps": [
                {
                    "id": "theme",
                    "title": "Choose Your Vibe",
                    "description": "Select a base theme or describe your ideal look",
                    "type": "theme_select",
                    "options": list(UI_THEMES.keys()),
                    "allow_custom": True
                },
                {
                    "id": "layout",
                    "title": "Arrange Your Space",
                    "description": "Where do you want things?",
                    "type": "layout_select",
                    "options": {
                        "sidebar": ["left", "right", "hidden"],
                        "ai_panel": ["right", "left", "floating"],
                        "console": ["bottom", "right", "floating"]
                    }
                },
                {
                    "id": "features",
                    "title": "Enable Features",
                    "description": "What do you want to see?",
                    "type": "feature_toggle",
                    "options": {
                        "code_review": {"label": "Auto Code Review", "default": True},
                        "orchestration": {"label": "AI Orchestration Panel", "default": True},
                        "live_preview": {"label": "Live Preview", "default": True},
                        "minimap": {"label": "Code Minimap", "default": True}
                    }
                },
                {
                    "id": "effects",
                    "title": "Visual Effects",
                    "description": "How fancy do you want it?",
                    "type": "effect_toggle",
                    "options": {
                        "glassmorphism": {"label": "Glass Effects", "default": True},
                        "animations": {"label": "Animations", "default": True},
                        "glow_effects": {"label": "Glow Effects", "default": True}
                    }
                }
            ],
            "ai_option": {
                "enabled": True,
                "prompt": "Or just describe what you want:",
                "placeholder": "I want a dark theme with cyan accents and no animations..."
            }
        }
    }
