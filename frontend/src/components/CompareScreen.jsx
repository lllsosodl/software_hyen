import React, { useState, useEffect } from "react";
import { api } from "../api/client";

const GRADE_OPTIONS = ["안심", "보통", "주의"];

export default function CompareScreen({ sessionId, onCalcAndShow, loading, reset }) {
  const [accommodations, setAccommodations] = useState([]);
  const [loadingData, setLoadingData] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [showCalcForm, setShowCalcForm] = useState(false);
  const [calcResults, setCalcResults] = useState([]);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    (async () => {
      try {
        const sess = await api.getSession(sessionId);
        setAccommodations(sess.accommodations || []);
      } catch {
        // 세션 없을 수도 있음 — 빈 상태로 시작
      } finally {
        setLoadingData(false);
      }
    })();
  }, [sessionId]);

  const [addForm, setAddForm] = useState({
    name: "",
    address: "",
    nearest_station: "",
    url: "",
    source_1: "",
    source_2: "",
  });

  const handleAddSubmit = async (e) => {
    e.preventDefault();
    if (!addForm.name.trim() || !addForm.address.trim() || !addForm.nearest_station.trim()) return;
    setSaving(true);
    try {
      await api.addAccommodation(sessionId, {
        name: addForm.name.trim(),
        address: addForm.address.trim(),
        nearest_station: addForm.nearest_station.trim(),
        url: addForm.url || undefined,
        source_1: addForm.source_1 || undefined,
        source_2: addForm.source_2 || undefined,
      });
      const sess = await api.getSession(sessionId);
      setAccommodations(sess.accommodations || []);
      setAddForm({ name: "", address: "", nearest_station: "", url: "", source_1: "", source_2: "" });
      setShowAddForm(false);
    } catch (err) {
      alert("숙소 추가 실패: " + err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm("이 숙소를 삭제하시겠습니까?")) return;
    try {
      await api.deleteAccommodation(id);
      const sess = await api.getSession(sessionId);
      setAccommodations(sess.accommodations || []);
    } catch (err) {
      alert("삭제 실패: " + err.message);
    }
  };

  const openCalcForm = () => {
    const items = accommodations.map((a) => ({
      accommodation_id: a.id,
      name: a.name,
      price_band: "",
      cleanliness: "",
      safety_near_grade: "",
      safety_route_grade: "",
      walk_minutes: "",
      safety_near_reason: "",
      safety_route_reason: "",
    }));
    setCalcResults(items);
    setShowCalcForm(true);
  };

  const updateCalcResult = (idx, field, value) => {
    const updated = [...calcResults];
    updated[idx][field] = value;
    setCalcResults(updated);
  };

  const handleCalcSubmit = async (e) => {
    e.preventDefault();
    const items = calcResults.map((r) => ({
      accommodation_id: r.accommodation_id,
      price_band: r.price_band || "가격대 미입력",
      cleanliness: r.cleanliness || "청결 미입력",
      safety_near_grade: r.safety_near_grade || null,
      safety_near_reason: r.safety_near_reason || undefined,
      safety_route_grade: r.safety_route_grade || null,
      safety_route_reason: r.safety_route_reason || undefined,
      walk_minutes: r.walk_minutes ? parseInt(r.walk_minutes, 10) : undefined,
    }));
    await onCalcAndShow(sessionId, { accommodations_results: items });
  };

  if (loadingData) {
    return <div style={styles.loading}>숙소 목록 불러오는 중…</div>;
  }

  return (
    <div style={styles.container}>
      <section style={styles.section}>
        <div style={styles.sectionHead}>
          <h2 style={styles.sectionTitle}>
            📌 숙소 목록 ({accommodations.length}곳)
          </h2>
          <button style={styles.addBtn} onClick={() => setShowAddForm(!showAddForm)}>
            {showAddForm ? "✕ 취소" : "+ 숙소 추가"}
          </button>
        </div>

        {showAddForm && (
          <form onSubmit={handleAddSubmit} style={styles.addForm}>
            <div style={styles.addRow}>
              <input
                style={styles.addInput}
                value={addForm.name}
                onChange={(e) => setAddForm({ ...addForm, name: e.target.value })}
                placeholder="숙소 이름 *"
                required
              />
              <input
                style={styles.addInput}
                value={addForm.nearest_station}
                onChange={(e) => setAddForm({ ...addForm, nearest_station: e.target.value })}
                placeholder="가까운 역 *"
                required
              />
            </div>
            <div style={styles.addRow}>
              <input
                style={styles.addInput}
                value={addForm.address}
                onChange={(e) => setAddForm({ ...addForm, address: e.target.value })}
                placeholder="주소 *"
                required
              />
              <input
                style={styles.addInputSm}
                value={addForm.url}
                onChange={(e) => setAddForm({ ...addForm, url: e.target.value })}
                placeholder="URL (선택)"
              />
            </div>
            <div style={styles.addRow}>
              <input
                style={styles.addInput}
                value={addForm.source_1}
                onChange={(e) => setAddForm({ ...addForm, source_1: e.target.value })}
                placeholder="출처 1 (예: agoda)"
              />
              <input
                style={styles.addInput}
                value={addForm.source_2}
                onChange={(e) => setAddForm({ ...addForm, source_2: e.target.value })}
                placeholder="출처 2"
              />
            </div>
            <div style={styles.addActions}>
              <button type="submit" style={styles.saveBtn} disabled={saving}>
                {saving ? "저장 중…" : "저장"}
              </button>
              <button type="button" style={styles.cancelBtn} onClick={() => setShowAddForm(false)}>
                취소
              </button>
            </div>
          </form>
        )}

        {accommodations.length === 0 ? (
          <div style={styles.emptyBox}>
            아직 숙소가 없어요. 위 "+ 숙소 추가" 버튼으로 숙소를 먼저 넣어주세요.
          </div>
        ) : (
          <div style={styles.tableWrap}>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>이름</th>
                  <th style={styles.th}>가까운 역</th>
                  <th style={styles.th}>주소</th>
                  <th style={styles.th}>출처</th>
                  <th style={styles.th}>확인</th>
                  <th style={styles.thWidth}></th>
                </tr>
              </thead>
              <tbody>
                {accommodations.map((a) => (
                  <tr key={a.id} style={styles.tr}>
                    <td style={styles.td}>
                      <strong>{a.name}</strong>
                    </td>
                    <td style={styles.td}>{a.nearest_station}</td>
                    <td style={styles.td}>{a.address}</td>
                    <td style={styles.td}>
                      {a.source_1 || "—"} {a.source_2 ? ` / ${a.source_2}` : ""}
                    </td>
                    <td style={styles.td}>
                      <span
                        style={{
                          ...styles.existsBadge,
                          background: a.confirmed_exists ? "#d4edda" : "#fff3cd",
                          color: a.confirmed_exists ? "#155724" : "#856404",
                        }}
                      >
                        {a.confirmed_exists ? "확인됨" : "미확인"}
                      </span>
                    </td>
                    <td style={styles.tdWidth}>
                      <button
                        style={styles.deleteBtn}
                        onClick={() => handleDelete(a.id)}
                        title="삭제"
                      >
                        ✕
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section style={styles.section}>
        <div style={styles.calcArea}>
          {!showCalcForm ? (
            <>
              <p style={styles.calcDesc}>
                숙소별 가격대·청결·치안 등급을 입력하면 점수와 순위가 자동 계산돼요.
              </p>
              <button
                style={styles.calcBtn}
                onClick={openCalcForm}
                disabled={accommodations.length === 0 || loading}
              >
                📊 비교 결과 계산하기
              </button>
              {accommodations.length === 0 && (
                <p style={styles.calcHint}>숙박 시설을 먼저 추가해주세요.</p>
              )}
            </>
          ) : (
            <CalcForm
              items={calcResults}
              update={updateCalcResult}
              onSubmit={handleCalcSubmit}
              onCancel={() => setShowCalcForm(false)}
              loading={loading}
            />
          )}
        </div>
      </section>
    </div>
  );
}

function CalcForm({ items, update, onSubmit, onCancel, loading }) {
  return (
    <form onSubmit={onSubmit} style={styles.calcForm}>
      <div style={styles.calcFormHead}>
        <h3 style={styles.calcFormTitle}>숙소별 비교 항목 입력</h3>
        <button type="button" style={styles.cancelBtn} onClick={onCancel}>
          ✕ 닫기
        </button>
      </div>

      {items.map((item, idx) => (
        <div key={item.accommodation_id} style={styles.calcItem}>
          <div style={styles.calcItemHead}>
            <span style={styles.calcItemName}>🏨 {item.name}</span>
          </div>
          <div style={styles.calcGrid}>
            <label style={styles.calcLabel}>
              가격대 <span style={styles.calcReq}>*</span>
              <input
                style={styles.calcInput}
                value={item.price_band}
                onChange={(e) => update(idx, "price_band", e.target.value)}
                placeholder="예: 8~12만 원대"
                required
              />
            </label>
            <label style={styles.calcLabel}>
              청결 평가 <span style={styles.calcReq}>*</span>
              <input
                style={styles.calcInput}
                value={item.cleanliness}
                onChange={(e) => update(idx, "cleanliness", e.target.value)}
                placeholder="예: 대체로 청결, 욕실 깔끔"
                required
              />
            </label>
            <label style={styles.calcLabel}>
              숙소 주변 치안
              <select
                style={styles.calcSelect}
                value={item.safety_near_grade}
                onChange={(e) => update(idx, "safety_near_grade", e.target.value)}
              >
                <option value="">선택 안 함 (재확인 필요)</option>
                {GRADE_OPTIONS.map((g) => (
                  <option key={g} value={g}>
                    {g}
                  </option>
                ))}
              </select>
            </label>
            <label style={styles.calcLabel}>
              가는 길 안전
              <select
                style={styles.calcSelect}
                value={item.safety_route_grade}
                onChange={(e) => update(idx, "safety_route_grade", e.target.value)}
              >
                <option value="">선택 안 함 (재확인 필요)</option>
                {GRADE_OPTIONS.map((g) => (
                  <option key={g} value={g}>
                    {g}
                  </option>
                ))}
              </select>
            </label>
            <label style={styles.calcLabelSm}>
              도보 시간 (분)
              <input
                style={styles.calcInputSm}
                type="number"
                value={item.walk_minutes}
                onChange={(e) => update(idx, "walk_minutes", e.target.value)}
                placeholder="예: 8"
                min={0}
              />
            </label>
            <label style={styles.calcLabelWide}>
              숙소 주변 치안 근거
              <input
                style={styles.calcInputWide}
                value={item.safety_near_reason}
                onChange={(e) => update(idx, "safety_near_reason", e.target.value)}
                placeholder="예: 유흥가 인접 없음"
              />
            </label>
            <label style={styles.calcLabelWide}>
              가는 길 안전 근거
              <input
                style={styles.calcInputWide}
                value={item.safety_route_reason}
                onChange={(e) => update(idx, "safety_route_reason", e.target.value)}
                placeholder="예: 가로등 양호, 밤 후기 문제 없음"
              />
            </label>
          </div>
        </div>
      ))}

      <div style={styles.calcActions}>
        <button type="submit" style={styles.calcSubmitBtn} disabled={loading}>
          {loading ? "계산 중…" : "📊 점수 계산 & 결과 보기"}
        </button>
        <button type="button" style={styles.cancelBtn} onClick={onCancel}>
          취소
        </button>
      </div>

      <div style={styles.calcNote}>
        <strong>참고</strong>
        <ul>
          <li>가는 길 안전 = "주의"이고 "밤늦게 귀가" 프로필이면 1위 후보에서 제외돼요.</li>
          <li>선택 안 한 항목은 "재확인 필요"로 표시되어요.</li>
          <li>도보 10분 초과 시 가는 길 안전이 1단계 하향돼요.</li>
        </ul>
      </div>
    </form>
  );
}

const styles = {
  container: {
    display: "flex",
    flexDirection: "column",
    gap: 24,
  },
  loading: {
    textAlign: "center",
    padding: 32,
    color: "#555",
  },
  section: {
    background: "#fff",
    borderRadius: 12,
    padding: 24,
    boxShadow: "0 1px 4px rgba(0,0,0,0.06)",
  },
  sectionHead: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 16,
  },
  sectionTitle: {
    margin: 0,
    fontSize: 18,
    fontWeight: 600,
    color: "#0d2b5e",
  },
  addBtn: {
    padding: "8px 16px",
    background: "#e8f0fe",
    color: "#0d2b5e",
    border: "1px solid #90b4e0",
    borderRadius: 6,
    cursor: "pointer",
    fontWeight: 600,
    fontSize: 14,
  },
  addForm: {
    background: "#f5f8ff",
    border: "1px solid #c0d0ec",
    borderRadius: 8,
    padding: 16,
    marginBottom: 16,
  },
  addRow: {
    display: "flex",
    gap: 8,
    marginBottom: 8,
  },
  addInput: {
    flex: 1,
    padding: "8px 10px",
    border: "1px solid #d0d7e2",
    borderRadius: 5,
    fontSize: 14,
  },
  addInputSm: {
    width: 160,
    padding: "8px 10px",
    border: "1px solid #d0d7e2",
    borderRadius: 5,
    fontSize: 14,
  },
  addActions: {
    display: "flex",
    gap: 8,
    marginTop: 8,
  },
  saveBtn: {
    padding: "8px 20px",
    background: "#0d2b5e",
    color: "#fff",
    border: "none",
    borderRadius: 5,
    cursor: "pointer",
    fontWeight: 600,
  },
  cancelBtn: {
    padding: "8px 20px",
    background: "#fff",
    color: "#444",
    border: "1px solid #c0c7d4",
    borderRadius: 5,
    cursor: "pointer",
  },
  emptyBox: {
    padding: 20,
    textAlign: "center",
    color: "#777",
    background: "#fafbfc",
    borderRadius: 8,
  },
  tableWrap: {
    overflowX: "auto",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
    fontSize: 14,
  },
  th: {
    textAlign: "left",
    padding: "10px 12px",
    background: "#f0f4ff",
    color: "#0d2b5e",
    borderBottom: "2px solid #d0d7e2",
    fontWeight: 600,
    whiteSpace: "nowrap",
  },
  tr: {
    borderBottom: "1px solid #eef2f7",
  },
  td: {
    padding: "10px 12px",
    verticalAlign: "middle",
  },
  existsBadge: {
    display: "inline-block",
    padding: "3px 10px",
    borderRadius: 12,
    fontSize: 12,
    fontWeight: 600,
  },
  deleteBtn: {
    background: "transparent",
    border: "none",
    cursor: "pointer",
    color: "#b03a2e",
    fontSize: 16,
    padding: 4,
  },
  calcArea: {
    display: "flex",
    flexDirection: "column",
    gap: 12,
  },
  calcDesc: {
    color: "#444",
    fontSize: 14,
    margin: 0,
  },
  calcBtn: {
    padding: "12px 24px",
    background: "#0d2b5e",
    color: "#fff",
    border: "none",
    borderRadius: 8,
    fontSize: 16,
    fontWeight: 600,
    cursor: "pointer",
    alignSelf: "flex-start",
  },
  calcHint: {
    color: "#888",
    fontSize: 13,
    marginTop: 6,
  },
  calcForm: {
    background: "#f5f8ff",
    border: "1px solid #c0d0ec",
    borderRadius: 10,
    padding: 20,
  },
  calcFormHead: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 16,
  },
  calcFormTitle: {
    margin: 0,
    fontSize: 17,
    fontWeight: 600,
    color: "#0d2b5e",
  },
  calcItem: {
    border: "1px solid #d0d7e2",
    borderRadius: 8,
    padding: 14,
    marginBottom: 12,
    background: "#fff",
  },
  calcItemHead: {
    marginBottom: 10,
    borderBottom: "1px solid #eef2f7",
    paddingBottom: 8,
  },
  calcItemName: {
    fontSize: 15,
    fontWeight: 600,
    color: "#0d2b5e",
  },
  calcGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(2, 1fr)",
    gap: 10,
  },
  calcLabel: {
    display: "flex",
    flexDirection: "column",
    gap: 4,
    fontSize: 12,
    color: "#555",
  },
  calcLabelReq: {
    color: "#b03a2e",
    marginLeft: 2,
  },
  calcInput: {
    padding: "8px 10px",
    border: "1px solid #d0d7e2",
    borderRadius: 5,
    fontSize: 14,
    background: "#fff",
  },
  calcInputSm: {
    padding: "6px 8px",
    border: "1px solid #d0d7e2",
    borderRadius: 5,
    fontSize: 14,
    width: 70,
    background: "#fff",
  },
  calcSelect: {
    padding: "8px 10px",
    border: "1px solid #d0d7e2",
    borderRadius: 5,
    fontSize: 14,
    background: "#fff",
  },
  calcActions: {
    display: "flex",
    gap: 10,
    marginTop: 12,
    paddingTop: 8,
    borderTop: "1px solid #eef2f7",
  },
  calcSubmitBtn: {
    padding: "10px 24px",
    background: "#0d2b5e",
    color: "#fff",
    border: "none",
    borderRadius: 6,
    fontSize: 15,
    fontWeight: 600,
    cursor: "pointer",
  },
  calcNote: {
    marginTop: 12,
    padding: 10,
    background: "#fff8e1",
    borderRadius: 6,
    fontSize: 12,
    color: "#6d5200",
  },
};

// styles 객체 선언이 끝난 뒤에 다른 스타일을 참조하는 항목을 추가한다 (초기화 전 접근 방지)
styles.thWidth = { ...styles.th, width: 50 };
styles.tdWidth = { ...styles.td, width: 50, textAlign: "center" };
styles.calcLabelSm = { ...styles.calcLabel, fontSize: 12 };
styles.calcLabelWide = { ...styles.calcLabel, gridColumn: "1 / -1" };
styles.calcInputWide = { ...styles.calcInput, width: "100%" };
