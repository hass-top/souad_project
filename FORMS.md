## Authentication Forms

These forms are defined in `app/forms/auth.py` and handle user authentication.

### LoginForm
- `email` (StringField) - Validation: DataRequired, Email
- `password` (PasswordField) - Validation: DataRequired
- `remember_me` (BooleanField)
- `submit` (SubmitField)

### RegisterForm
- `full_name` (StringField) - Validation: DataRequired, Length(min=3, max=150)
- `email` (StringField) - Validation: DataRequired, Email
- `password` (PasswordField) - Validation: DataRequired, Length(min=6)
- `confirm_password` (PasswordField) - Validation: DataRequired, EqualTo(password)
- `submit` (SubmitField)
# NADA Flask Project - Forms Documentation

This document lists all the forms in the NADA Flask application, organized by category.


## Public Forms (No authentication required)

These forms are accessible to all visitors and use a language prefix (`<lang>` = ar or fr).

### Beneficiaire Form
- Route: `/<lang>/beneficiaire`
- Template: `app/templates/beneficiaire.html`

| Field | Type | Validation |
|-------|------|------------|
| full_name | StringField (required) | minlength=3, maxlength=150 |
| phone | StringField (required) | minlength=6, maxlength=40 |
| email | StringField | maxlength=150 (optional) |
| city | StringField | maxlength=100 (optional) |
| address | StringField | maxlength=300 (optional) |
| target_group_id | SelectField (required) | Select from target groups |
| need_type | SelectField (required) | Select from services or "other" |
| need_other | StringField | maxlength=200 (optional) |
| description | TextAreaField (required) | minlength=10, maxlength=4000 |
| family_size | NumberField | min=1, max=50 (optional) |
| children_ages | StringField | maxlength=200 (optional) |
| consent | CheckBoxField (required) | Must be checked |
| **Submit**: "Envoyer" (Send) |

## Admin Forms (admin role)

### User Form
- Route: `/admin/users/new` or `/admin/users/<int:uid>/role`
- Template: `app/templates/admin/user_form.html`

| Field | Type | Validation |
|-------|------|------------|
| full_name | StringField (required) | maxlength=150 |
| email | StringField (required) | Email validation, maxlength=150 |
| phone | StringField | maxlength=40 (optional) |
| city | StringField | maxlength=100 (optional) |
| role | SelectField (required) | "user" or "admin" |
| lang | SelectField (required) | "ar" or "fr" |
| password | StringField (required) | minlength=8 |
| **Submit**: "Créer" (Create) |

### Project Form
- Route: `/admin/projects/new` or `/admin/projects/<int:pid>/edit`
- Template: `app/templates/admin/project_form.html`

| Field | Type | Validation |
|-------|------|------------|
| slug | StringField (required) | pattern: `[a-z0-9]+(-[a-z0-9]+)*`, maxlength=80 |

## Form Field Naming Conventions

### Common Field Labels (translated via `t()`):
- `f_name`: Full name
- `f_email`: Email
- `f_phone`: Phone
- `f_city`: City
- `f_address`: Address
- `f_group`: Target group
- `f_need_type`: Need type
- `f_description`: Description
- `f_consent`: Consent checkbox
- `f_send`: Submit button label
- `nav_register`: Register navigation link

## Language Support

All public forms support bilingual content:
- `ar` = Arabic (right-to-left direction where applicable)
- `fr` = French

Language selection is available through:
- User session preferences
- Language switcher in the header
- Form defaults based on user settings

## Form Security

- Custom CSRF protection: every POST must include the hidden `csrf_token` rendered by `csrf_token()` (session-based, see `app/blueprints/auth/security.py`).
- Invalid/missing token: the user is redirected back with a flash message (no raw 400), and an external `Referer` is ignored to avoid open redirects.
- Server-side validation lives in the view functions (`EMAIL_RE`, length limits, numeric bounds, consent) — `required`/`maxlength` in HTML are only a convenience.
- Admin forms additionally require the `admin` role (`app/blueprints/admin/guard.py`).
- Notification e-mails are sent through FormSubmit (`app/services/email.py`) when `NOTIFY_EMAIL` is configured.

## Tests and notification check

```bash
# Tests (dedicated PostgreSQL database, name must contain "test")
TEST_DATABASE_URL=postgresql://user:pass@localhost:5432/nada_test python -m pytest tests/ -v

# Real e-mail check (FormSubmit)
python scripts/test_email.py souadkassem605@gmail.com
```

FormSubmit requires a one-time activation: the first call answers
`This form needs Activation...` and sends an "Activate Form" link to the inbox.
Click it once; the next call must answer `"success":"true"`.

---

*Document generated from codebase analysis on 2026-12-15*

## Template Files Summary

| Template Path | Form(s) | Description |
|--------------|---------|-------------|
| `app/templates/auth/login.html` | LoginForm | User login |
| `app/templates/auth/register.html` | RegisterForm | User registration |
| `app/templates/beneficiaire.html` | Beneficiaire Form | Beneficiary requests |
| `app/templates/join.html` | Join Form | Volunteer/membership |
| `app/templates/contact.html` | Contact Form | General contact |
| `app/templates/admin/user_form.html` | User Form | Create/edit users |
| `app/templates/admin/project_form.html` | Project Form | Create/edit projects |
| `app/templates/auth/settings.html` | Settings Form | User account settings |
| `app/templates/admin/messages.html` | Message Reply Form | Admin messages |
- `auth_have_account`: "Have account?" link text

### Common Validations:
- `f_required`: Required field error message
- `auth_pwd_short`: Password too short error
- `auth_pwd_mismatch`: Passwords don't match error
- `auth_email_taken`: Email already registered error
| title_ar | StringField (required) | maxlength=200 |
| title_fr | StringField (required) | maxlength=200 |
| description_ar | TextAreaField (required) | rows=6 |
| description_fr | TextAreaField (required) | rows=6 |
| icon | SelectField | From available icons |
| color | ColorField | Default: `#1f9d55` |
| position | NumberField | Default: 0 |
| is_active | CheckBox | Default: checked |
| **Submit**: "Enregistrer" (Save) |

### Settings Form
- Route: `/auth/account/settings`
- Template: `app/templates/auth/settings.html`

| Action | Description |
|--------|-------------|
| profile | Update profile (name, phone, city, language) |
| password | Change password (current + new password) |
| delete | Delete account (with confirmation) |
| **Submit**: Varies by action |

### Message Reply Form
- Route: `/admin/messages/<int:mid>/reply`
- Template: `app/templates/admin/messages.html`

| Field | Type |
|-------|------|
| reply | Textarea (required) |

### Request Status/Notes Form
- Routes:
  - `/admin/requests/<int:rid>/status`
  - `/admin/requests/<int:rid>/notes`
  - `/admin/volunteers/<int:vid>/status`
- Template: Various admin templates

| Field | Type |
|-------|------|
| status | SelectField (from predefined statuses) |
| admin_notes | Textarea (optional) |

### Join Form
- Route: `/<lang>/join`
- Template: `app/templates/join.html`

| Field | Type | Validation |
|-------|------|------------|
| request_type | RadioSelect (required) | "volunteer" or "member" |
| full_name | StringField (required) | minlength=3, maxlength=150 |
| phone | StringField (required) | minlength=6, maxlength=40 |
| email | StringField | maxlength=150 (optional) |
| city | StringField | maxlength=100 (optional) |
| profession | StringField | maxlength=120 (optional) |
| availability | StringField | maxlength=150 (optional) |
| project_id | SelectField | Select from active projects (optional) |
| skills | TextAreaField | maxlength=2000 (optional) |
| motivation | TextAreaField | maxlength=4000 (optional) |
| **Submit**: "Envoyer" (Send) |

### Contact Form
- Route: `/<lang>/contact`
- Template: `app/templates/contact.html`

| Field | Type | Validation |
|-------|------|------------|
| full_name | StringField (required) | maxlength=150 |
| email | StringField (required) | Email validation, maxlength=150 |
| phone | StringField | maxlength=40 (optional) |
| subject | StringField | maxlength=200 (optional) |
| message | TextAreaField (required) | minlength=5 |
| **Submit**: "Envoyer" (Send) |

### Track Form
- Route: `/<lang>/suivi`
- Template: `app/templates/track.html`
- Description: Track a request by reference code
- Input: Reference text input
- Output: Displays request details (beneficiary or volunteer)