# 7-Day Roadmap: Master Building a Python API Test Framework From Scratch

**Goal:** By Day 7, if someone says "automate API tests in Python," you build this framework's structure from memory — no reference, no copy-paste — and explain every design choice.

**Rule for every day:** Don't copy from the existing repo. Write it in a *new, empty folder*. Only look at the old repo *after* you've tried, to compare. Struggling first is what makes it stick.

---

## Day 1 — `utils/api_client.py` (the HTTP layer)

**Concept to master:** Why tests should never call `requests.get()` directly — the Facade pattern.

**Build:**
1. New folder `myframework/`, virtualenv, `pip install requests`.
2. Create `utils/api_client.py`. Build an `APIClient` class with:
   - `__init__(self, base_url)` — store a `requests.Session()`, set a default header, set a timeout.
   - `get`, `post`, `put`, `delete` methods — each builds the full URL and delegates to one private `_handle_request`.
   - `_handle_request` — wraps `self.session.request(...)` in try/except for `Timeout`, `ConnectionError`, `RequestException`.
3. Test it manually in a Python shell against `https://jsonplaceholder.typicode.com`:
   ```python
   client = APIClient("https://jsonplaceholder.typicode.com")
   r = client.get("/users/1")
   print(r.status_code, r.json())
   ```

**Ask yourself (don't skip this):**
- Why one `_handle_request` instead of try/except in all four methods?
- Why a `Session` instead of calling `requests.get` fresh each time?
- What's the difference in failure behavior between `Timeout` and `ConnectionError` — why log them differently?

**Done when:** You can write this class with an empty file in front of you, no notes, in under 10 minutes.

---

## Day 2 — `utils/logger.py` (observability)

**Concept to master:** Why `print()` is a dead end for real projects.

**Build:**
1. Write `get_logger(name)` that:
   - Creates a `reports/` dir if missing.
   - Creates a timestamped log filename.
   - Configures a `logging.Logger` with **two handlers**: file handler at `DEBUG`, console handler at `INFO`.
   - Uses a shared `Formatter` with timestamp, level, logger name, message.
   - **Critically:** guards with `if not logger.handlers:` so calling `get_logger()` twice doesn't duplicate output.
2. Wire it into yesterday's `APIClient` — log every request (method, URL, params) at INFO, and response body at DEBUG.
3. Run a few requests, open the log file, confirm DEBUG-level detail is in the file but not flooding your console.

**Ask yourself:**
- What breaks if you remove the `if not logger.handlers:` guard and call `get_logger("api_client")` from three different test files?
- Why file=DEBUG, console=INFO, and not the reverse?

**Done when:** You can explain what "handler," "formatter," and "level" each do, and rebuild the function unaided.

---

## Day 3 — `utils/data_loader.py` + `data/test_data.json` (externalized data)

**Concept to master:** Data-driven testing — test logic shouldn't change when test data changes.

**Build:**
1. Create `data/test_data.json` with a nested structure: valid/invalid IDs, a valid payload, a couple of deliberately broken payloads (empty title, missing field), and a performance threshold.
2. Create `utils/data_loader.py`:
   - `load_test_data()` — resolve the path relative to the *project root* (not relative to cwd — this trips people up), open, `json.load`.
   - Load it once at module level into a `TEST_DATA` constant.
3. Import `TEST_DATA` somewhere and print a nested value to confirm it works regardless of what directory you run Python from.

**Ask yourself:**
- Why compute the path with `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` instead of a relative string like `"data/test_data.json"`?
- What would you change if test data needed to be different per test *run* instead of static for the whole suite?

**Done when:** You can explain why this file makes the framework usable by a non-coder who just edits JSON.

---

## Day 4 — `conftest.py` (fixtures / dependency injection) + `pytest.ini`

**Concept to master:** pytest fixtures as dependency injection; test-runner configuration.

**Build:**
1. `pip install pytest pytest-html`.
2. Create `conftest.py` at project root:
   - `BASE_URL` constant.
   - `api_client` fixture, `scope="session"`, returns an `APIClient`.
   - `test_data` fixture, `scope="session"`, returns your `TEST_DATA`.
   - A `pytest_configure` hook that sets `config._metadata` for the HTML report header.
3. Create `pytest.ini`:
   - `testpaths`, `python_files`, `python_classes`, `python_functions`.
   - `addopts` to auto-generate a self-contained HTML report.
   - `log_file` settings matching your logger's format.
4. Write one throwaway test that just uses the `api_client` fixture and asserts `response.status_code == 200`, run `pytest`, confirm the HTML report appears in `reports/`.

**Ask yourself:**
- Why `scope="session"` instead of the default (function scope)?
- What's the difference between a fixture in `conftest.py` vs. importing a function directly into each test file? Why does pytest's approach win here?

**Done when:** You can set up `conftest.py` + `pytest.ini` from a blank project and get a working HTML report on the first try.

---

## Day 5 — Positive test suites: `test_users.py`, `test_posts.py`

**Concept to master:** Layered assertions — one concept per test, not one giant test per endpoint.

**Build:**
1. `tests/test_users.py` — write a `TestGetUsers` class. For each of these, write a **separate** test method:
   - status code == 200
   - response is a list
   - list is not empty
   - first item has required fields (`id`, `email`, `name`, `username`)
   - single-user lookup returns correct id
   - email field contains `@`
   - unknown id returns 404
   - response time under a threshold
2. `tests/test_posts.py` — write a `TestCreatePost` class covering: status code, response has `id`, response echoes the payload back, response time, and 2–3 "edge" payloads (empty title, missing field) — **run them against the real API first** and let the actual status code teach you what JSONPlaceholder does, rather than assuming.
3. Run the full suite, read the HTML report.

**Ask yourself:**
- Why is "assert 200 OK" alone almost meaningless as a test?
- Why split "is a list" and "is not empty" into two tests instead of one `assert isinstance(body, list) and len(body) > 0`?

**Done when:** You can write ~8-10 well-named, single-concept tests for a new endpoint you've never tested before, in well under 20 minutes.

---

## Day 6 — Negative/edge-case suite: `test_negative.py`

**Concept to master:** Testing what happens when things go wrong, grouped separately from happy-path tests.

**Build:**
1. `tests/test_negative.py`, `TestNegativeCases` class, organized with comment headers into sections:
   - Invalid IDs (missing, string instead of int, negative)
   - Invalid endpoints (nonexistent, deeply nested garbage paths)
   - Empty/malformed response handling
   - Hostile POST payloads (null field, wrong type, oversized string, an XSS-style string) — assert on *actual* observed behavior
   - DELETE on a nonexistent resource
   - Confirm error responses are still valid JSON
2. Run everything, confirm nothing throws an unhandled exception — every case should hit a real, intentional assertion.

**Ask yourself:**
- Why keep negative tests in a separate file instead of mixed into `test_users.py`/`test_posts.py`?
- Why does "assert response is valid JSON, even on error" matter as its own explicit test?

**Done when:** Given any new API, you can independently brainstorm 10+ negative cases without a checklist.

---

## Day 7 — `review_bot.py` (AST-based self-review) + full rebuild challenge

**Concept to master:** Static analysis with Python's `ast` module — checking code *structure*, not just text.

**Build (morning):**
1. Write `review_bot.py` from scratch:
   - `find_test_files()` — walk `tests/`, collect `test_*.py` files.
   - `ast.parse()` each file's source into a tree.
   - Write 3-4 checks using `ast.walk`:
     - Missing assertions in a `test_` function (walk children, check for `ast.Assert`).
     - Test method over N lines (`node.end_lineno - node.lineno`).
     - Bare `except:` (an `ast.ExceptHandler` with `node.type is None`).
   - Write 2-3 checks using plain text scanning (for things AST *can't* see — comments/TODOs, hardcoded URLs) and understand *why* those specific checks can't be AST-based (the parser discards comments; a URL is just a string literal with no special node type).
   - Collect findings into a report, print it, save to a file.
2. Run it against your Day 5-6 test files. Fix whatever it flags.

**Full rebuild challenge (afternoon/evening):**
Close every file. In a brand new empty folder, from memory alone, rebuild:
- `utils/api_client.py`
- `utils/logger.py`
- `utils/data_loader.py` + a small `test_data.json`
- `conftest.py` + `pytest.ini`
- One test file with 6-8 well-layered tests
- A stripped-down `review_bot.py` with at least 2 checks

Time yourself. Then diff your result against the real repo — not to copy, but to see what you forgot and *why* you forgot it (usually reveals which concept from the week didn't fully stick).

**Done when:** You finish the rebuild challenge without opening the original repo, and can explain every design decision out loud as if reviewing it with a colleague.

---

## After Day 7 — natural next steps (don't rush these, they're "level 2")

- **JSON schema validation** (`jsonschema` library) instead of manual field-by-field checks
- **Parametrized tests** (`@pytest.mark.parametrize`) to collapse repetitive test variants
- **Retry logic** in `APIClient` for flaky network conditions
- **Environment-based config** (dev/staging/prod base URLs via env vars, not hardcoded in `conftest.py`)
- **CI integration** (GitHub Actions running `pytest` + `review_bot.py` on every push)

Good luck — ping me any day this week if a concept fights back, and we'll dig into just that piece.
