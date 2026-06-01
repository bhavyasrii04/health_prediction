export default function PaginationBar({ page, pages, total, onPageChange }) {
  if (pages <= 1) return null;

  const items = [];
  const add = (p, label = p, active = false, disabled = false) => {
    items.push({ p, label, active, disabled });
  };

  add(Math.max(1, page - 1), "‹", false, page === 1);

  for (let i = 1; i <= pages; i++) {
    if (pages > 7 && i > 2 && i < pages - 1 && Math.abs(i - page) > 1) {
      if (i === 3 || i === pages - 2) add(null, "…", false, true);
      continue;
    }
    add(i, i, i === page);
  }

  add(Math.min(pages, page + 1), "›", false, page === pages);

  return (
    <nav className="d-flex flex-wrap justify-content-between align-items-center gap-2 mt-3">
      <span className="small text-muted">
        {total} record{total !== 1 ? "s" : ""} · Page {page} of {pages}
      </span>
      <ul className="pagination pagination-sm mb-0">
        {items.map((item, idx) =>
          item.label === "…" ? (
            <li key={`e-${idx}`} className="page-item disabled">
              <span className="page-link">…</span>
            </li>
          ) : (
            <li
              key={`${item.p}-${idx}`}
              className={`page-item ${item.active ? "active" : ""} ${item.disabled ? "disabled" : ""}`}
            >
              <button
                type="button"
                className="page-link"
                disabled={item.disabled}
                onClick={() => !item.disabled && item.p && onPageChange(item.p)}
              >
                {item.label}
              </button>
            </li>
          )
        )}
      </ul>
    </nav>
  );
}
