import React, { useState } from "react";
import { api } from "./api/client";
import SearchForm from "./components/SearchForm";
import CompareScreen from "./components/CompareScreen";
import SummaryScreen from "./components/SummaryScreen";

export default function App() {
  const [screen, setScreen] = useState("search"); // search | compare | summary
  const [sessionId, setSessionId] = useState(null);
  const [session, setSession] = useState(null);
  const [exportData, setExportData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const reset = () => {
    setScreen("search");
    setSessionId(null);
    setSession(null);
    setExportData(null);
    setError(null);
  };

  const handleCreateSession = async (data) => {
    setLoading(true);
    setError(null);
    try {
      const created = await api.createSession(data);
      setSessionId(created.id);
      setSession(created);
      setScreen("compare");
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCalcAndShow = async (sessionId, resultsData) => {
    setLoading(true);
    setError(null);
    try {
      await api.calcResults(sessionId, resultsData);
      const exportData = await api.getExport(sessionId);
      setExportData(exportData);
      setScreen("summary");
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.root}>
      <header style={styles.header}>
        <h1 style={styles.title}>🏠 숙소 추천 에이전트</h1>
        <p style={styles.subtitle}>
          치안까지 비교하는 숙소 비교 · {session ? `세션 #${session.id}` : "초기 화면"}
        </p>
        {sessionId && (
          <button style={styles.resetBtn} onClick={reset}>
            새 비교 시작하기
          </button>
        )}
      </header>

      {error && (
        <div style={styles.errorBox}>
          <strong>에러</strong> {error}
        </div>
      )}

      {loading && <div style={styles.loading}>처리 중…</div>}

      {screen === "search" && (
        <SearchForm onSubmit={handleCreateSession} loading={loading} />
      )}
      {screen === "compare" && sessionId && (
        <CompareScreen
          sessionId={sessionId}
          onCalcAndShow={handleCalcAndShow}
          loading={loading}
          reset={reset}
        />
      )}
      {screen === "summary" && exportData && (
        <SummaryScreen data={exportData} reset={reset} />
      )}
    </div>
  );
}

const styles = {
  root: {
    maxWidth: 900,
    margin: "0 auto",
    padding: "24px 16px",
    fontFamily: "'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif",
    color: "#1a1a1a",
    backgroundColor: "#f7f8fa",
    minHeight: "100vh",
  },
  header: {
    textAlign: "center",
    marginBottom: 28,
    paddingBottom: 20,
    borderBottom: "1px solid #e0e4eb",
  },
  title: {
    margin: 0,
    fontSize: 26,
    fontWeight: 700,
    color: "#0d2b5e",
  },
  subtitle: {
    margin: "6px 0 14px",
    color: "#555",
    fontSize: 14,
  },
  resetBtn: {
    marginTop: 8,
    padding: "8px 18px",
    borderRadius: 6,
    border: "1px solid #c0c7d4",
    background: "#fff",
    cursor: "pointer",
    fontSize: 14,
  },
  errorBox: {
    background: "#fee9e7",
    color: "#b03a2e",
    padding: "12px 16px",
    borderRadius: 8,
    marginBottom: 16,
    fontSize: 14,
  },
  loading: {
    textAlign: "center",
    padding: "24px",
    color: "#555",
    fontSize: 15,
  },
};
