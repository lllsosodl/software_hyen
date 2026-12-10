import React, { useState } from "react";

export default function CompareScreen({ sessionId, onCalcAndShow, loading, accommodations = [], onNamesAdded }) {
  const [inputMode, setInputMode] = useState("list");
  const [nameInput, setNameInput] = useState("");
  const [saving, setSaving] = useState(false);

  const handleAddNames = async () => {
    const raw = nameInput.split(/[\n,，、\s]+/).map((n) => n.trim()).filter(Boolean);
    if (raw.length === 0) return;
    setSaving(true);
    try {
      await onNamesAdded(raw);
      setNameInput("");
      setInputMode("list");
    } catch (err) {
      alert("추가 중 오류: " + err.message);
    } finally {
      setSaving(false);
    }
  };

  if (inputMode === "add-name") {
    return (
      <div style={styles.container}>
        <div style={styles.card}>
          <h2 style={styles.title}>📌 숙박시설 이름 입력</h2>
          <p style={styles.desc}>줄바꿈이나 쉼표로 구분해서 여러 개를 한 번에 입력할 수 있어요.</p>
          <textarea
            style={styles.textarea}
            value={nameInput}
            onChange={(e) => setNameInput(e.target.value)}
            placeholder={"예:\n교토 브릿지 호텔\n호텔 그랑비아 교토"}
            rows={5}
          />
          <div style={styles.btnRow}>
            <button style={styles.primaryBtn} onClick={handleAddNames} disabled={saving || !nameInput.trim()}>
              {saving ? "추가 중…" : "추가"}
            </button>
            <button style={styles.cancelBtn} onClick={() => setInputMode("list")}>취소</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <div style={styles.cardHead}>
          <h2 style={styles.title}>📌 숙박시설 ({accommodations.length}곳)</h2>
          <div style={styles.cardActions}>
            <button style={styles.primaryBtn} onClick={() => setInputMode("add-name")}>
              ✏️ 이름 추가
            </button>
          </div>
        </div>
        {accommodations.length === 0 ? (
          <div style={styles.emptyBox}><strong>"이름 추가"</strong> 버튼으로 숙박시설 이름을 먼저 넣어주세요.<br />예: <code>교토 브릿지 호텔</code></div>
        ) : (
          <div style={styles.list}>
            {accommodations.map((a) => (
              <div key={a.id} style={styles.nameRow}>
                <span>{a.id}.</span>
                <strong>{a.name}</strong>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

const styles = {
  container: { display: "flex", flexDirection: "column", gap: 14 },
  card: { background: "#fff", borderRadius: 12, padding: 20, boxShadow: "0 1px 4px rgba(0,0,0,0.06)" },
  cardHead: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14 },
  title: { margin: 0, fontSize: 18, fontWeight: 600, color: "#0d2b5e" },
  cardActions: { display: "flex", gap: 8 },
  primaryBtn: { padding: "9px 18px", background: "#0d2b5e", color: "#fff", border: "none", borderRadius: 7, fontSize: 14, fontWeight: 600, cursor: "pointer" },
  cancelBtn: { padding: "9px 18px", background: "#fff", color: "#444", border: "1px solid #c0c7d4", borderRadius: 7, fontSize: 14, cursor: "pointer" },
  textarea: { width: "100%", padding: "12px", border: "1px solid #d0d7e2", borderRadius: 8, fontSize: 14, boxSizing: "border-box", resize: "vertical", background: "#fff" },
  btnRow: { display: "flex", gap: 8, marginTop: 8 },
  emptyBox: { padding: 20, textAlign: "center", color: "#555", background: "#fafbfc", borderRadius: 8 },
  list: { display: "flex", flexDirection: "column", gap: 6 },
  nameRow: { padding: "8px 12px", background: "#f5f8ff", border: "1px solid #d0d7e2", borderRadius: 6, display: "flex", alignItems: "baseline", gap: 6 },
};
