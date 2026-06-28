import os
import ast
import datetime

RULES = {
    "HARDCODED_URL": "Hardcoded URL found — move to conftest.py or config",
    "MISSING_ASSERTION": "Test method has no assert statement",
    "LONG_TEST_METHOD": "Test method exceeds 20 lines — consider splitting",
    "POOR_NAMING": "Test method name is too short or generic",
    "PRINT_STATEMENT": "print() found — use logger instead",
    "HARDCODED_CREDENTIALS": "Hardcoded credential found — use environment variables",
    "BARE_EXCEPT": "Bare except clause found — always catch specific exceptions",
    "TODO_COMMENT": "TODO comment found — resolve before merging",
    "DUPLICATE_PAYLOAD": "Identical payload dict found in multiple tests",
}

REPORT_PATH = os.path.join("reports", "review_report.txt")


def find_test_files(directory="tests"):
    test_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.startswith("test_") and file.endswith(".py"):
                test_files.append(os.path.join(root, file))
    return test_files


def load_source(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def check_hardcoded_urls(source, filepath, findings):
    suspicious = ["http://", "https://"]
    for i, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        for pattern in suspicious:
            if pattern in stripped:
                findings.append({
                    "file": filepath,
                    "line": i,
                    "rule": "HARDCODED_URL",
                    "detail": stripped[:80]
                })


def check_missing_assertions(tree, filepath, findings):
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            has_assert = any(
                isinstance(child, ast.Assert)
                for child in ast.walk(node)
            )
            if not has_assert:
                findings.append({
                    "file": filepath,
                    "line": node.lineno,
                    "rule": "MISSING_ASSERTION",
                    "detail": f"def {node.name}()"
                })


def check_long_test_methods(tree, filepath, findings):
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            length = node.end_lineno - node.lineno
            if length > 20:
                findings.append({
                    "file": filepath,
                    "line": node.lineno,
                    "rule": "LONG_TEST_METHOD",
                    "detail": f"def {node.name}() is {length} lines"
                })


def check_poor_naming(tree, filepath, findings):
    bad_patterns = ["test1", "test2", "test_a", "test_b", "testit", "test_test"]
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            name_lower = node.name.lower()
            if len(node.name) < 10 or any(p in name_lower for p in bad_patterns):
                findings.append({
                    "file": filepath,
                    "line": node.lineno,
                    "rule": "POOR_NAMING",
                    "detail": f"def {node.name}()"
                })


def check_print_statements(tree, filepath, findings):
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "print":
                findings.append({
                    "file": filepath,
                    "line": node.lineno,
                    "rule": "PRINT_STATEMENT",
                    "detail": "print() call detected"
                })


def check_hardcoded_credentials(source, filepath, findings):
    suspicious_keys = ["password", "secret", "token", "api_key", "apikey"]
    for i, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip().lower()
        if stripped.startswith("#"):
            continue
        for key in suspicious_keys:
            if key in stripped and "=" in stripped:
                findings.append({
                    "file": filepath,
                    "line": i,
                    "rule": "HARDCODED_CREDENTIALS",
                    "detail": f"Possible credential: {line.strip()[:60]}"
                })


def check_bare_except(tree, filepath, findings):
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            if node.type is None:
                findings.append({
                    "file": filepath,
                    "line": node.lineno,
                    "rule": "BARE_EXCEPT",
                    "detail": "except: without exception type"
                })


def check_todo_comments(source, filepath, findings):
    for i, line in enumerate(source.splitlines(), start=1):
        if "TODO" in line.upper() or "FIXME" in line.upper():
            findings.append({
                "file": filepath,
                "line": i,
                "rule": "TODO_COMMENT",
                "detail": line.strip()[:80]
            })


def check_duplicate_payloads(source, filepath, findings):
    payload_lines = []
    for i, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith('"title"') or stripped.startswith("'title'"):
            payload_lines.append((i, stripped))

    seen = {}
    for line_num, content in payload_lines:
        if content in seen:
            findings.append({
                "file": filepath,
                "line": line_num,
                "rule": "DUPLICATE_PAYLOAD",
                "detail": f"Same payload as line {seen[content]}: {content[:60]}"
            })
        else:
            seen[content] = line_num


def review_file(filepath):
    source = load_source(filepath)
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [{"file": filepath, "line": 0, "rule": "SYNTAX_ERROR", "detail": str(e)}]

    findings = []
    check_hardcoded_urls(source, filepath, findings)
    check_missing_assertions(tree, filepath, findings)
    check_long_test_methods(tree, filepath, findings)
    check_poor_naming(tree, filepath, findings)
    check_print_statements(tree, filepath, findings)
    check_hardcoded_credentials(source, filepath, findings)
    check_bare_except(tree, filepath, findings)
    check_todo_comments(source, filepath, findings)
    check_duplicate_payloads(source, filepath, findings)
    return findings


def generate_report(all_findings):
    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total = len(all_findings)

    lines = []
    lines.append("=" * 70)
    lines.append("  API QUALITY FRAMEWORK — AUTOMATED CODE REVIEW REPORT")
    lines.append(f"  Generated: {timestamp}")
    lines.append("=" * 70)
    lines.append("")

    if total == 0:
        lines.append("  ✅ NO ISSUES FOUND — Framework meets SDET4 quality standards.")
    else:
        lines.append(f"  ⚠️  TOTAL ISSUES FOUND: {total}")
        lines.append("")

        by_file = {}
        for f in all_findings:
            by_file.setdefault(f["file"], []).append(f)

        for filepath, findings in by_file.items():
            lines.append(f"FILE: {filepath}")
            lines.append("-" * 70)
            for f in findings:
                lines.append(f"  Line {f['line']:>4} | [{f['rule']}]")
                lines.append(f"           {RULES[f['rule']]}")
                lines.append(f"           → {f['detail']}")
                lines.append("")
            lines.append("")

    lines.append("=" * 70)
    lines.append("  RULE DEFINITIONS")
    lines.append("=" * 70)
    for rule, description in RULES.items():
        lines.append(f"  {rule}")
        lines.append(f"    {description}")
        lines.append("")

    report_text = "\n".join(lines)

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(report_text)
    print(f"\n📄 Report saved to: {REPORT_PATH}")


def main():
    print("🔍 Running API Quality Framework Review Bot...\n")
    test_files = find_test_files()

    if not test_files:
        print("No test files found in tests/")
        return

    print(f"Found {len(test_files)} test file(s):\n")
    for f in test_files:
        print(f"  → {f}")
    print()

    all_findings = []
    for filepath in test_files:
        findings = review_file(filepath)
        all_findings.extend(findings)

    generate_report(all_findings)


if __name__ == "__main__":
    main()