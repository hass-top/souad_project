"""Error handlers for the NADA Flask application."""
from flask import render_template, g
from app.translations import LANGS


def register_error_handlers(app):
    """Register error handlers for the Flask application."""

    @app.errorhandler(403)
    def forbidden(error):
        """Handle 403 Forbidden errors."""
        lang = g.get("lang", "ar")
        return render_template("404.html", code=403, lang=lang), 403

    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found errors."""
        lang = g.get("lang", "ar")
        return render_template("404.html", lang=lang), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server Error."""
        lang = g.get("lang", "ar")
        return render_template("404.html", title="Server Error", lang=lang), 500

    @app.errorhandler(429)
    def too_many_requests(error):
        """Handle 429 Too Many Requests errors."""
        lang = g.get("lang", "ar")
        return render_template("404.html", code=429, lang=lang), 429