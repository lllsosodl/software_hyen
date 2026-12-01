import pytest


def _create_session(client, region="오사카 난바", budget_str="10만 원 이하",
                    budget_amount=100000, situation=None, profile=None):
    payload = {
        "region": region,
        "budget_str": budget_str,
        "budget_amount": budget_amount,
    }
    if situation:
        payload["situation"] = situation
    if profile:
        payload["situation_profile"] = profile
    return client.post("/api/sessions", json=payload)


def _add_accommodation(client, session_id, name="테스트 호텔",
                       address="오사카시 난바구", station="난바역",
                       url=None, source_1=None, source_2=None):
    payload = {
        "name": name,
        "address": address,
        "nearest_station": station,
    }
    if url:
        payload["url"] = url
    if source_1:
        payload["source_1"] = source_1
    if source_2:
        payload["source_2"] = source_2
    return client.post(f"/api/sessions/{session_id}/accommodations", json=payload)


def _calc_results(client, session_id, accommodations_results, profile="default",
                  auto_calc=True):
    return client.post(
        f"/api/sessions/{session_id}/results/calc",
        json={
            "accommodations_results": accommodations_results,
            "situation_profile": profile,
            "auto_calc_scores": auto_calc,
        },
    )


def _get_export(client, session_id):
    return client.get(f"/api/sessions/{session_id}/export")


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.parametrize(
    "situation, expected_profile",
    [
        (None, "default"),
        ("혼자 간다", "alone"),
        ("밤늦게 귀가한다", "late"),
        ("혼자 간다, 밤늦게 귀가한다", "alone_late"),
        ("여성 동행, 밤늦게 귀가", "late"),
        ("여성 동행 친구랑 간다", "female"),
        ("둘이 간다", "default"),
    ],
)
def test_session_profile_mapping(client, situation, expected_profile):
    r = _create_session(client, situation=situation)
    assert r.status_code == 200
    data = r.json()
    assert data["situation_profile"] == expected_profile


def test_session_creation_full(client):
    r = _create_session(
        client,
        region="교토 기온",
        budget_str="15만 원 이하",
        budget_amount=150000,
        situation="혼자 여행, 밤늦게 귀가",
    )
    assert r.status_code == 200
    data = r.json()
    assert data["region"] == "교토 기온"
    assert data["budget_str"] == "15만 원 이하"
    assert data["budget_amount"] == 150000
    assert data["situation"] == "혼자 여행, 밤늦게 귀가"
    assert data["situation_profile"] == "alone_late"
    assert "created_at" in data


def test_list_sessions_empty(client):
    r = client.get("/api/sessions")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_list_sessions_after_create(client):
    _create_session(client, region="후쿠오카")
    r = client.get("/api/sessions")
    assert r.status_code == 200
    sessions = r.json()
    assert any(s["region"] == "후쿠오카" for s in sessions)
    assert len(sessions) >= 1


def test_get_session(client):
    create_r = _create_session(client, region="나고야")
    session_id = create_r.json()["id"]
    r = client.get(f"/api/sessions/{session_id}")
    assert r.status_code == 200
    assert r.json()["region"] == "나고야"


def test_get_session_not_found(client):
    r = client.get("/api/sessions/99999")
    assert r.status_code == 404


def test_update_session(client):
    create_r = _create_session(client, region="삿포로", budget_str="5만 원 이하")
    session_id = create_r.json()["id"]
    r = client.put(
        f"/api/sessions/{session_id}",
        json={"region": "하코다테", "budget_str": "8만 원 이하", "situation": "밤늦게 귀가"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["region"] == "하코다테"
    assert data["budget_str"] == "8만 원 이하"
    assert data["situation"] == "밤늦게 귀가"
    assert data["situation_profile"] == "late"


def test_delete_session(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    r = client.delete(f"/api/sessions/{session_id}")
    assert r.status_code == 200
    assert r.json()["ok"] == "session deleted"
    r2 = client.get(f"/api/sessions/{session_id}")
    assert r2.status_code == 404


def test_add_accommodation(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    r = _add_accommodation(client, session_id, name="난바 호텔", station="난바역",
                           source_1="agoda")
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "난바 호텔"
    assert data["nearest_station"] == "난바역"
    assert data["source_1"] == "agoda"
    assert data["session_id"] == session_id
    assert data["confirmed_exists"] is False


def test_add_accommodation_missing_field(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    r = client.post(
        f"/api/sessions/{session_id}/accommodations",
        json={"name": "이름만"},
    )
    assert r.status_code == 422


def test_add_accommodation_wrong_session(client):
    r = client.post(
        "/api/sessions/99999/accommodations",
        json={"name": "x", "address": "x", "nearest_station": "x"},
    )
    assert r.status_code == 404


def test_get_accommodation(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    add_r = _add_accommodation(client, session_id, name="교토 료칸", source_1="booking")
    accom_id = add_r.json()["id"]
    r = client.get(f"/api/accommodations/{accom_id}")
    assert r.status_code == 200
    assert r.json()["name"] == "교토 료칸"


def test_get_accommodation_not_found(client):
    r = client.get("/api/accommodations/99999")
    assert r.status_code == 404


def test_update_accommodation(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    add_r = _add_accommodation(client, session_id, name="원래 이름")
    accom_id = add_r.json()["id"]
    r = client.put(
        f"/api/accommodations/{accom_id}",
        json={"name": "변경된 이름", "confirmed_exists": True},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "변경된 이름"
    assert data["confirmed_exists"] is True


def test_update_accommodation_not_found(client):
    r = client.put(
        "/api/accommodations/99999",
        json={"name": "x"},
    )
    assert r.status_code == 404


def test_delete_accommodation(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    add_r = _add_accommodation(client, session_id)
    accom_id = add_r.json()["id"]
    r = client.delete(f"/api/accommodations/{accom_id}")
    assert r.status_code == 200
    assert r.json()["ok"] == "accommodation deleted"
    r2 = client.get(f"/api/accommodations/{accom_id}")
    assert r2.status_code == 404


def test_calc_results_basic(client):
    create_r = _create_session(client, budget_amount=100000)
    session_id = create_r.json()["id"]
    accom_r = _add_accommodation(client, session_id, name="호텔 A")
    accom_id = accom_r.json()["id"]

    r = _calc_results(client, session_id, [
        {
            "accommodation_id": accom_id,
            "price_band": "8~12만 원대",
            "cleanliness": "대체로 청결",
            "safety_near_grade": "보통",
            "safety_route_grade": "보통",
            "walk_minutes": 8,
        }
    ], profile="default")

    assert r.status_code == 200
    assert r.json()["ok"] is True
    assert r.json()["results_count"] == 1

    export_r = _get_export(client, session_id)
    assert export_r.status_code == 200
    export = export_r.json()
    assert len(export["table"]) == 1
    assert export["table"][0]["name"] == "호텔 A"
    assert export["table"][0]["safety_near_grade"] == "보통"
    assert export["table"][0]["safety_route_grade"] == "보통"
    assert len(export["ranking"]) == 1
    assert export["ranking"][0]["name"] == "호텔 A"
    assert 60 <= export["ranking"][0]["total_score"] <= 70


def test_calc_results_late_profile_excludes_주의_route(client):
    create_r = _create_session(client, budget_amount=100000, situation="밤늦게 귀가")
    session_id = create_r.json()["id"]

    accom_safe = _add_accommodation(client, session_id, name="안전한 호텔")
    accom_id_safe = accom_safe.json()["id"]
    accom_risky = _add_accommodation(client, session_id, name="위험한 호텔")
    accom_id_risky = accom_risky.json()["id"]

    r = _calc_results(client, session_id, [
        {
            "accommodation_id": accom_id_safe,
            "price_band": "8~10만 원대",
            "cleanliness": "청결",
            "safety_near_grade": "안심",
            "safety_route_grade": "보통",
            "walk_minutes": 5,
        },
        {
            "accommodation_id": accom_id_risky,
            "price_band": "6~8만 원대",
            "cleanliness": "청결",
            "safety_near_grade": "보통",
            "safety_route_grade": "주의",
            "walk_minutes": 5,
        },
    ], profile="late")

    assert r.status_code == 200
    assert accom_id_risky in r.json()["rank_exclude_accommodation_ids"]

    export_r = _get_export(client, session_id)
    export = export_r.json()
    ranking = export["ranking"]
    assert ranking[0]["name"] == "안전한 호텔"


def test_calc_results_reconfirm_scores(client):
    create_r = _create_session(client, budget_amount=100000)
    session_id = create_r.json()["id"]
    accom_r = _add_accommodation(client, session_id)
    accom_id = accom_r.json()["id"]

    r = _calc_results(client, session_id, [
        {
            "accommodation_id": accom_id,
            "price_band": "가격대 미입력",
            "price_reconfirm": True,
            "cleanliness": "청결",
            "cleanliness_reconfirm": False,
            "safety_near_grade": None,
            "safety_near_reconfirm": True,
            "safety_route_grade": "보통",
            "walk_minutes": 5,
        }
    ], profile="default")

    assert r.status_code == 200

    export_r = _get_export(client, session_id)
    export = export_r.json()
    row = export["table"][0]
    assert row["safety_near_grade"] == "재확인 필요"
    assert row["price_reconfirm"] is True
    assert export["ranking"][0]["total_score"] < 70


def test_calc_results_walk_penalty(client):
    create_r = _create_session(client, budget_amount=100000)
    session_id = create_r.json()["id"]
    accom_r = _add_accommodation(client, session_id)
    accom_id = accom_r.json()["id"]

    r = _calc_results(client, session_id, [
        {
            "accommodation_id": accom_id,
            "price_band": "7만 원대",
            "cleanliness": "청결",
            "safety_near_grade": "안심",
            "safety_route_grade": "안심",
            "walk_minutes": 15,
        }
    ], profile="default")

    assert r.status_code == 200
    export_r = _get_export(client, session_id)
    export = export_r.json()
    assert export["table"][0]["safety_route_grade"] == "안심"
    total = export["ranking"][0]["total_score"]
    assert total < 95


def test_calc_results_stays_not_excluded_if_not_late(client):
    create_r = _create_session(client, budget_amount=100000)
    session_id = create_r.json()["id"]
    accom_r = _add_accommodation(client, session_id)
    accom_id = accom_r.json()["id"]

    r = _calc_results(client, session_id, [
        {
            "accommodation_id": accom_id,
            "price_band": "8만 원대",
            "cleanliness": "청결",
            "safety_near_grade": "보통",
            "safety_route_grade": "주의",
            "walk_minutes": 5,
        }
    ], profile="default")

    assert r.status_code == 200
    assert r.json()["rank_exclude_accommodation_ids"] == []

    export_r = _get_export(client, session_id)
    export = export_r.json()
    assert len(export["ranking"]) == 1
    assert export["ranking"][0]["name"] == "테스트 호텔"


def test_export_contains_disclaimer(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    export_r = _get_export(client, session_id)
    assert export_r.status_code == 200
    export = export_r.json()
    assert "disclaimer" in export
    assert "안전을 보증하지 않습니다" in export["disclaimer"]


def test_export_full_structure(client):
    create_r = _create_session(client, budget_amount=100000, situation="혼자 간다")
    session_id = create_r.json()["id"]

    accom1 = _add_accommodation(client, session_id, name="호텔 A", source_1="agoda", url="https://example.com/a")
    accom1_id = accom1.json()["id"]
    accom2 = _add_accommodation(client, session_id, name="호텔 B", source_1="booking")
    accom2_id = accom2.json()["id"]

    _calc_results(client, session_id, [
        {
            "accommodation_id": accom1_id,
            "price_band": "8~12만 원대",
            "cleanliness": "대체로 청결, 깔끔",
            "safety_near_grade": "안심",
            "safety_near_reason": "유흥가 인접 없음",
            "safety_near_source": "https://police.example/map",
            "safety_route_grade": "안심",
            "safety_route_reason": "가로등 양호",
            "safety_route_source": "https://reviews.example/a",
            "walk_minutes": 5,
            "station": "난바역",
            "walk_route": "난바역 출구 직진",
        },
        {
            "accommodation_id": accom2_id,
            "price_band": "6~8만 원대",
            "cleanliness": "무난",
            "safety_near_grade": "보통",
            "safety_near_reason": "번화가 인접",
            "safety_route_grade": "주의",
            "safety_route_reason": "클럽 거리 경유",
            "safety_route_source": "https://reviews.example/b",
            "walk_minutes": 12,
            "station": "도톤보리역",
        },
    ], profile="alone")

    export_r = _get_export(client, session_id)
    assert export_r.status_code == 200
    export = export_r.json()

    assert len(export["table"]) == 2
    assert export["table"][0]["name"] == "호텔 A"
    assert export["table"][0]["safety_near_grade"] == "안심"
    assert export["table"][0]["safety_route_grade"] == "안심"
    assert export["table"][0]["station"] == "난바역"
    assert export["table"][0]["walk_minutes"] == 5

    assert len(export["ranking"]) == 2
    assert export["ranking"][0]["name"] == "호텔 A"

    sources = export["sources"]
    assert any(s["숙소"] == "호텔 A" and s["유형"] == "숙소 주변 치안" for s in sources)
    assert any(s["숙소"] == "호텔 A" and s["유형"] == "가는 길 안전" for s in sources)
    assert any(s["숙소"] == "호텔 A" and s["유형"] == "숙소 정보" for s in sources)
    assert "예약 앱에서 직접" in export["disclaimer"]


def test_results_batch_create(client):
    create_r = _create_session(client)
    session_id = create_r.json()["id"]
    accom_r = _add_accommodation(client, session_id)
    accom_id = accom_r.json()["id"]

    r = client.post(
        f"/api/sessions/{session_id}/results",
        json={
            "accommodations_results": [
                {
                    "accommodation_id": accom_id,
                    "price_band": "10만 원대",
                    "cleanliness": "청결",
                    "safety_near_grade": "안심",
                    "safety_route_grade": "안심",
                    "conclusion": "추천 숙소",
                    "disclaimer_used": True,
                }
            ]
        },
    )
    assert r.status_code == 200
    assert r.json()["ok"] is True
    assert r.json()["results_count"] == 1

    export_r = _get_export(client, session_id)
    export = export_r.json()
    assert export["table"][0]["conclusion"] == "추천 숙소"


def test_results_wrong_session(client):
    r1 = _create_session(client, region="세션 A")
    session_a = r1.json()["id"]
    r2 = _create_session(client, region="세션 B")
    session_b = r2.json()["id"]

    accom_r = _add_accommodation(client, session_a)
    accom_id = accom_r.json()["id"]

    r = client.post(
        f"/api/sessions/{session_b}/results/calc",
        json={
            "accommodations_results": [
                {
                    "accommodation_id": accom_id,
                    "price_band": "10만 원대",
                    "cleanliness": "청결",
                    "safety_near_grade": "안심",
                    "safety_route_grade": "안심",
                }
            ],
            "situation_profile": "default",
            "auto_calc_scores": True,
        },
    )
    assert r.status_code == 422
    assert "속하지 않습니다" in r.json()["detail"]


def test_calc_without_auto_calc(client):
    create_r = _create_session(client, budget_amount=100000)
    session_id = create_r.json()["id"]
    accom_r = _add_accommodation(client, session_id)
    accom_id = accom_r.json()["id"]

    r = _calc_results(client, session_id, [
        {
            "accommodation_id": accom_id,
            "price_band": "10만 원대",
            "cleanliness": "청결",
            "safety_near_grade": "안심",
            "safety_route_grade": "안심",
            "price_score": 90,
            "cleanliness_score": 80,
            "safety_near_score": 100,
            "safety_route_score": 100,
            "total_score": 92,
            "rank": 1,
        }
    ], profile="default", auto_calc=False)

    assert r.status_code == 200

    export_r = _get_export(client, session_id)
    export = export_r.json()
    assert export["ranking"][0]["total_score"] == 92
    assert export["ranking"][0]["rank"] == 1


def test_cors_preflight(client):
    r = client.post(
        "/api/sessions",
        json={"region": "test", "budget_str": "1만 원"},
        headers={"Origin": "http://localhost:5173"},
    )
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") in ("*", "http://localhost:5173")
