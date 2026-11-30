# Student Placement Management

A Django application for browsing host organizations, submitting attachment
applications, and reviewing application status. Staff manage organizations,
student accounts, and application approvals through the Django admin.

## Local setup

Use Python 3.13 or newer and install the pinned dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ to browse organizations and
http://127.0.0.1:8000/admin/ to manage data. In the admin, add host organizations
and manage student accounts. Students can create their own accounts at
`/accounts/register/` or log in at `/accounts/login/`, apply to a host,
and see their own applications at
`/placements/my-applications/`. Staff update application status in the admin.

The local database starts empty. Add host organizations in the admin before
students submit applications. Registration signs students in automatically;
new accounts have no staff or admin privileges.

## Checks

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The included settings are for local development. Before public deployment,
configure a private secret key, disable debug mode, and set allowed hosts.
