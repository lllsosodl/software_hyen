import React, { useState } from "react";
import { api } from "../api/client";

export default function SearchForm({ onSubmit, loading }) {
  const [region, setRegion] = useState("");
  const [budget_str, setBudgetStr] = useState("");
  const [budget_amount, setBudgetAmount] = useState("");
  const [situation, setSituation] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!region.trim() || !budget_str.trim()) return;
    onSubmit({
      region: region.trim(),
      budget_str: budget_str.trim(),
      budget_amount: budget_amount ? parseInt(budget_amount, 10) : undefined,
      situation: situation.trim() || undefined,
    });
  };

  return (
    <div style={styles.card}>
      <h2 style={styles.cardTitle}>비교 조건 입력</h2>
      <form onSubmit={handleSubmit}>
        <div style={styles.field}>
          <label style={styles.label}>
            <strong>여행 지역 *</strong>
            <span style={styles.labelHint}>예: 오사카 난바, 후쿠오카 하카타역 근처</span>
          </label>
          <input
            style={styles.input}
            value={region}
            onChange={(e) => setRegion(e.target.value)}
            placeholder="예: 오사카 난바"
            required
          />
        </div>

        <div style={styles.field}>
          <label style={styles.label}>
            <strong>1박 예산 *</strong>
            <span style={styles.labelHint}>예: 10만 원 이하, 30만원</span>
          </label>
          <input
            style={styles.input}
            value={budget_str}
            onChange={(e) => setBudgetStr(e.target.value)}
            placeholder="예: 10만 원 이하, 30만원"
            required
          />
        </div>

        <div style={styles.field}>
          <label style={styles.label}>
            <strong>예산 금액 (원, 선택)</strong>
            <span style={styles.labelHint}>자동 점수 계산용 — 비워두면 recalculate 가능</span>
          </label>
          <input
            style={styles.input}
            type="number"
            value={budget_amount}
            onChange={(e) => setBudgetAmount(e.target.value)}
            placeholder="예: 100000"
            min={0}
          />
        </div>

        <div style={styles.field}>
          <label style={styles.label}>
            <strong>내 상황 (선택)</strong>
            <span style={styles.labelHint}>
              예: "혼자 간다, 밤늦게 귀가한다" — 위치가 자동 반영됨
            </span>
          </label>
          <textarea
            style={styles.textarea}
            value={situation}
            onChange={(e) => setSituation(e.target.value)}
            placeholder="예: 혼자 간다, 밤늦게 귀가한다"
            rows={2}
          />
        </div>

        <button
          type="submit"
          style={{
            ...styles.submitBtn,
            opacity: loading ? 0.6 : 1,
            pointerEvents: loading ? "none" : "auto",
          }}
          disabled={loading}
        >
          {loading ? "처리 중…" : "비교 시작하기"}
        </button>
      </form>

      <div style={styles.hintBox}>
        <strong>💡 사용 예시</strong>
        <ul>
          <li>
            <code>오사카 난바, 1박 10만 원 이하 숙소 찾아줘</code>
          </li>
          <li>
            <code>후쿠오카 하카타역 근처 혼자 묵을 곳, 밤늦게 들어올 거야</code>
          </li>
        </ul>
        <p style={styles.note}>
          실제 발화는 백엔드 AI 파트에서 처리. 지금은 수동 입력으로 비교 결과를
          직접 만들어볼 수 있어요.
        </p>
      </div>
    </div>
  );
}

const styles = {
  card: {
    background: "#fff",
    borderRadius: 12,
    padding: 28,
    boxShadow: "0 1px 4px rgba(0,0,0,0.06)",
  },
  cardTitle: {
    margin: "0 0 20px",
    fontSize: 20,
    fontWeight: 700,
    color: "#0d2b5e",
  },
  field: {
    marginBottom: 16,
  },
  row: {
    display: "flex",
    gap: 12,
  },
  label: {
    display: "block",
    marginBottom: 6,
    fontSize: 14,
  },
  labelHint: {
    display: "block",
    color: "#777",
    fontSize: 12,
    marginTop: 2,
  },
  input: {
    width: "100%",
    padding: "10px 12px",
    border: "1px solid #d0d7e2",
    borderRadius: 6,
    fontSize: 15,
    boxSizing: "border-box",
    background: "#fff",
  },
  textarea: {
    width: "100%",
    padding: "10px 12px",
    border: "1px solid #d0d7e2",
    borderRadius: 6,
    fontSize: 15,
    boxSizing: "border-box",
    resize: "vertical",
    background: "#fff",
  },
  submitBtn: {
    width: "100%",
    padding: "12px",
    background: "#0d2b5e",
    color: "#fff",
    border: "none",
    borderRadius: 8,
    fontSize: 16,
    fontWeight: 600,
    cursor: "pointer",
    marginTop: 4,
  },
  hintBox: {
    marginTop: 20,
    padding: "14px 16px",
    background: "#f0f4ff",
    borderRadius: 8,
    fontSize: 13,
    color: "#1a3a6e",
  },
  note: {
    marginTop: 8,
    color: "#555",
    fontSize: 12,
  },
};
