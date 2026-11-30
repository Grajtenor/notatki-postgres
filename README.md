# Moje notatki - projekt zaliczeniowy

**Przedmiot:** Przetwarzanie w chmurach obliczeniowych  
**Sekcja w składzie:** Jakub Ordon i Wiktor Chruściel  
**Data:** 29.11.2026r.

## Kryteria zaliczeniowe

| Ocena | Wymaganie | Realizacja |
| --- | --- | --- |
| 3 (dst) | Aplikacja CRUD z wdrożeniem w chmurze z użyciem potoku CI/CD | Operacje CRUD w kodzie, PostgreSQL, Cloud Run oraz pomyślne wykonanie potoku Cloud Build. |
| 3+ (dst+) | Uwzględnienie bezpieczeństwa przesyłania i przechowywania danych (HTTPS, zabezpieczenie haseł) | HTTPS/TLS, haszowanie haseł, szyfrowanie danych w Cloud SQL oraz dodatkowe zabezpieczenia aplikacji. |

Dokumentacja obejmuje wyłącznie wymagania na ocenę 3 oraz 3+. Szczegóły i zakres potwierdzenia przedstawiono poniżej.

## 1. Ocena 3 (dst) - aplikacja CRUD, chmura i CI/CD

### Cel projektu

Aplikacja webowa umożliwia rejestrację, logowanie i zarządzanie prywatnymi notatkami użytkownika.

### Technologie

| Technologia | Zastosowanie |
| --- | --- |
| Python i Flask | Backend aplikacji |
| HTML/CSS | Interfejs użytkownika |
| PostgreSQL 18 / Cloud SQL | Relacyjna baza danych |
| Google Cloud Run | Hosting aplikacji w regionie `us-east1` |
| GitHub | Repozytorium kodu źródłowego |
| Cloud Build / Buildpacks | Automatyczne budowanie i wdrażanie |
| Artifact Registry | Przechowywanie obrazów kontenerów |

### Operacje CRUD

| Operacja | Polecenie SQL | Funkcja |
| --- | --- | --- |
| Create | `INSERT` | Dodawanie notatek |
| Read | `SELECT` | Wyświetlanie własnych notatek |
| Update | `UPDATE` | Edytowanie treści notatek |
| Delete | `DELETE` | Usuwanie własnych notatek |

Wszystkie cztery operacje są zaimplementowane w pliku [`main.py`](main.py). Wdrożenie i uruchomienie strony potwierdzono zrzutami. Nie udokumentowano osobno końcowych testów wszystkich operacji CRUD.

### Architektura i potok CI/CD

```mermaid
flowchart TD
    A[GitHub] --> B[Cloud Build - Buildpacks]
    B --> C[Artifact Registry]
    C --> D[Cloud Run - Flask]
    U[Przeglądarka] -->|HTTPS| D
    D -->|Cloud SQL socket| E[Cloud SQL - PostgreSQL]
```

Plik [`cloudbuild.yaml`](cloudbuild.yaml) definiuje trzy etapy:

1. **Build** - automatyczne budowanie obrazu aplikacji za pomocą Buildpacks.
2. **Push** - przesłanie obrazu do Artifact Registry.
3. **Deploy** - wdrożenie nowej wersji aplikacji do Cloud Run.

Zmiany w repozytorium GitHub uruchamiają skonfigurowany aktywator Cloud Build. Cloud Run łączy się z PostgreSQL za pomocą gniazda `/cloudsql`.

![Pomyślne wykonanie potoku Cloud Build](docs/cloud-build.png)

*Rys. 1. Pomyślne wykonanie etapów build, push i deploy (26.11.2026).*

## 2. Ocena 3+ (dst+) - bezpieczeństwo danych

### HTTPS - bezpieczeństwo transmisji

Cloud Run udostępnia aplikację przez HTTPS z szyfrowaniem TLS. Zrzut z przeglądarki potwierdza bezpieczne połączenie oraz widoczny interfejs po zalogowaniu.

![Bezpieczne połączenie HTTPS](docs/https.png)

*Rys. 2. Działająca aplikacja i komunikat „Połączenie jest bezpieczne” (30.11.2026).*

### Haszowanie haseł

Podczas rejestracji funkcja `generate_password_hash(password)` tworzy jednokierunkowy skrót hasła, który jest zapisywany w kolumnie `password_hash`. Podczas logowania funkcja `check_password_hash` weryfikuje podane hasło względem zapisanego skrótu.

```python
generate_password_hash(password)
check_password_hash(row[1], password)
```

Hasła użytkowników nie są zapisywane w postaci jawnej. Implementację potwierdzono w kodzie, bez osobnego zrzutu rekordów bazy danych.

![Haszowanie haseł w kodzie main.py](docs/hashowanie.png)

*Rys. 3. Fragment kodu rejestracji i logowania (wiersze 35-43).*

### Szyfrowanie połączenia z PostgreSQL

W konfiguracji Cloud SQL włączono opcję „Zezwalaj tylko na połączenia SSL”. Certyfikat serwera jest zarządzany przez Google.

![Konfiguracja SSL TLS w Cloud SQL](docs/cloud-sql-tls.png)

*Rys. 4. Ustawienia SSL/TLS instancji PostgreSQL.*

### Szyfrowanie danych w spoczynku

Cloud SQL zapewnia domyślne szyfrowanie przechowywanych danych kluczami zarządzanymi przez Google. Zrzut ustawień SSL/TLS potwierdza szyfrowanie transmisji, a nie szyfrowanie dysku. Osobnego zrzutu konfiguracji szyfrowania danych w spoczynku nie dostarczono.

### Dodatkowe zabezpieczenia

- Parametryzowane zapytania SQL.
- Ograniczenie operacji do właściciela notatki.
- Token CSRF.
- Ciasteczka sesji Secure, HttpOnly i SameSite.
- Hasło bazy i klucz sesji przekazywane za pomocą zmiennych środowiskowych.

Migracja sekretów do Secret Manager oraz wymiana wcześniej ujawnionych wartości nie zostały potwierdzone.

## 3. Linki do projektu

- [Repozytorium GitHub](https://github.com/Grajtenor/notatki-postgres)
- [README](https://github.com/Grajtenor/notatki-postgres/blob/main/README.md)
- [Aplikacja Moje notatki (HTTPS)](https://notatki-postgres-git-815051553291.us-east1.run.app)

