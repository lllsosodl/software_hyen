import React from "react";

const GRADE_COLORS = {
  안심: { bg: "#d4edda", color: "#155724" },
  보통: { bg: "#fff3cd", color: "#856404" },
  주의: { bg: "#f8d7da", color: "#721c24" },
  "재확인 필요": { bg: "#e2e3e5", color: "#383d41" },
};

export default function SummaryScreen({ data, reset }) {
  const { table, ranking, conclusions, reconfirm_list, sources, disclaimer } = data;

  return (
    <div style={styles.container}>
      <div style={styles.summaryTop}>
        <h2 style={styles.summaryTitle}>📋 숙소 비교 최종 결과</h2>
        <p style={styles.summarySub}>
          {table.length}개 숙소 비교표 · {ranking.length}개 순위 · AI 에이전트 (v0.1.0 비AI 모드)
        </p>
      </div>

      <section style={styles.section}>
        <h3 style={styles.sectionTitle}>1. 숙소별 비교표</h3>
        {table.length === 0 ? (
          <div style={styles.empty}>비교할 숙소 데이터가 없어요.</div>
        ) : (
          <div style={styles.tableWrap}>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>숙소</th>
                  <th style={styles.th}>가격대</th>
                  <th style={styles.th}>청결</th>
                  <th style={styles.th}>숙소 주변 치안</th>
                  <th style={styles.th}>가는 길 안전</th>
                  <th style={styles.th}>가까운 역 / 도보</th>
                </tr>
              </thead>
              <tbody>
                {table.map((row) => (
                  <tr key={row.name} style={styles.tr}>
                    <td style={styles.tdName}><strong>{row.name}</strong></td>
                    <td style={styles.td}>
                      {row.price_band}
                      {row.price_reconfirm && (
                        <span style={styles.reconfirmTag}>실시간 확인 필요</span>
                      )}
                    </td>
                    <td style={styles.td}>
                      {row.cleanliness}
                      {row.cleanliness_reconfirm && (
                        <span style={styles.reconfirmTag}>근거 불충분</span>
                      )}
                    </td>
                    <td style={styles.tdCenter}>
                      <span
                        style={{
                          ...styles.gradeBadge,
                          background: GRADE_COLORS[row.safety_near_grade]?.bg ?? "#e2e3e5",
                          color: GRADE_COLORS[row.safety_near_grade]?.color ?? "#383d41",
                        }}
                      >
                        {row.safety_near_grade ?? "재확인 필요"}
                      </span>
                      {row.safety_near_reconfirm && (
                        <span style={styles.reconfirmTag}> 재확인</span>
                      )}
                    </td>
                    <td style={styles.tdCenter}>
                      <span
                        style={{
                          ...styles.gradeBadge,
                          background: GRADE_COLORS[row.safety_route_grade]?.bg ?? "#e2e3e5",
                          color: GRADE_COLORS[row.safety_route_grade]?.color ?? "#383d41",
                        }}
                      >
                        {row.safety_route_grade ?? "재확인 필요"}
                      </span>
                      {row.safety_route_reconfirm && (
                        <span style={styles.reconfirmTag}> 재확인</span>
                      )}
                    </td>
                    <td style={styles.td}>
                      {row.station || "—"}
                      {row.walk_minutes != null && ` · 도보 ${row.walk_minutes}분`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {ranking.length > 0 && (
        <section style={styles.section}>
          <h3 style={styles.sectionTitle}>2. 내 상황 맞춤 순위</h3>
          <ol style={styles.rankList}>
            {ranking.map((r) => (
              <li key={r.rank} style={styles.rankItem}>
                <span style={styles.rankNum}>{r.rank}위</span>
                <span style={styles.rankName}>{r.name}</span>
                <span style={styles.rankScore}>
                  {r.total_score}점
                  {r.reason_line && (
                    <span style={styles.rankReason}> — {r.reason_line}</span>
                  )}
                </span>
              </li>
            ))}
          </ol>
          <div style={styles.rankNote}>
            ※ 가는 길 안전이 "주의"인 숙소는 밤늦게 귀가 프로필에서 1위 후보에서 제외돼요.
          </div>
        </section>
      )}

      {conclusions.length > 0 && (
        <section style={styles.section}>
          <h3 style={styles.sectionTitle}>3. 숙소별 한 줄 결론</h3>
          <div style={styles.conclusions}>
            {conclusions.map((c, i) => (
              <div key={i} style={styles.conclusionCard}>
                <strong style={styles.conclusionName}>{c.name}</strong>
                <p style={styles.conclusionText}>{c.conclusion}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      {reconfirm_list.length > 0 && (
        <section style={styles.section}>
          <h3 style={styles.sectionTitle}>4. ⚠️ 재확인 필요 목록</h3>
          <div style={styles.reconfirmBox}>
            {reconfirm_list.map((item, i) => (
              <div key={i} style={styles.reconfirmItem}>
                <strong>{item.숙소}</strong> — {item.항목}
                <span style={styles.reconfirmReason}>{item.사유}</span>
              </div>
            ))}
          </div>
          <p style={styles.reconfirmNote}>
            위 항목은 정보가 부족하거나 오래돼서, 예약 전 직접 재확인하는 걸 권장해요.
          </p>
        </section>
      )}

      {sources.length > 0 && (
        <section style={styles.section}>
          <h3 style={styles.sectionTitle}>5. 📎 근거 출처</h3>
          <div style={styles.sources}>
            {sources.map((s, i) => (
              <div key={i} style={styles.sourceItem}>
                <strong>{s.숙소}</strong> &middot; {s.유형}
                <a
                  style={styles.sourceLink}
                  href={s.출처}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  {s.출처}
                </a>
              </div>
            ))}
          </div>
        </section>
      )}

      <section style={styles.disclaimerSection}>
        <h4 style={styles.disclaimerTitle}>⚖️ 면책 안내</h4>
        <p style={styles.disclaimerText}>{disclaimer}</p>
      </section>

      <div style={styles.actions}>
        <button style={styles.againBtn} onClick={reset}>
          🔄 새 비교 시작하기
        </button>
      </div>
    </div>
  );
}

const styles = {
  container: {
    display: "flex",
    flexDirection: "column",
    gap: 22,
  },
  summaryTop: {
    textAlign: "center",
    padding: "16px 0 10px",
    borderBottom: "2px solid #0d2b5e",
    marginBottom: 4,
  },
  summaryTitle: {
    margin: 0,
    fontSize: 22,
    fontWeight: 700,
    color: "#0d2b5e",
  },
  summarySub: {
    margin: "4px 0 0",
    color: "#666",
    fontSize: 13,
  },
  section: {
    background: "#fff",
    borderRadius: 10,
    padding: 20,
    boxShadow: "0 1px 3px rgba(0,0,0,0.05)",
  },
  sectionTitle: {
    margin: "0 0 14px",
    fontSize: 17,
    fontWeight: 600,
    color: "#0d2b5e",
    borderBottom: "1px solid #e8ecf4",
    paddingBottom: 8,
  },
  empty: {
    padding: 16,
    textAlign: "center",
    color: "#999",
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
    padding: "8px 10px",
    background: "#f0f4ff",
    color: "#0d2b5e",
    borderBottom: "2px solid #d0d7e2",
    fontWeight: 600,
    whiteSpace: "nowrap",
  },
  tr: {
    borderBottom: "1px solid #eef2f7",
  },
  tdName: {
    padding: "8px 10px",
    fontWeight: 600,
    color: "#1a1a1a",
    width: 140,
  },
  td: {
    padding: "8px 10px",
    color: "#333",
  },
  gradeBadge: {
    display: "inline-block",
    padding: "3px 10px",
    borderRadius: 12,
    fontSize: 12,
    fontWeight: 600,
  },
  reconfirmTag: {
    display: "inline-block",
    marginLeft: 4,
    padding: "1px 6px",
    background: "#fff3cd",
    color: "#856404",
    borderRadius: 4,
    fontSize: 11,
    fontWeight: 600,
  },
  rankList: {
    listStyle: "none",
    padding: 0,
    margin: 0,
    display: "flex",
    flexDirection: "column",
    gap: 8,
  },
  rankItem: {
    display: "flex",
    alignItems: "baseline",
    gap: 8,
    padding: "10px 12px",
    background: "#f5f8ff",
    borderRadius: 8,
    border: "1px solid #d0d7e2",
  },
  rankNum: {
    background: "#0d2b5e",
    color: "#fff",
    padding: "2px 10px",
    borderRadius: 12,
    fontSize: 13,
    fontWeight: 700,
    minWidth: 44,
    textAlign: "center",
  },
  rankName: {
    fontWeight: 600,
    fontSize: 15,
    flex: 1,
  },
  rankScore: {
    color: "#0d2b5e",
    fontWeight: 600,
    fontSize: 14,
  },
  rankReason: {
    color: "#666",
    fontSize: 13,
    fontWeight: 400,
  },
  rankNote: {
    marginTop: 10,
    fontSize: 12,
    color: "#777",
    padding: 8,
    background: "#fff8e1",
    borderRadius: 6,
  },
  conclusions: {
    display: "flex",
    flexDirection: "column",
    gap: 8,
  },
  conclusionCard: {
    padding: "10px 14px",
    background: "#f5f8ff",
    borderRadius: 8,
    border: "1px solid #d0d7e2",
  },
  conclusionName: {
    color: "#0d2b5e",
    fontSize: 14,
    display: "block",
    marginBottom: 4,
  },
  conclusionText: {
    margin: 0,
    color: "#333",
    fontSize: 14,
    lineHeight: 1.5,
  },
  reconfirmBox: {
    background: "#fff8e1",
    border: "1px solid #f0d58c",
    borderRadius: 8,
    padding: 12,
  },
  reconfirmItem: {
    padding: "6px 0",
    fontSize: 14,
    color: "#6d5200",
    borderBottom: "1px solid #f0e4c8",
  },
  reconfirmReason: {
    display: "block",
    fontSize: 12,
    color: "#8a6d00",
    marginTop: 2,
  },
  reconfirmNote: {
    marginTop: 8,
    fontSize: 12,
    color: "#8a6d00",
  },
  sources: {
    display: "flex",
    flexDirection: "column",
    gap: 6,
  },
  sourceItem: {
    padding: "6px 0",
    fontSize: 13,
    color: "#333",
    borderBottom: "1px solid #eef2f7",
  },
  sourceLink: {
    color: "#0d2b5e",
    textDecoration: "underline",
    fontSize: 12,
  },
  disclaimerSection: {
    background: "#fef3e2",
    border: "1px solid #f0c88a",
    borderRadius: 8,
    padding: 14,
  },
  disclaimerTitle: {
    margin: "0 0 6px",
    fontSize: 13,
    fontWeight: 600,
    color: "#8a5a00",
  },
  disclaimerText: {
    margin: 0,
    fontSize: 13,
    color: "#6d4a00",
    lineHeight: 1.5,
  },
  actions: {
    display: "flex",
    justifyContent: "center",
    paddingTop: 8,
  },
  againBtn: {
    padding: "10px 28px",
    background: "#0d2b5e",
    color: "#fff",
    border: "none",
    borderRadius: 8,
    fontSize: 15,
    fontWeight: 600,
    cursor: "pointer",
  },
};

// styles 객체 선언이 끝난 뒤에 다른 스타일을 참조하는 항목을 추가한다 (초기화 전 접근 방지)
styles.tdCenter = { ...styles.td, textAlign: "center" };
