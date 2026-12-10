import React from "react";

const GRADE_COLORS = {
  안심: { bg: "#d4edda", color: "#155724" },
  보통: { bg: "#fff3cd", color: "#856404" },
  주의: { bg: "#f8d7da", color: "#721c24" },
  "재확인 필요": { bg: "#e2e3e5", color: "#383d41" },
};

export default function SummaryScreen({ data, reset }) {
  const { table, ranking } = data;

  return (
    <div style={styles.container}>
      <div style={styles.top}>
        <h2 style={styles.title}>📋 숙소 비교 최종 결과</h2>
        <p style={styles.sub}>{table.length}개 숙소 · {ranking.length}개 순위</p>
      </div>

      <section style={styles.card}>
        <h3 style={styles.h}>1. 숙소별 비교표</h3>
        {table.length === 0 ? (
          <div style={styles.empty}>데이터 없음</div>
        ) : (
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>숙소</th>
                <th style={styles.th}>가격대</th>
                <th style={styles.th}>청결</th>
                <th style={{ ...styles.th, textAlign: "center" }}>주변 치안</th>
                <th style={{ ...styles.th, textAlign: "center" }}>가는 길</th>
              </tr>
            </thead>
            <tbody>
              {table.map((row) => (
                <tr key={row.name} style={styles.tr}>
                  <td style={styles.tdName}><strong>{row.name}</strong></td>
                  <td style={styles.td}>{row.price_band}</td>
                  <td style={styles.td}>{row.cleanliness}</td>
                  <td style={styles.tdCenter}>
                    <span style={{ ...styles.badge, background: GRADE_COLORS[row.safety_near_grade]?.bg ?? "#e2e3e5", color: GRADE_COLORS[row.safety_near_grade]?.color ?? "#383d41" }}>
                      {row.safety_near_grade ?? "재확인 필요"}
                    </span>
                  </td>
                  <td style={styles.tdCenter}>
                    <span style={{ ...styles.badge, background: GRADE_COLORS[row.safety_route_grade]?.bg ?? "#e2e3e5", color: GRADE_COLORS[row.safety_route_grade]?.color ?? "#383d41" }}>
                      {row.safety_route_grade ?? "재확인 필요"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      {ranking.length > 0 && (
        <section style={styles.card}>
          <h3 style={styles.h}>2. 내 상황 맞춤 순위</h3>
          <ol style={styles.rankList}>
            {ranking.map((r) => (
              <li key={r.rank} style={styles.rankItem}>
                <span style={styles.rankNum}>{r.rank}위</span>
                <span style={styles.rankName}>{r.name}</span>
                <span style={styles.rankScore}>{r.total_score}점</span>
              </li>
            ))}
          </ol>
        </section>
      )}

      <div style={styles.disclaimerCard}>
        <p style={styles.disclaimerText}>{data.disclaimer || "이 비교표·치안 등급은 공개 정보를 정리한 참고용이며, 안전을 보증하지 않습니다. 예약·결제·실시간 가격 확인은 사용자가 예약 앱에서 직접 하세요."}</p>
      </div>

      <div style={styles.actions}>
        <button style={styles.againBtn} onClick={reset}>🔄 새 비교 시작하기</button>
      </div>
    </div>
  );
}

const styles = {
  container: { display: "flex", flexDirection: "column", gap: 14 },
  top: { textAlign: "center", padding: "12px 0 6px", borderBottom: "2px solid #0d2b5e" },
  title: { margin: 0, fontSize: 19, fontWeight: 700, color: "#0d2b5e" },
  sub: { margin: "3px 0 0", color: "#666", fontSize: 12 },
  card: { background: "#fff", borderRadius: 9, padding: 14, boxShadow: "0 1px 3px rgba(0,0,0,0.05)" },
  h: { margin: "0 0 10px", fontSize: 15, fontWeight: 600, color: "#0d2b5e", borderBottom: "1px solid #e8ecf4", paddingBottom: 5 },
  empty: { padding: 10, textAlign: "center", color: "#999", background: "#fafbfc", borderRadius: 7 },
  table: { width: "100%", borderCollapse: "collapse", fontSize: 12 },
  th: { textAlign: "left", padding: "5px 7px", background: "#f0f4ff", color: "#0d2b5e", borderBottom: "2px solid #d0d7e2", fontWeight: 600 },
  tr: { borderBottom: "1px solid #eef2f7" },
  tdName: { padding: "5px 7px", fontWeight: 600 },
  td: { padding: "5px 7px", color: "#333" },
  tdCenter: { ...styles.td, textAlign: "center" },
  badge: { display: "inline-block", padding: "1px 7px", borderRadius: 9, fontSize: 10, fontWeight: 600 },
  rankList: { listStyle: "none", padding: 0, margin: 0, display: "flex", flexDirection: "column", gap: 5 },
  rankItem: { display: "flex", alignItems: "baseline", gap: 5, padding: "6px 9px", background: "#f5f8ff", borderRadius: 5, border: "1px solid #d0d7e2" },
  rankNum: { background: "#0d2b5e", color: "#fff", padding: "1px 7px", borderRadius: 9, fontSize: 11, fontWeight: 700, minWidth: 32, textAlign: "center" },
  rankName: { fontWeight: 600, fontSize: 13, flex: 1 },
  rankScore: { color: "#0d2b5e", fontWeight: 600, fontSize: 12 },
  disclaimerCard: { background: "#fef3e2", border: "1px solid #f0c88a", borderRadius: 7, padding: 10 },
  disclaimerText: { margin: 0, fontSize: 11, color: "#6d4a00", lineHeight: 1.45 },
  actions: { display: "flex", justifyContent: "center", paddingTop: 4 },
  againBtn: { padding: "7px 22px", background: "#0d2b5e", color: "#fff", border: "none", borderRadius: 7, fontSize: 13, fontWeight: 600, cursor: "pointer" },
};
