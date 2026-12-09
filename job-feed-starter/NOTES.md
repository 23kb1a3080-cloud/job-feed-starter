# Notes
- **What broke:** `normalize_city` missed mixed-case aliases, `min_years` took the last number instead of the lowest, and `dedupe` was case-sensitive and ignored city aliases.
- **Edge bugs fixed:** `None`/missing fields, repeated spaces, `posted_on: None` during sorting, Windows UTF-8 file decoding, and `"intern"` matching words like `"internal"`.
- **What I changed:** Fixed `jobfeed/feed.py` and added `search()`, created `app.py` (Flask `/`, `/jobs`, `/cities`), built `public/index.html` (city filter, debounced search, escaped HTML, dark mode), and added `tests/test_search.py` (11 total tests pass).
- **What I threw away:** Replaced the placeholder JSON response on `GET /` in `app.py` with `public/index.html`, and dropped raw dict indexing and `.strip()`-only checks in `jobfeed/feed.py`.
- **Honest limits:** Not deployed to Vercel, Netlify, or GitHub Pages (runs locally at `127.0.0.1:5000`), and `public/index.html` calls `/jobs` and `/cities` rather than reading `data/jobs.json` as a standalone static file.
- **Test/environment limits:** `pip.exe`, `pytest.exe`, and the `langsmith` plugin DLL were blocked by Application Control policy, so tests ran via `python -m pytest -q` with `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`; hidden tests are outside the repo and were not run.
