import React, { useState, useMemo } from "react";

/* ============================================================
   Workout Energy System — v1
   Mechanical Work · Exercise Calories · Nutrition Planner
   แนวคิดอ้างอิง: Steve Palladino / Exercise Physiology
   ============================================================ */

const FONTS = `
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&family=Sarabun:wght@400;500;600;700&display=swap');
`;

const C = {
  bg: "#EDF0F3",
  card: "#FFFFFF",
  ink: "#17263B",
  sub: "#5B6B80",
  line: "#D8DEE6",
  bike: "#0E6E93",
  bikeSoft: "#E1F0F6",
  run: "#D97A0B",
  runSoft: "#FCF0DD",
  total: "#17263B",
  green: "#2F7A4D",
  greenSoft: "#E4F1E8",
  red: "#B3402A",
};

const num = (v) => {
  const n = parseFloat(v);
  return isNaN(n) ? 0 : n;
};
const fmt = (n, d = 0) =>
  isFinite(n) ? n.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }) : "–";

/* ---------- primitives ---------- */

const Label = ({ children }) => (
  <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 11, letterSpacing: "0.08em", textTransform: "uppercase", color: C.sub, marginBottom: 6 }}>
    {children}
  </div>
);

const Field = ({ label, value, onChange, unit, step = "any", width }) => (
  <label style={{ display: "block", width: width || "auto", flex: width ? "none" : 1, minWidth: 110 }}>
    <Label>{label}</Label>
    <div style={{ display: "flex", alignItems: "center", border: `1.5px solid ${C.line}`, borderRadius: 8, background: "#FBFCFD", overflow: "hidden" }}>
      <input
        type="number"
        step={step}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        style={{
          width: "100%", border: "none", outline: "none", background: "transparent",
          padding: "9px 10px", fontFamily: "'IBM Plex Mono', monospace", fontSize: 15, color: C.ink,
        }}
      />
      {unit && (
        <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 11, color: C.sub, padding: "0 10px", whiteSpace: "nowrap", borderLeft: `1px solid ${C.line}`, alignSelf: "stretch", display: "flex", alignItems: "center", background: "#F3F5F8" }}>
          {unit}
        </span>
      )}
    </div>
  </label>
);

const Toggle = ({ options, value, onChange, accent = C.ink }) => (
  <div style={{ display: "inline-flex", border: `1.5px solid ${C.line}`, borderRadius: 8, overflow: "hidden", background: "#FBFCFD" }}>
    {options.map((o) => (
      <button
        key={o.value}
        onClick={() => onChange(o.value)}
        style={{
          padding: "7px 14px", border: "none", cursor: "pointer",
          fontFamily: "'Sarabun', sans-serif", fontSize: 13, fontWeight: 600,
          background: value === o.value ? accent : "transparent",
          color: value === o.value ? "#fff" : C.sub,
          transition: "background 0.15s",
        }}
      >
        {o.label}
      </button>
    ))}
  </div>
);

const Card = ({ title, tag, accent, children, style }) => (
  <section style={{ background: C.card, borderRadius: 14, border: `1px solid ${C.line}`, boxShadow: "0 1px 3px rgba(23,38,59,0.06)", overflow: "hidden", ...style }}>
    {title && (
      <header style={{ display: "flex", alignItems: "baseline", gap: 10, padding: "14px 18px 0" }}>
        <span style={{ width: 10, height: 10, borderRadius: 3, background: accent || C.ink, transform: "translateY(-1px)" }} />
        <h2 style={{ margin: 0, fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 22, letterSpacing: "0.02em", color: C.ink, textTransform: "uppercase" }}>
          {title}
        </h2>
        {tag && <span style={{ fontFamily: "'Sarabun', sans-serif", fontSize: 12.5, color: C.sub }}>{tag}</span>}
      </header>
    )}
    <div style={{ padding: 18 }}>{children}</div>
  </section>
);

const Big = ({ value, unit, label, accent }) => (
  <div>
    <Label>{label}</Label>
    <div style={{ display: "flex", alignItems: "baseline", gap: 6 }}>
      <span style={{ fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 44, lineHeight: 1, color: accent || C.ink, fontVariantNumeric: "tabular-nums" }}>
        {value}
      </span>
      <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 12, color: C.sub }}>{unit}</span>
    </div>
  </div>
);

const SplitBar = ({ a, b }) => {
  const total = a + b;
  const pa = total > 0 ? (a / total) * 100 : 50;
  return (
    <div style={{ height: 14, borderRadius: 7, overflow: "hidden", display: "flex", background: C.line, marginTop: 10 }}>
      <div style={{ width: `${pa}%`, background: C.bike, transition: "width 0.4s ease" }} />
      <div style={{ flex: 1, background: C.run, transition: "width 0.4s ease" }} />
    </div>
  );
};

/* ---------- app ---------- */

export default function WorkoutEnergySystem() {
  /* constants */
  const [ge, setGe] = useState("0.25");
  const [de, setDe] = useState("0.30");
  const [quickBike, setQuickBike] = useState(false);

  /* bike */
  const [bikePower, setBikePower] = useState("200");
  const [bikeDurMin, setBikeDurMin] = useState("44.7");

  /* run */
  const [runMethod, setRunMethod] = useState("A");
  const [runWorkIn, setRunWorkIn] = useState("673");
  const [runDurMin, setRunDurMin] = useState("60");
  const [runDist, setRunDist] = useState("10000");
  const [strydWt, setStrydWt] = useState("68");
  const [reMode, setReMode] = useState("auto"); // auto = from pace+power
  const [reManual, setReManual] = useState("1.01");
  const [paceMin, setPaceMin] = useState("5");
  const [paceSec, setPaceSec] = useState("30");
  const [runPower, setRunPower] = useState("205");

  /* nutrition */
  const [bodyWt, setBodyWt] = useState("68");
  const [trainType, setTrainType] = useState("Brick");
  const [goal, setGoal] = useState("Maintenance");

  const calc = useMemo(() => {
    const GE = num(ge) || 0.25;
    const DE = num(de) || 0.30;

    // --- bike ---
    const bikeWork = (num(bikePower) * num(bikeDurMin) * 60) / 1000; // kJ
    const bikeCal = quickBike ? bikeWork : bikeWork / (GE * 4.184);

    // --- run ---
    const pace = num(paceMin) * 60 + num(paceSec); // sec/km
    const speed = pace > 0 ? 1000 / pace : 0; // m/s
    const ppkg = num(strydWt) > 0 ? num(runPower) / num(strydWt) : 0;
    const reAuto = ppkg > 0 ? speed / ppkg : 0;
    const RE = reMode === "auto" ? reAuto : num(reManual);

    let runWork = 0;
    if (runMethod === "A") {
      runWork = num(runWorkIn);
    } else {
      runWork = RE > 0 ? (num(runDist) * num(strydWt)) / RE / 1000 : 0; // kJ
    }
    const runCal = runWork / (DE * 4.184);

    const totalWork = bikeWork + runWork;
    const totalCal = bikeCal + runCal;
    const totalDurMin = num(bikeDurMin) + num(runDurMin);

    // --- nutrition ---
    const wt = num(bodyWt);
    const carbRanges = { Easy: [3, 4], Long: [5, 7], Workout: [4, 6], Brick: [5, 7], Race: [7, 10] };
    const [cLo, cHi] = carbRanges[trainType] || [3, 4];
    let carbGkg, protGkg, fatGkg;
    if (goal === "Fat Loss") { carbGkg = cLo; protGkg = 2.2; fatGkg = 0.6; }
    else if (goal === "Performance") { carbGkg = cHi; protGkg = 2.0; fatGkg = 0.8; }
    else { carbGkg = (cLo + cHi) / 2; protGkg = 2.1; fatGkg = 0.7; }

    const protG = protGkg * wt;
    const fatG = fatGkg * wt;
    const carbG = carbGkg * wt;
    const dayKcal = protG * 4 + carbG * 4 + fatG * 9;

    // --- fueling ---
    let during, duringNote;
    if (totalDurMin < 90) { during = "ไม่บังคับ (Optional)"; duringNote = "เซสชันสั้นกว่า 90 นาที — น้ำเปล่าเพียงพอ เติมคาร์บได้ถ้าต้องการซ้อมระบบย่อย"; }
    else if (totalDurMin <= 150) { during = "30–60 g คาร์บ/ชม."; duringNote = "เซสชัน 90–150 นาที"; }
    else { during = "60–90 g คาร์บ/ชม."; duringNote = "เซสชันเกิน 150 นาที — ควรผสมกลูโคส + ฟรุกโตส"; }

    const recCarbLo = 1.0 * wt, recCarbHi = 1.2 * wt;

    return {
      GE, DE, bikeWork, bikeCal, runWork, runCal, totalWork, totalCal, totalDurMin,
      speed, ppkg, reAuto, RE,
      cLo, cHi, carbGkg, protGkg, fatGkg, protG, fatG, carbG, dayKcal,
      during, duringNote, recCarbLo, recCarbHi,
    };
  }, [ge, de, quickBike, bikePower, bikeDurMin, runMethod, runWorkIn, runDurMin, runDist, strydWt, reMode, reManual, paceMin, paceSec, runPower, bodyWt, trainType, goal]);

  const flowStep = (label, detail, accent) => (
    <div style={{ display: "flex", gap: 12, alignItems: "stretch" }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", width: 14 }}>
        <span style={{ width: 12, height: 12, borderRadius: "50%", background: accent, border: "3px solid #fff", boxShadow: `0 0 0 1.5px ${accent}` }} />
        <span style={{ flex: 1, width: 2, background: C.line, marginTop: 2 }} />
      </div>
      <div style={{ paddingBottom: 16 }}>
        <div style={{ fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 17, textTransform: "uppercase", letterSpacing: "0.04em", color: C.ink }}>{label}</div>
        <div style={{ fontFamily: "'Sarabun', sans-serif", fontSize: 13.5, color: C.sub, lineHeight: 1.5 }}>{detail}</div>
      </div>
    </div>
  );

  return (
    <div style={{ minHeight: "100vh", background: C.bg, fontFamily: "'Sarabun', sans-serif", color: C.ink }}>
      <style>{FONTS}</style>

      {/* header */}
      <header style={{ background: C.ink, color: "#fff", padding: "22px 22px 20px" }}>
        <div style={{ maxWidth: 1080, margin: "0 auto", display: "flex", flexWrap: "wrap", alignItems: "flex-end", gap: 16, justifyContent: "space-between" }}>
          <div>
            <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 11, letterSpacing: "0.14em", color: "#8FA3BC", textTransform: "uppercase" }}>
              kJ → kcal → g/kg
            </div>
            <h1 style={{ margin: "2px 0 0", fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 38, letterSpacing: "0.02em", textTransform: "uppercase", lineHeight: 1 }}>
              Workout Energy System
            </h1>
            <div style={{ fontSize: 13, color: "#B7C4D4", marginTop: 4 }}>
              งานกล · แคลอรีจากการออกกำลัง · แผนโภชนาการ — อ้างอิงแนวคิด Palladino
            </div>
          </div>
          <div style={{ display: "flex", gap: 18, fontFamily: "'IBM Plex Mono', monospace", fontSize: 11, color: "#8FA3BC" }}>
            <span>GE {fmt(calc.GE, 2)}</span>
            <span>DE {fmt(calc.DE, 2)}</span>
            <span>1 kcal = 4.184 kJ</span>
          </div>
        </div>
      </header>

      <main style={{ maxWidth: 1080, margin: "0 auto", padding: "20px 16px 60px", display: "grid", gap: 16 }}>

        {/* ===== inputs ===== */}
        <div style={{ display: "grid", gap: 16, gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))" }}>

          {/* bike */}
          <Card title="Cycling" tag="Power meter" accent={C.bike}>
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
              <Field label="Average Power" unit="W" value={bikePower} onChange={setBikePower} />
              <Field label="Duration" unit="min" value={bikeDurMin} onChange={setBikeDurMin} />
            </div>
            <div style={{ marginTop: 14, display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 10 }}>
              <Toggle
                accent={C.bike}
                value={quickBike ? "quick" : "ge"}
                onChange={(v) => setQuickBike(v === "quick")}
                options={[
                  { value: "ge", label: "Gross Efficiency" },
                  { value: "quick", label: "Quick: kcal ≈ kJ" },
                ]}
              />
              {!quickBike && <Field label="GE" value={ge} onChange={setGe} width={110} step="0.01" />}
            </div>
            <div style={{ marginTop: 14, padding: "10px 12px", background: C.bikeSoft, borderRadius: 8, display: "flex", gap: 24 }}>
              <Big label="Bike Work" value={fmt(calc.bikeWork)} unit="kJ" accent={C.bike} />
              <Big label="Bike Calories" value={fmt(calc.bikeCal)} unit="kcal" accent={C.bike} />
            </div>
          </Card>

          {/* run */}
          <Card title="Running" tag="Stryd" accent={C.run}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap", marginBottom: 12 }}>
              <Toggle
                accent={C.run}
                value={runMethod}
                onChange={setRunMethod}
                options={[
                  { value: "A", label: "A · Work จากไฟล์" },
                  { value: "B", label: "B · ประมาณจาก RE" },
                ]}
              />
            </div>

            {runMethod === "A" ? (
              <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
                <Field label="Work (จาก Stryd)" unit="kJ" value={runWorkIn} onChange={setRunWorkIn} />
                <Field label="Duration" unit="min" value={runDurMin} onChange={setRunDurMin} />
              </div>
            ) : (
              <>
                <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
                  <Field label="Distance" unit="m" value={runDist} onChange={setRunDist} />
                  <Field label="Weight Setting" unit="kg" value={strydWt} onChange={setStrydWt} />
                  <Field label="Duration" unit="min" value={runDurMin} onChange={setRunDurMin} />
                </div>
                <div style={{ marginTop: 12, padding: 12, border: `1px dashed ${C.line}`, borderRadius: 10 }}>
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 10, flexWrap: "wrap" }}>
                    <Label>Running Effectiveness (RE)</Label>
                    <Toggle
                      accent={C.run}
                      value={reMode}
                      onChange={setReMode}
                      options={[
                        { value: "auto", label: "คำนวณจาก Pace + Power" },
                        { value: "manual", label: "กรอกเอง" },
                      ]}
                    />
                  </div>
                  {reMode === "auto" ? (
                    <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginTop: 10 }}>
                      <Field label="Pace (นาที)" unit="min" value={paceMin} onChange={setPaceMin} width={100} />
                      <Field label="Pace (วินาที)" unit="s/km" value={paceSec} onChange={setPaceSec} width={110} />
                      <Field label="Power" unit="W" value={runPower} onChange={setRunPower} width={120} />
                    </div>
                  ) : (
                    <div style={{ marginTop: 10 }}>
                      <Field label="RE" value={reManual} onChange={setReManual} width={120} step="0.01" />
                    </div>
                  )}
                  <div style={{ marginTop: 10, fontFamily: "'IBM Plex Mono', monospace", fontSize: 12, color: C.sub }}>
                    Speed {fmt(calc.speed, 2)} m/s · {fmt(calc.ppkg, 2)} W/kg · RE = <b style={{ color: C.run }}>{fmt(calc.RE, 3)}</b>
                  </div>
                </div>
              </>
            )}

            <div style={{ marginTop: 14, padding: "10px 12px", background: C.runSoft, borderRadius: 8, display: "flex", gap: 24, alignItems: "flex-end", flexWrap: "wrap" }}>
              <Big label="Run Work" value={fmt(calc.runWork)} unit="kJ" accent={C.run} />
              <Big label="Run Calories" value={fmt(calc.runCal)} unit="kcal" accent={C.run} />
              <label style={{ marginLeft: "auto" }}>
                <Label>Delta Efficiency</Label>
                <input
                  type="number" step="0.01" value={de} onChange={(e) => setDe(e.target.value)}
                  style={{ width: 70, border: `1.5px solid ${C.line}`, borderRadius: 8, padding: "7px 8px", fontFamily: "'IBM Plex Mono', monospace", fontSize: 14, background: "#fff", color: C.ink }}
                />
              </label>
            </div>
          </Card>
        </div>

        {/* ===== energy ledger (signature) ===== */}
        <Card title="Energy Ledger" tag="สรุปงานกลและแคลอรีรวมของเซสชัน">
          <div style={{ display: "grid", gap: 22, gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))" }}>
            <div>
              <div style={{ display: "flex", gap: 26, alignItems: "flex-end", flexWrap: "wrap" }}>
                <Big label="Bike Work" value={fmt(calc.bikeWork)} unit="kJ" accent={C.bike} />
                <Big label="Run Work" value={fmt(calc.runWork)} unit="kJ" accent={C.run} />
                <Big label="Total Work" value={fmt(calc.totalWork)} unit="kJ" />
              </div>
              <SplitBar a={calc.bikeWork} b={calc.runWork} />
            </div>
            <div>
              <div style={{ display: "flex", gap: 26, alignItems: "flex-end", flexWrap: "wrap" }}>
                <Big label="Bike kcal" value={fmt(calc.bikeCal)} unit="kcal" accent={C.bike} />
                <Big label="Run kcal" value={fmt(calc.runCal)} unit="kcal" accent={C.run} />
                <Big label="Exercise Calories" value={fmt(calc.totalCal)} unit="kcal" />
              </div>
              <SplitBar a={calc.bikeCal} b={calc.runCal} />
            </div>
          </div>
          <div style={{ marginTop: 14, fontFamily: "'IBM Plex Mono', monospace", fontSize: 12, color: C.sub }}>
            เวลารวม {fmt(calc.totalDurMin)} นาที · Cycling: 1 kJ ≈ {calc.GE > 0 ? fmt(1 / (calc.GE * 4.184), 2) : "–"} kcal
          </div>
        </Card>

        {/* ===== nutrition ===== */}
        <Card title="Nutrition Planner" tag="เป้าหมายสารอาหารรายวัน (g/kg น้ำหนักตัว)" accent={C.green}>
          <div style={{ display: "flex", gap: 14, flexWrap: "wrap", alignItems: "flex-end" }}>
            <Field label="Body Weight" unit="kg" value={bodyWt} onChange={setBodyWt} width={130} />
            <div>
              <Label>Training Type</Label>
              <Toggle
                accent={C.green}
                value={trainType}
                onChange={setTrainType}
                options={[
                  { value: "Easy", label: "Easy" },
                  { value: "Long", label: "Long" },
                  { value: "Workout", label: "Workout" },
                  { value: "Brick", label: "Brick" },
                  { value: "Race", label: "Race" },
                ]}
              />
            </div>
            <div>
              <Label>Goal</Label>
              <Toggle
                accent={C.green}
                value={goal}
                onChange={setGoal}
                options={[
                  { value: "Maintenance", label: "Maintenance" },
                  { value: "Fat Loss", label: "Fat Loss" },
                  { value: "Performance", label: "Performance" },
                ]}
              />
            </div>
          </div>

          <div style={{ marginTop: 16, display: "grid", gap: 12, gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))" }}>
            {[
              { name: "Protein", g: calc.protG, gkg: `${fmt(calc.protGkg, 1)} g/kg`, range: "2.0–2.2 g/kg", color: C.ink },
              { name: "Carbohydrate", g: calc.carbG, gkg: `${fmt(calc.carbGkg, 1)} g/kg`, range: `${calc.cLo}–${calc.cHi} g/kg (${trainType})`, color: C.green },
              { name: "Fat", g: calc.fatG, gkg: `${fmt(calc.fatGkg, 1)} g/kg`, range: "0.6–0.8 g/kg", color: C.run },
            ].map((m) => (
              <div key={m.name} style={{ border: `1px solid ${C.line}`, borderTop: `4px solid ${m.color}`, borderRadius: 10, padding: "12px 14px", background: "#FBFCFD" }}>
                <Label>{m.name}</Label>
                <div style={{ display: "flex", alignItems: "baseline", gap: 6 }}>
                  <span style={{ fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 40, lineHeight: 1, color: m.color }}>{fmt(m.g)}</span>
                  <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 12, color: C.sub }}>g/วัน</span>
                </div>
                <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 11.5, color: C.sub, marginTop: 6 }}>
                  เป้า {m.gkg} · ช่วง {m.range}
                </div>
              </div>
            ))}
            <div style={{ border: `1px solid ${C.line}`, borderTop: `4px solid ${C.sub}`, borderRadius: 10, padding: "12px 14px", background: "#FBFCFD" }}>
              <Label>พลังงานรวมโดยประมาณ</Label>
              <div style={{ display: "flex", alignItems: "baseline", gap: 6 }}>
                <span style={{ fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 40, lineHeight: 1, color: C.ink }}>{fmt(calc.dayKcal)}</span>
                <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 12, color: C.sub }}>kcal/วัน</span>
              </div>
              <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 11.5, color: C.sub, marginTop: 6 }}>
                Exercise วันนี้ {fmt(calc.totalCal)} kcal
              </div>
            </div>
          </div>
        </Card>

        {/* ===== fuel timing + brick ===== */}
        <div style={{ display: "grid", gap: 16, gridTemplateColumns: trainType === "Brick" ? "repeat(auto-fit, minmax(320px, 1fr))" : "1fr" }}>
          <Card title="Fuel Timing" tag="ก่อน · ระหว่าง · หลังซ้อม" accent={C.green}>
            <div style={{ display: "grid", gap: 10 }}>
              <div style={{ padding: "12px 14px", borderRadius: 10, background: C.greenSoft }}>
                <Label>Pre-Workout · 60 นาทีก่อนซ้อม</Label>
                <div style={{ fontSize: 14.5, fontWeight: 600 }}>คาร์บ 40–60 g</div>
                <div style={{ fontSize: 13, color: C.sub, marginTop: 3 }}>
                  ตัวอย่าง: น้ำผึ้ง · Rice cake · กล้วย · เครื่องดื่มเกลือแร่ — High GI ใช้ได้ถ้าน้อยกว่า 60 นาทีก่อนซ้อม ไม่จำเป็นต้อง Low GI
                </div>
              </div>
              <div style={{ padding: "12px 14px", borderRadius: 10, background: C.greenSoft }}>
                <Label>During · ตามเวลารวม {fmt(calc.totalDurMin)} นาที</Label>
                <div style={{ fontSize: 14.5, fontWeight: 600 }}>{calc.during}</div>
                <div style={{ fontSize: 13, color: C.sub, marginTop: 3 }}>{calc.duringNote}</div>
                <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 11.5, color: C.sub, marginTop: 6 }}>
                  &lt;90 นาที: optional · 90–150 นาที: 30–60 g/hr · &gt;150 นาที: 60–90 g/hr
                </div>
              </div>
              <div style={{ padding: "12px 14px", borderRadius: 10, background: C.greenSoft }}>
                <Label>Recovery · ภายใน 60 นาทีหลังซ้อม</Label>
                <div style={{ fontSize: 14.5, fontWeight: 600 }}>
                  โปรตีน 30–40 g + คาร์บ {fmt(calc.recCarbLo)}–{fmt(calc.recCarbHi)} g
                </div>
                <div style={{ fontSize: 13, color: C.sub, marginTop: 3 }}>คาร์บ 1.0–1.2 g/kg × น้ำหนักตัว {fmt(num(bodyWt))} kg</div>
              </div>
              <div style={{ fontSize: 13, color: C.sub, paddingLeft: 2 }}>
                มื้อเช้า: มื้อปกติ · มื้อกลางวัน: มื้อใหญ่ที่สุดของวัน
              </div>
            </div>
          </Card>

          {trainType === "Brick" && (
            <Card title="Brick Flow" tag="ลำดับการเติมพลังงานสำหรับ Brick" accent={C.bike}>
              <div style={{ paddingTop: 4 }}>
                {flowStep("Pre", "คาร์บ ~50 g ก่อนเริ่ม 60 นาที (เช่น กล้วย + น้ำผึ้ง)", C.green)}
                {flowStep("Bike", `คาร์บ 30–45 g/ชม. ระหว่างปั่น (${fmt(num(bikeDurMin))} นาที) — เติมบนจักรยานง่ายที่สุด`, C.bike)}
                {flowStep("Transition", "จิบน้ำ เปลี่ยนอุปกรณ์ให้เร็ว", C.sub)}
                {flowStep("Run", `น้ำเปล่าเป็นหลัก (${fmt(num(runDurMin))} นาที) — ถ้าวิ่งยาวจึงเติมเจลเพิ่ม`, C.run)}
                {flowStep("Recovery", `โปรตีน ~35 g + คาร์บ ~${fmt(1.2 * num(bodyWt) > 0 ? Math.round(1.1 * num(bodyWt) / 5) * 5 : 0)} g ภายใน 60 นาที`, C.green)}
              </div>
            </Card>
          )}
        </div>

        {/* footer */}
        <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 11, color: C.sub, textAlign: "center", lineHeight: 1.8 }}>
          Defaults — Cycling GE 0.25 · Running DE 0.30 (Stryd) · 1 kcal = 4.184 kJ
          <br />
          เครื่องมือช่วยวางแผน ไม่ใช่คำแนะนำทางการแพทย์ · Future: .FIT import · Nutrition periodization · Glycogen estimation
        </div>
      </main>
    </div>
  );
}
