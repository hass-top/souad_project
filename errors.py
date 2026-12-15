"""Error handlers for the NADA Flask application."""
from flask import render_template


def register_error_handlers(app):
    """Register error handlers for the Flask application."""
    
    @app.errorhandler(403)
    def forbidden(error):
        """Handle 403 Forbidden errors."""
        return render_template('errors/403.html', title='Forbidden'), 403
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found errors."""
        # Set language based on Accept-Language header or default
        from translations import LANGS
        lang = 'ar'  # default
        return render_template('errors/404.html', title='Page Not Found', lang=lang), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server Error."""
        return render_template('errors/500.html', title='Server Error'), 500
    
    @app.errorhandler(429)
    def too_many_requests(error):
        """Handle 429 Too Many Requests errors."""
        return render_template('errors/429.html', title='Too Many Requests'), 429