# Image Pipeline and CI/CD Summary

## Project: Nada Flask Active
## Path: C:\Users\hassine\Documents\souad_project\Nada_Flask_Active_2026-12-12 KAS\Nada_Flask_Active

## Created Components

### 1. Image Pipeline Script
**File**: `generate_image_pipeline.py`

**Features**:
- Scans `static/img/photos/` and `static/img/logos/` directories
- Extracts metadata from images using PIL/Pillow:
  - Dimensions (width, height)
  - Format (JPEG, PNG, etc.)
  - File size
  - Aspect ratio
  - Dominant color (sampled from pixels)
- Updates `app.py` dictionaries:
  - `PROJECT_PHOTOS` - project illustrative photos
  - `PROJECT_LOGOS` - project official logos
- Generates `image_data.json` for template access
- Handles team photos referenced in `app.py`

**Usage**:
```bash
python generate_image_pipeline.py
```

Outputs:
- Updated `PROJECT_PHOTOS` and `PROJECT_LOGOS` in `app.py`
- `image_data.json` with all metadata
- Console output of extracted metadata

### 2. Docker Configuration
**File**: `Dockerfile`

**Configuration**:
- Python 3.13.5 slim base image
- System dependencies (build-essential, gcc)
- Python package installation via requirements.txt
- Gunicorn WSGI server configuration
- Non-root user for security
- Exposes port 5000
- Configurable workers and threads via environment variables

**Build Command**:
```bash
docker build -t nada-flask .
```

### 3. CI/CD Pipeline
**File**: `.github/workflows/ci-cd-pipeline.yml`

**Triggers**:
- Push to main/master branches
- Pull requests on main/master
- Manual dispatch

**Jobs**:
1. **Setup**: Python 3.13, pip caching
2. **Dependencies**: Install from requirements.txt
3. **Validation**: Dockerfile syntax check, flake8 linting
4. **Testing**: Import tests, basic functionality
5. **Image Pipeline**: Run `generate_image_pipeline.py` to update app.py
6. **Docker Build**: Build and tag Docker image
7. **Docker Push**: Push to Docker Hub (if credentials configured)
8. **Render Docs**: Deployment guidance

### 4. Environment Configuration
**File**: `.env.example` (already existed, verified)

**Key Variables**:
- `SECRET_KEY` - Flask secret key
- `TRUST_PROXY` - Proxy trust configuration
- `COOKIE_SECURE` - Secure cookies in production
- `DATABASE_URL` - PostgreSQL connection (Render provides this)
- `NOTIFY_EMAIL` - FormSubmit email notification
- `ADMIN_EMAIL` / `ADMIN_PASSWORD` - Admin account

## Workflow Integration

The complete pipeline integrates:

1. **Local Development**: Run `python generate_image_pipeline.py` to keep image data updated
2. **CI Pipeline**: GitHub Actions automatically:
   - Runs the image pipeline
   - Validates code quality
   - Builds Docker image
   - Prepares for deployment
3. **Production Deployment**: Docker image ready for Render, Railway, or VPS

## Render Deployment Notes

The project already has `render.yaml` configuration. The pipeline enhances this by:

1. Building a proper Docker image
2. Ensuring image data is updated before deployment
3. Providing automated testing and validation
4. Generating consistent Docker tags

**Render Deployment Steps** (already documented in README):
1. Push to GitHub (without .env, .venv, backups)
2. Create new Render Blueprint from repository
3. Initialize database: `python init_db.py --yes`
4. Update admin password on first login
5. The Dockerfile ensures consistent environment

## Image Data Structure

The pipeline generates `image_data.json` with format:

```json
{
  "project_photos": {
    "yatim": {"filename": "children.jpg", "path": "static/img/children.jpg", "width": 1200, "height": 800},
    "tamayouz": {"filename": "students.jpg", "path": "static/img/students.jpg", "width": 1200, "height": 800},
    ...
  },
  "project_logos": {
    "yatim": {"filename": "yatim.png", "path": "static/img/logos/yatim.png"},
    ...
  },
  "team_photos": {
    "team-nadia": {"filename": "team-nadia.jpg", "path": "static/img/team-nadia.jpg"},
    ...
  },
  "stats": {
    "total_photos": 4,
    "total_logos": 4,
    "total_team": 3
  }
}
```

This JSON file can be used in Jinja templates:
```html
{% include 'image_data.json' %} <!-- or load from static file -->
```