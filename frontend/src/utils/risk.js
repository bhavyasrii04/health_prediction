export function getRiskLevel({ glucose, haemoglobin, cholesterol }) {
  let flags = 0;
  if (Number(glucose) > 140) flags++;
  if (Number(cholesterol) > 240) flags++;
  if (Number(haemoglobin) < 12) flags++;
  if (flags === 0) return "Low";
  if (flags >= 2) return "High";
  return "Moderate";
}

export function riskBadgeClass(level) {
  if (level === "Low") return "bg-success";
  if (level === "Moderate") return "bg-warning text-dark";
  if (level === "High") return "bg-danger";
  return "bg-secondary";
}
