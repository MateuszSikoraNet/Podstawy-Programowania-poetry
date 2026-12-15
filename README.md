# Podstawy Programowania - zarządzanie zależnościami w Poetry

Ćwiczenia dotyczące zarządzania zależnościami w [Poetry](https://python-poetry.org/) (plik `pyproject.toml`, ograniczenia wersji, plik `poetry.lock`) z przedmiotu Podstawy Programowania.

## Jak utworzyć własne repozytorium (fork)

Zanim rozpoczniesz rozwiązywanie zadania, musisz utworzyć własną kopię tego projektu na swoim koncie GitHub. Tym razem robisz to przez **fork**. Aby to zrobić, postępuj zgodnie z poniższymi krokami:

1. Upewnij się, że jesteś zalogowany na swoje konto GitHub.
2. Na stronie głównej tego repozytorium (w prawym górnym rogu) znajdź i kliknij przycisk **"Fork"**.
3. W formularzu tworzenia forka:
   * **Owner:** Wybierz swoje konto studenta.
   * **Repository name:** Nazwij swoje repozytorium zgodnie z następującym szablonem `grupa-nralbumu-Nazwisko-Imie-poetry` (np. `INF-1-12-26-27Z-12345-Sikora-Mateusz-poetry`).
   * **Copy the `main` branch only:** zostaw zaznaczone.
4. Kliknij przycisk **"Create fork"**.
5. GitHub utworzy na Twoim koncie kopię repozytorium **razem z historią commitów** i powiązaniem z oryginałem (pod nazwą zobaczysz `forked from ...`). Fork publicznego repozytorium jest publiczny.
6. W swoim forku wejdź w zakładkę **Actions** i kliknij **"I understand my workflows, go ahead and enable them"**. GitHub domyślnie wyłącza workflowy w forkach, a bez tego CI nie ruszy.
7. Otwórz terminal, sklonuj **swój fork** na dysk (`git clone <link-do-twojego-forka>`) i przejdź do instrukcji poniżej.

## Jaki jest cel

Program `src/main.py` korzysta z **11 bibliotek zewnętrznych** (`requests`, `pydantic`, `numpy`,
`pandas`, `rich`, `click`, `PyYAML`, `Jinja2`, `python-dateutil`, `tabulate`, `colorama`).
Twoim zadaniem jest dodać je do projektu poleceniem **`poetry add`**. Każda z nich ma być
opisana **innym ograniczeniem wersji**. Poetry zapisze je w sekcji `[tool.poetry.dependencies]`
pliku `pyproject.toml`, a dokładne wersje w pliku **`poetry.lock`**. Oba pliki wysyłasz do repozytorium.

Testy w `tests/test_pyproject.py` opisują, jak plik ma wyglądać. To one są specyfikacją.

Metoda pracy (TDD - Test Driven Development):

1. Otwierasz `pyproject.toml` i czytasz opis zadania w komentarzach nad sekcją `[tool.poetry.dependencies]`. Każdy punkt mówi, **którego operatora** użyć i **w jaką wersję** mniej więcej celować (linie `hint:`).
2. Dla każdego punktu wykonujesz jedno polecenie `poetry add "pakiet@ograniczenie"`.
3. Uruchamiasz testy i sprawdzasz, czy są zielone.
4. Powtarzasz, aż wszystkie testy przechodzą.

Sekcji `[tool.poetry.dependencies]` **nie edytujesz ręcznie**. Robi to za Ciebie `poetry add`.

Potrzebujesz **Pythona 3.12, 3.13 lub 3.14** (na wszystkich trzech działa CI) oraz **Poetry 2.x**.

## Struktura repozytorium

| Plik | Co zawiera |
|---|---|
| `pyproject.toml` | konfiguracja projektu z opisem 11 punktów i podpowiedziami; `poetry add` zapisuje w nim **Twoje rozwiązanie** (sekcja `[tool.poetry.dependencies]`) |
| `poetry.lock` | dokładne wersje wszystkich pakietów (także zależności zależności); **tworzy go i aktualizuje `poetry add`** |
| `src/main.py` | program, który używa wszystkich 11 bibliotek |
| `tests/test_pyproject.py` | testy sprawdzające Twój `pyproject.toml` |
| `.github/workflows/poetry.yml` | CI uruchamiające testy, `poetry install` i program |

Pozostałych sekcji `pyproject.toml` **nie zmieniaj**:

* `[project]` - nazwa, wersja i `requires-python = ">=3.12,<3.15"`. Poetry rozwiązuje zależności dla **wszystkich** tych wersji Pythona naraz, więc wybrana wersja pakietu musi działać na 3.12, 3.13 i 3.14.
* `[tool.poetry]` z `package-mode = false` - mówi Poetry, że to nie jest biblioteka do publikowania, tylko projekt, któremu zarządzamy zależnościami.
* `[tool.poetry.group.dev.dependencies]` - osobna **grupa** narzędzi potrzebnych tylko programiście (`pytest`, `packaging`). Nie wlicza się do 11 pakietów.

## Ograniczenia wersji w Poetry

Pakiet dodajesz poleceniem `poetry add "pakiet@ograniczenie"`. Poetry rozumie operatory z PEP 440
i dodaje kilka własnych (`*`, `^`, `~`, wersja bez operatora).

| Polecenie | Wpis w `pyproject.toml` | Znaczenie | Odpowiednik w pip (PEP 440) |
|---|---|---|---|
| `poetry add "flask=*"` | `flask = "*"` | dowolna wersja | `flask` |
| `poetry add "django@5.1.4"` | `django = "5.1.4"` | dokładnie ta wersja (wersja bez operatora oznacza `==`) | `django==5.1.4` |
| `poetry add "scipy@!=1.14.0"` | `scipy = "!=1.14.0"` | każda wersja oprócz tej | `scipy!=1.14.0` |
| `poetry add "matplotlib@<=3.9.2"` | `matplotlib = "<=3.9.2"` | ta wersja lub starsza | `matplotlib<=3.9.2` |
| `poetry add "httpx@>=0.27"` | `httpx = ">=0.27"` | ta wersja lub nowsza | `httpx>=0.27` |
| `poetry add "pytest@<9"` | `pytest = "<9"` | starsza niż ta wersja | `pytest<9` |
| `poetry add "urllib3@>2.0"` | `urllib3 = ">2.0"` | nowsza niż ta wersja | `urllib3>2.0` |
| `poetry add "fastapi@^0.115"` | `fastapi = "^0.115"` | caret: nie zmienia się pierwsza niezerowa liczba (`^5.1` to `>=5.1,<6.0`, `^0.4.2` to `>=0.4.2,<0.5.0`) | `fastapi>=0.115,<0.116` |
| `poetry add "Django@~5.1"` | `django = "~5.1"` | tilde: tylko poprawki, nie zmienia się `X.Y` (`~5.1` to `>=5.1,<5.2`) | `Django>=5.1,<5.2` |
| `poetry add "boto3@1.35.*"` | `boto3 = "1.35.*"` | dowolna wersja zaczynająca się od `1.35.` | `boto3==1.35.*` |
| `poetry add "certifi@>=2024,<2026"` | `certifi = ">=2024,<2026"` | łączenie kilku warunków przecinkiem (wszystkie muszą być spełnione) | `certifi>=2024,<2026` |

> Przykłady w tabeli celowo używają innych pakietów. Wersje w swoim rozwiązaniu dobierz sam według
> podpowiedzi z `pyproject.toml`.

Na co uważać:

* **Zawsze bierz argument w cudzysłów.** Bez niego powłoka potraktuje `<` i `>` jako przekierowanie, a `*` i `^` jako znaki specjalne.
* **Dowolną wersję zapisz jako `"pakiet=*"`, nie `"pakiet@*"`.** Przy `@*` Poetry uzna `*` za ścieżkę do katalogu i zgłosi błąd `Path ... does not exist`.
* **`poetry add pakiet` bez ograniczenia** dopisze `^` z najnowszą wersją. W tym zadaniu każdy pakiet ma mieć konkretny operator, więc zawsze go podawaj.
* **Pomyłkę poprawisz, wywołując `poetry add` jeszcze raz** z nowym ograniczeniem (Poetry nadpisze wpis). Pakiet usuniesz poleceniem `poetry remove pakiet`.
* Poetry zapisuje nazwy małymi literami (`pyyaml`, `jinja2`). To normalne, testy na to pozwalają.
* Jeśli `poetry add` zgłosi błąd (np. `Could not find a matching version` albo `version solving failed`), **nic nie zostanie zapisane**. Wybrana wersja nie istnieje albo nie da się jej pogodzić z `requires-python` lub z innymi pakietami. Popraw ją według podpowiedzi i spróbuj ponownie.

Dostępne wersje pakietu sprawdzisz poleceniem:

```bash
pip index versions pandas
```

albo na stronie `https://pypi.org/project/<pakiet>/#history`.

Dokumentacja:

* https://python-poetry.org/docs/basic-usage/
* https://python-poetry.org/docs/dependency-specification/
* https://python-poetry.org/docs/managing-dependencies/

## Przygotowanie środowiska

Wszystkie komendy uruchamiaj **z głównego katalogu repozytorium**.

Zainstaluj Poetry (jednorazowo, globalnie dla użytkownika) zgodnie z instrukcją w dokumentacji.

Sprawdź instalację:

```bash
poetry --version                 # powinno pokazać Poetry (version 2.x)
```

**Nie tworzysz** ręcznie `venv`. Poetry samo zakłada wirtualne środowisko projektu i instaluje do niego
pakiety ze wszystkich grup (na start są to `pytest` i `packaging` z grupy `dev`):

```bash
poetry install
```

Polecenia uruchamiasz w tym środowisku przez `poetry run ...` (np. `poetry run pytest`).
Ścieżkę do środowiska pokaże `poetry env info --path` (przydaje się do wskazania interpretera w IDE).

## Jak uruchomić testy

### Wszystkie testy naraz

```bash
poetry run pytest -v tests
```

### Pojedynczy test

```bash
poetry run pytest -v tests/test_pyproject.py::test_01_requests_any_version
poetry run pytest -v tests/test_pyproject.py::test_11_colorama_bounds
```

### Testy pasujące do nazwy

```bash
poetry run pytest -v tests -k colorama
```

Flaga `-v` (verbose) wypisuje nazwy testów. Bez niej zobaczysz tylko kropki.
Na końcu zawsze pojawi się podsumowanie:

```
25 passed in 0.05s
```

Jeśli test nie przechodzi, przeczytaj komunikat. Mówi, czego brakuje, np.:

```
AssertionError: Package 'requests' is missing from [tool.poetry.dependencies] - add it.
```

## Jak sprawdzić, czy wszystko naprawdę działa

Testy sprawdzają tylko **składnię i operatory**. Każde `poetry add` od razu rozwiązuje zależności,
aktualizuje `poetry.lock` i instaluje pakiet, więc na koniec wystarczy sprawdzić spójność i uruchomić program:

```bash
poetry check --lock              # sprawdza, czy pyproject.toml jest poprawny i zgodny z poetry.lock
poetry install                   # instaluje dokładnie to, co jest w poetry.lock (np. po sklonowaniu repo)
poetry run python src/main.py --name Jan
```

Przydatne polecenia do podglądu:

```bash
poetry show                      # zainstalowane pakiety i ich wersje
poetry show --tree               # drzewo zależności (co wciąga np. pandas)
poetry show --outdated           # które pakiety mają nowsze wersje
```

### Po co `poetry.lock`?

`pyproject.toml` mówi, **jakie wersje są dopuszczalne** (np. `click = "<9"`).
`poetry.lock` zapisuje, **które dokładnie wersje zostały wybrane** - dla Twoich 11 pakietów i dla wszystkich
ich zależności (np. `numpy` wciągane przez `pandas`, `markupsafe` przez `Jinja2`), razem z sumami kontrolnymi plików.
Dzięki temu `poetry install` na każdym komputerze i w CI instaluje **identyczny zestaw** pakietów.
Plik `poetry.lock` **commitujesz razem z `pyproject.toml`**. Jeśli zacommitujesz tylko jeden z nich,
CI zgłosi, że plik blokady nie zgadza się z `pyproject.toml`.

## Tryb pracy krok po kroku

1. Zainstaluj środowisko: `poetry install`.
2. Uruchom testy: `poetry run pytest -v tests`. Prawie wszystkie będą czerwone. To normalne.
3. Wybierz punkt (np. `# 1. requests`), przeczytaj komentarz i dodaj pakiet (np. `poetry add "requests=*"`).
4. Uruchom testy tego punktu (np. `poetry run pytest -v tests -k requests`).
5. Gdy są zielone, zrzuć pracę do Gita i wyślij na GitHub
   (np. `git add pyproject.toml poetry.lock && git commit -m "Dodano requests z dowolną wersją" && git push`).
   Rób tak po **każdym** zielonym punkcie.
   Lepiej wiele małych commitów niż jeden duży.
6. Powtarzaj dla kolejnych punktów, aż do `# 11. colorama`.
7. Na koniec puść całość testów (`poetry run pytest -v tests`), sprawdź `poetry check --lock` i uruchom program.

## CI

Każdy push odpala automatycznie workflow GitHub Actions
(`.github/workflows/poetry.yml`) osobno dla Pythona 3.12, 3.13 i 3.14 (kontenery `python:3.X-slim`). Składa się z dwóch kroków:

1. **Poetry version constraints** - uruchamia testy `pytest -v tests`.
2. **poetry install + run** - instaluje Poetry, sprawdza `poetry check --lock` (czy `poetry.lock` istnieje
   i zgadza się z `pyproject.toml`), instaluje biblioteki poleceniem `poetry install --only main`
   (bez grupy `dev`) i uruchamia `src/main.py`.
   Startuje tylko wtedy, gdy testy z kroku 1 przeszły na wszystkich wersjach Pythona.

Czerwone CI w trakcie pracy to normalny etap TDD, a nie błąd. Zadanie jest skończone,
gdy **oba kroki są zielone na wszystkich trzech wersjach Pythona**.
