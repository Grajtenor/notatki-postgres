# Moje notatki – PostgreSQL
Flask, PostgreSQL (Cloud SQL), Cloud Run, GitHub/Cloud Build.

## Google Cloud
1. Utwórz instancję Cloud SQL PostgreSQL (np. notatki-db), bazę notatki oraz użytkownika notatki z silnym hasłem. Użyj publicznego IP bez dodawania sieci autoryzowanych, połączenie aplikacji przez integrację Cloud SQL. Wybierz ten sam region co Cloud Run, np. europe-central2. Cloud SQL jest płatny.
2. Utwórz konto usługowe notatki-app, przyznaj mu rolę Cloud SQL Client. Włącz Cloud SQL Admin API.
3. Wgraj pliki do repozytorium GitHub. W Cloud Run wybierz ciągłe wdrażanie z repozytorium, Cloud Build, Buildpacks, branch ^main$, kontekst /, entrypoint gunicorn --bind :8080 main:app. Wybierz publiczny dostęp, środowisko drugiej generacji, konto notatki-app.
4. Dodaj połączenie Cloud SQL z instancją notatki-db. Ustaw zmienne DB_HOST=/cloudsql/PROJECT_ID:europe-central2:notatki-db, DB_NAME=notatki, DB_USER=notatki, DB_PASSWORD oraz SECRET_KEY (losowy klucz, np. openssl rand -hex 32). Hasło i klucz najlepiej podać jako sekrety Secret Manager (konto aplikacji wymaga Secret Accessor dla tych sekretów). Nie zapisuj ich w GitHub.
5. Wdróż. Tabele tworzą się automatycznie przy starcie aplikacji. Przetestuj CRUD, logowanie i zmianę kodu na GitHub.

Dokumentacja: https://docs.cloud.google.com/sql/docs/postgres/connect-run
