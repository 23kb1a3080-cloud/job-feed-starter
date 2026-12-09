from app import app
from jobfeed.feed import dedupe, fresher_feed, is_fresher, min_years, normalize_city, search


SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "DATA ANALYST",
        "company": "acme labs",
        "city": "Bengaluru",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1?utm_source=feed",
    },
    {
        "id": "3",
        "title": "Backend Engineer",
        "company": "Beta Tech",
        "city": "Delhi",
        "experience": "1-3 years",
        "posted_on": "2026-11-22",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Senior Analyst",
        "company": "Gamma Corp",
        "city": "Gurgaon",
        "experience": "2+ years",
        "posted_on": "2026-11-28",
        "url": "https://x/4",
    },
    {
        "id": "5",
        "title": "Business Analyst",
        "company": "Delta Inc",
        "city": "Navi Mumbai",
        "experience": "Fresher",
        "posted_on": "2026-11-25",
        "url": "https://x/5",
    },
]


def test_experience_variants():
    assert min_years("Fresher") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("Internship") == 0
    assert min_years("0 to 1 year") == 0
    assert min_years("0-1 years") == 0
    assert min_years("0-2 yrs") == 0
    assert min_years("1-3 years") == 1
    assert min_years("2+ years") == 2
    assert min_years("3-5 years") == 3
    assert min_years("5+ years") == 5
    assert min_years("Experience not specified") is None


def test_fresher_boundary():
    assert is_fresher({"experience": "Fresher"}) is True
    assert is_fresher({"experience": "Internship"}) is True
    assert is_fresher({"experience": "0-2 yrs"}) is True
    assert is_fresher({"experience": "1-3 years"}) is True
    assert is_fresher({"experience": "2+ years"}) is False
    assert is_fresher({"experience": "3-5 years"}) is False
    assert is_fresher({"experience": "Not specified"}) is False


def test_city_aliases_and_whitespace():
    assert normalize_city("  bangalore  ") == "Bengaluru"
    assert normalize_city("GURGAON") == "Gurugram"
    assert normalize_city("delhi") == "New Delhi"
    assert normalize_city("Navi Mumbai") == "Mumbai"
    assert normalize_city("  new delhi ") == "New Delhi"
    assert normalize_city("  pune  ") == "Pune"


def test_dedupe_across_delhi_and_new_delhi():
    delhi = {
        "company": "Orbit Retail",
        "title": "Software Engineer",
        "city": "Delhi",
        "url": "https://x/10",
    }
    new_delhi = {
        "company": " orbit retail ",
        "title": "SOFTWARE ENGINEER",
        "city": "New Delhi",
        "url": "https://x/10?utm_medium=social",
    }
    pune = {
        "company": "Orbit Retail",
        "title": "Software Engineer",
        "city": "Pune",
        "url": "https://x/11",
    }
    assert len(dedupe([delhi, new_delhi])) == 1
    assert len(dedupe([delhi, new_delhi, pune])) == 2


def test_search_filters_and_ordering():
    all_fresher = search(SAMPLE_JOBS)
    assert [j["id"] for j in all_fresher] == ["5", "3", "1"]
    assert [j["city"] for j in all_fresher] == ["Mumbai", "New Delhi", "Bengaluru"]
    assert SAMPLE_JOBS[0]["city"] == "bangalore"

    bengaluru_analysts = search(SAMPLE_JOBS, city="Bengaluru", role_contains="ANALYST")
    assert [j["id"] for j in bengaluru_analysts] == ["1"]

    delhi_roles = search(SAMPLE_JOBS, city="new delhi")
    assert [j["id"] for j in delhi_roles] == ["3"]

    mumbai_analysts = search(SAMPLE_JOBS, city="mumbai", role_contains="analyst")
    assert [j["id"] for j in mumbai_analysts] == ["5"]

    all_analysts = search(SAMPLE_JOBS, role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in all_analysts] == ["4", "5", "1"]
    assert all_analysts[0]["city"] == "Gurugram"


def test_no_match_and_empty_input():
    assert dedupe([]) == []
    assert dedupe(None) == []
    assert fresher_feed([]) == []
    assert fresher_feed(None) == []
    assert search([]) == []
    assert search(None) == []
    assert search(SAMPLE_JOBS, city="Chennai") == []
    assert search(SAMPLE_JOBS, role_contains="designer") == []
    assert len(search(SAMPLE_JOBS, city="   ", role_contains="   ")) == 3


def test_none_empty_and_extra_whitespace_edge_cases():
    assert normalize_city(None) == ""
    assert normalize_city("") == ""
    assert normalize_city("   ") == ""
    assert normalize_city("  Navi   Mumbai  ") == "Mumbai"
    assert normalize_city("New   Delhi") == "New Delhi"

    assert min_years(None) is None
    assert min_years("") is None
    assert min_years("   ") is None
    assert min_years("Internal transfer - 3+ years") == 3

    assert is_fresher(None) is False
    assert is_fresher({}) is False
    assert is_fresher({"experience": None}) is False
    assert is_fresher({"experience": ""}) is False

    messy = [
        {
            "id": "a",
            "company": "  Acme   Labs ",
            "title": "Data   Analyst",
            "city": "  delhi ",
            "experience": "Freshers welcome",
            "posted_on": None,
        },
        {
            "id": "b",
            "company": "ACME LABS",
            "title": "data analyst",
            "city": "New   Delhi",
            "experience": "Freshers welcome",
            "posted_on": "2026-11-01",
        },
        {
            "id": "c",
            "company": None,
            "title": None,
            "city": None,
            "experience": "2+ years",
            "posted_on": "2026-11-20",
        },
        {
            "id": "d",
            "company": "Solo",
            "title": "Product   Intern",
            "city": "pune",
            "experience": "Internship",
            "posted_on": "2026-11-15",
        },
    ]
    assert len(dedupe(messy)) == 3
    feed = fresher_feed(messy)
    assert [(j["id"], j["city"]) for j in feed] == [("a", "New Delhi"), ("d", "Pune")]

    res = search(messy, city="  NEW   DELHI ", role_contains="  data   analyst ")
    assert [j["id"] for j in res] == ["a"]
    all_res = search(messy, fresher_only=False)
    assert [j["id"] for j in all_res] == ["c", "d", "a"]


def test_flask_endpoints():
    client = app.test_client()

    home = client.get("/")
    assert home.status_code == 200
    assert b"Fresher Job Feed" in home.data

    cities_res = client.get("/cities")
    assert cities_res.status_code == 200
    cities = cities_res.get_json()
    assert cities == sorted(cities)
    assert {"Bengaluru", "Gurugram", "Hyderabad", "Mumbai", "New Delhi", "Pune", "Remote"} <= set(cities)

    jobs_res = client.get("/jobs")
    assert jobs_res.status_code == 200
    jobs = jobs_res.get_json()
    assert len(jobs) > 0
    assert all(is_fresher(j) for j in jobs)
    assert [j["posted_on"] for j in jobs] == sorted([j["posted_on"] for j in jobs], reverse=True)

    pune_analysts = client.get("/jobs?city=Pune&q=analyst")
    assert pune_analysts.status_code == 200
    pune_data = pune_analysts.get_json()
    assert len(pune_data) >= 1
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in pune_data)

    bangalore_res = client.get("/jobs?city=bangalore")
    assert bangalore_res.status_code == 200
    bangalore_data = bangalore_res.get_json()
    assert len(bangalore_data) > 0
    assert all(j["city"] == "Bengaluru" for j in bangalore_data)

    all_pune_analysts = client.get("/jobs?city=Pune&q=analyst&fresher_only=false").get_json()
    assert len(all_pune_analysts) > len(pune_data)

    none_res = client.get("/jobs?q=zzzznonexistent")
    assert none_res.status_code == 200
    assert none_res.get_json() == []
