# NADA Flask Project - URL Routes Documentation

This document lists all the available URL routes in the NADA Flask application, organized by category.

## 🌐 Public Routes (No authentication required)

These routes are accessible to all visitors and use a language prefix (`<lang>`) which can be `ar` (Arabic) or `fr` (French).

| Route | Endpoint | Description |
|-------|----------|-------------|
| `/` | `home` | Root redirect (redirects to `/<lang>/`) |
| `/<lang>/` | `home` | Home page with language selection |
| `/<lang>/about` | `about` | About page of the association |
| `/<lang>/projects` | `projects` | List of active projects |
| `/<lang>/projects/<slug>` | `project_detail` | Detailed project view (requires slug) |
| `/<lang>/activities` | `activities` | Activities page |
| `/<lang>/contact` | `contact` | Contact form (GET & POST) |
| `/<lang>/beneficiaire` | `beneficiaire` | Beneficiary request form (GET & POST) |
| `/<lang>/join` | `join` | Volunteer/ membership form (GET & POST) |
| `/<lang>/suivi` | `track` | Track request status by reference |

## 🔐 Authentication Routes

These routes handle user authentication and account management.

| Route | Endpoint | Description |
|-------|----------|-------------|
| `/auth/register` | `auth.register` | User registration (GET & POST) |
| `/auth/login` | `auth.login` | User login (GET & POST) |
| `/auth/logout` | `auth.logout` | User logout |
| `/auth/account` | `auth.account` | User account page (Login required) |
| `/auth/account/settings` | `auth.settings` | User settings (Login required) |
| `/auth/account/applications/<int:vid>/cancel` | `auth.cancel_application` | Cancel volunteer application (Login required) |

## 🛠️ Admin Routes (Admin only)

These routes are restricted to users with the `admin` role and are prefixed with `/admin`.

| Route | Endpoint | Description |
|-------|----------|-------------|
| `/admin/dashboard` | `admin.dashboard` | Admin dashboard with statistics |
| `/admin/users` | `admin.users` | List users with search functionality |
| `/admin/users/new` | `admin.user_new` | Create new user (GET & POST) |
| `/admin/users/<int:uid>/role` | `admin.user_role` | Change user role (POST) |
| `/admin/users/<int:uid>/toggle` | `admin.user_toggle` | Toggle user active status (POST) |
| `/admin/users/<int:uid>/delete` | `admin.user_delete` | Delete user (POST) |
| `/admin/projects` | `admin.projects` | List projects with application counts |
| `/admin/projects/new` | (implicit) | Create new project (GET & POST) |
| `/admin/projects/<int:pid>/edit` | (implicit) | Edit project (GET & POST) |
| `/admin/projects/<int:pid>/toggle` | `admin.project_toggle` | Toggle project active status (POST) |
| `/admin/projects/<int:pid>/delete` | `admin.project_delete` | Delete project (POST) |
| `/admin/requests` | `admin.requests_list` | List beneficiary requests |
| `/admin/requests/<int:rid>` | `admin.request_detail` | View request detail |
| `/admin/requests/<int:rid>/status` | `admin.request_status` | Update request status (POST) |
| `/admin/requests/<int:rid>/notes` | `admin.request_notes` | Add admin notes (POST) |
| `/admin/requests/<int:rid>/delete` | `admin.request_delete` | Delete request (POST) |
| `/admin/messages` | `admin.messages` | List contact messages |
| `/admin/messages/<int:mid>/read` | `admin.message_read` | Mark message as read (POST) |
| `/admin/messages/<int:mid>/reply` | `admin.message_reply` | Reply to message (POST) |
| `/admin/messages/<int:mid>/delete` | `admin.message_delete` | Delete message (POST) |
| `/admin/volunteers` | `admin.volunteers` | List volunteers with status filter |
| `/admin/volunteers/<int:vid>/status` | `admin.volunteer_status` | Update volunteer status (POST) |
| `/admin/volunteers/<int:vid>/delete` | `admin.volunteer_delete` | Delete volunteer (POST) |

## 📝 URL Pattern Notes

- `<lang>`: Language prefix, either `ar` (Arabic) or `fr` (French)
- `<slug>`: Project slug (URL-friendly identifier)
- `<int:pid>`: Project ID (integer)
- `<int:uid>`: User ID (integer)
- `<int:vid>`: Volunteer/Request ID (integer)
- `<int:mid>`: Message ID (integer)

## 🔄 Root Redirect

The root URL `/` redirects to `/<lang>/` where `<lang>` is the user's session language or defaults to `ar`.

## 🌍 Language Support

All public routes support bilingual content:
- `ar` = Arabic
- `fr` = French

The language can be set via the language switcher in the header or through user session preferences.

---

*Generated from codebase analysis*