#!/usr/bin/env python3
"""Map every Angular route to the API calls its component actually makes.

    python3 docs/api/tools/gen_ui_map.py            # write appendix B
    python3 docs/api/tools/gen_ui_map.py --check    # exit 1 if the map is empty

Resolution is method-level, not service-level: a component injecting
`ClientsService` does not thereby call every client endpoint. The component
names `this.clientService.getClientData(id)`, and that method names the URL.
Anything coarser produces a table where every screen lists 40 endpoints.
"""
import argparse
import os
import pathlib
import re
import sys

API_DIR = pathlib.Path(__file__).resolve().parent.parent
WEB_APP = pathlib.Path(os.environ.get(
    "WEB_APP_SRC", "D:/learn very/core-banking-roadmap/web-app/src/app"))
OUT = API_DIR / "appendix-b-ui-api-map.md"

PATH_RE = re.compile(r"path:\s*'([^']*)'")
COMPONENT_RE = re.compile(r"component:\s*(\w+)")
CLASS_RE = re.compile(r"export class (\w+)")
METHOD_RE = re.compile(r"^\s{2}(\w+)\s*\(", re.M)
HTTP_RE = re.compile(r"\.http\.(get|post|put|delete|patch)\s*(?:<[^>]*>)?\(\s*[`'\"]([^`'\"]+)")
INJECT_RE = re.compile(r"private\s+(\w+)\s*:\s*(\w+Service)")
CALL_RE = re.compile(r"this\.(\w+)\.(\w+)\s*\(")

MODULE_TITLES = {
    "clients": "Khách hàng", "groups": "Nhóm", "centers": "Trung tâm",
    "loans": "Khoản vay", "savings": "Tiết kiệm", "products": "Sản phẩm",
    "accounting": "Kế toán", "organization": "Tổ chức", "system": "Hệ thống",
    "reports": "Báo cáo", "users": "Người dùng", "account-transfers": "Chuyển khoản",
    "deposits": "Tiền gửi có kỳ hạn", "shares": "Cổ phần", "collections": "Thu tiền",
    "tasks": "Tác vụ", "templates": "Biểu mẫu", "search": "Tìm kiếm",
    "home": "Trang chủ", "navigation": "Điều hướng", "profile": "Hồ sơ",
    "settings": "Cài đặt", "collaterals": "Tài sản bảo đảm",
    "notifications": "Thông báo", "login": "Đăng nhập", "core": "Lõi",
}


def service_methods():
    """(service class, method) -> "METHOD /path" for every HTTP call in a service."""
    table = {}
    for path in WEB_APP.rglob("*.service.ts"):
        text = path.read_text(encoding="utf-8", errors="replace")
        klass = CLASS_RE.search(text)
        if not klass:
            continue
        marks = [(m.start(), m.group(1)) for m in METHOD_RE.finditer(text)]
        for index, (offset, name) in enumerate(marks):
            end = marks[index + 1][0] if index + 1 < len(marks) else len(text)
            body = text[offset:end]
            for verb, url in HTTP_RE.findall(body):
                table[(klass.group(1), name)] = f"{verb.upper()} {url.split('?')[0]}"
                break
    return table


def component_sources():
    """Every class that can carry `this.<service>.<method>()` calls: components and resolvers."""
    sources = {}
    for pattern in ("*.component.ts", "*.resolver.ts"):
        for path in WEB_APP.rglob(pattern):
            text = path.read_text(encoding="utf-8", errors="replace")
            match = CLASS_RE.search(text)
            if match:
                sources[match.group(1)] = text
    return sources


RESOLVE_RE = re.compile(r"resolve:\s*\{([^}]*)\}")


def resolvers_for(window):
    """Resolver class names a route's `resolve: {...}` block names."""
    block = RESOLVE_RE.search(window)
    if not block:
        return []
    return [name for name in re.findall(r":\s*(\w+Resolver)", block.group(1))]


def routes():
    """Reconstruct full route paths by tracking brace depth.

    Angular nests children arrays, so `path: ''` under `accounting/journal-entries`
    means `/accounting/journal-entries`, not `/`. The depth of the `{` that opens a
    route object tells us how many parent paths to prefix.
    """
    rows = []
    for path in WEB_APP.rglob("*routing*.ts"):
        module = path.parent.name
        text = path.read_text(encoding="utf-8", errors="replace")
        stack = []          # (depth, segment) of the enclosing route objects
        depth = 0
        index = 0
        while index < len(text):
            char = text[index]
            if char == "{":
                depth += 1
            elif char == "}":
                stack = [entry for entry in stack if entry[0] < depth]
                depth -= 1
            elif text.startswith("path:", index):
                match = PATH_RE.match(text, index)
                if match:
                    segment = match.group(1)
                    stack = [entry for entry in stack if entry[0] < depth]
                    prefix = "/".join(part for _, part in stack if part)
                    full = "/".join(part for part in (prefix, segment) if part)
                    end = text.find("path:", match.end())
                    window = text[match.end(): end if end != -1 else match.end() + 400]
                    component = COMPONENT_RE.search(window)
                    rows.append({
                        "module": module,
                        "path": full,
                        "component": component.group(1) if component else "",
                        "resolvers": resolvers_for(window),
                    })
                    stack.append((depth, segment))
                    index = match.end()
                    continue
            index += 1
    return rows


def endpoints_in(text, table):
    """Endpoints named by the `this.<field>.<method>()` calls in one class source."""
    fields = {field: klass for field, klass in INJECT_RE.findall(text)}
    hits = set()
    for field, method in CALL_RE.findall(text):
        klass = fields.get(field)
        if klass and (klass, method) in table:
            hits.add(table[(klass, method)])
    return hits


def endpoints_for(row, sources, table):
    """A screen calls what its component calls, plus what its resolvers load."""
    hits = set()
    for klass in [row["component"], *row.get("resolvers", [])]:
        text = sources.get(klass)
        if text:
            hits |= endpoints_in(text, table)
    return sorted(hits)


MOUNTS = {"loans": "clients/:clientId/loans-accounts",
          "savings": "clients/:clientId/savings-accounts",
          "shares": "clients/:clientId/shares-accounts",
          "fixed-deposits": "clients/:clientId/fixed-deposits-accounts",
          "recurring-deposits": "clients/:clientId/recurring-deposits-accounts",
          "collaterals": "clients/:clientId/client-collateral",
          "account-transfers": ""}


def full_path(module, route):
    """Lazy-loaded modules mount under a parent route; spell the URL the browser uses."""
    mount = MOUNTS.get(module)
    if mount is None:
        return route
    return "/".join(part for part in (mount, route) if part)


def render(rows, table, sources):
    grouped = {}
    for row in rows:
        grouped.setdefault(row["module"], []).append(row)

    lines = [
        "# Phụ lục B — Bản đồ UI ↔ API",
        "",
        "> Sinh tự động từ `web-app/src/app` bằng `tools/gen_ui_map.py`.",
        "> Route là `#/<path>` vì web-app dùng `useHash: true`.",
        "",
        f"**{len(rows)} route** trong {len(grouped)} module. Cột *API* là endpoint mà component của route",
        "gọi tới, suy ra **theo từng lời gọi method** (`this.clientService.getClientData(...)` →",
        "`GET /clients/${clientId}`), không phải theo service — nên danh sách ngắn và đúng.",
        "",
        "Cột *API* gộp hai nguồn: lời gọi trong component và lời gọi trong `resolver` của route",
        "(dữ liệu router tải trước khi render). Route để trống API là màn hình tĩnh hoặc chỉ",
        "đọc dữ liệu do route cha tải.",
        "",
    ]
    for module in sorted(grouped):
        title = MODULE_TITLES.get(module, module)
        lines += [f"## {module} — {title}", "",
                  "| Route | Component | API |", "| :--- | :--- | :--- |"]
        for row in sorted(grouped[module], key=lambda r: (r["path"], r["component"])):
            apis = endpoints_for(row, sources, table)
            api_cell = "<br>".join(f"`{api}`" for api in apis) if apis else "—"
            url = full_path(module, row["path"])
            lines.append(f"| `#/{url or '(root)'}` | `{row['component'] or '—'}` | {api_cell} |")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    if not WEB_APP.exists():
        sys.exit(f"web-app source not found at {WEB_APP}")

    rows = routes()
    table = service_methods()
    sources = component_sources()
    rows = [row for row in rows if row["component"] or row["resolvers"]]
    mapped = sum(1 for row in rows if endpoints_for(row, sources, table))
    print(f"{len(rows)} routes, {len(table)} service methods, {mapped} routes resolved to at least one endpoint")

    if args.check:
        return 0 if rows and mapped else 1

    OUT.write_text(render(rows, table, sources), encoding="utf-8")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
