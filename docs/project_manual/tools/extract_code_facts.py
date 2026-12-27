"""Extract verifiable facts from the project's Python code for the manual.

Why: every class, function, line number, CLI flag, environment variable and
MQTT topic named in the manual must exist in the code. Parsing the code with
`ast` gives exact names and line numbers. This JSON was the fact base of the
first draft; the manual's tools no longer read it (gen_reference.py parses the
code itself).
Run: python3 extract_code_facts.py OUT.json NAME=REPO_DIR ...
"""
import ast, json, os, re, subprocess, sys

SKIP_PARTS = {"third_party", "node_modules", "__pycache__", ".git"}

def first_para(doc):
    if not doc:
        return ""
    para = doc.strip().split("\n\n")[0]
    return " ".join(para.split())

def const_str(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(str(v.value))
            else:
                parts.append("{" + (ast.unparse(v.value) if hasattr(v, "value") else "?") + "}")
        return "".join(parts)
    return None

def signature(fn):
    try:
        return "(" + ast.unparse(fn.args) + ")" + (" -> " + ast.unparse(fn.returns) if fn.returns else "")
    except Exception:
        return "(...)"

class Visitor(ast.NodeVisitor):
    def __init__(self):
        self.env, self.argparse, self.topics, self.mqtt_calls, self.calls = [], [], [], [], set()
    def visit_Call(self, node):
        f = node.func
        name = ast.unparse(f) if not isinstance(f, ast.Lambda) else "lambda"
        self.calls.add(name.split("(")[0][-60:])
        # environment variables
        if name in ("os.getenv", "os.environ.get", "getenv", "environ.get") and node.args:
            key = const_str(node.args[0])
            default = ast.unparse(node.args[1]) if len(node.args) > 1 else None
            if key:
                self.env.append({"name": key, "default": default, "line": node.lineno})
        # argparse
        if name.endswith("add_argument") and node.args:
            flags = [const_str(a) for a in node.args if const_str(a)]
            kw = {k.arg: ast.unparse(k.value)[:80] for k in node.keywords if k.arg in ("default", "help", "choices", "action", "type", "dest")}
            self.argparse.append({"flags": flags, "line": node.lineno, **kw})
        # MQTT publish / subscribe
        short = name.split(".")[-1]
        if short in ("publish", "subscribe", "message_callback_add", "unsubscribe", "will_set") and node.args:
            arg = node.args[0]
            self.mqtt_calls.append({"call": short, "topic_expr": ast.unparse(arg)[:120], "line": node.lineno})
        self.generic_visit(node)
    def visit_Subscript(self, node):
        if ast.unparse(node.value) in ("os.environ",):
            key = const_str(node.slice)
            if key:
                self.env.append({"name": key, "default": None, "line": node.lineno, "required": True})
        self.generic_visit(node)
    def visit_Constant(self, node):
        if isinstance(node.value, str) and re.fullmatch(r"[A-Za-z0-9_+#{}\-]+(/[A-Za-z0-9_+#{}\-]+){1,6}", node.value) and not node.value.startswith(("http", "/")) and ("/" in node.value):
            if not re.search(r"\.(py|json|md|txt|yml|yaml|png|db|html|js|css|log)$", node.value):
                self.topics.append({"literal": node.value, "line": node.lineno})
    def visit_JoinedStr(self, node):
        s = const_str(node)
        if s and re.fullmatch(r"[A-Za-z0-9_+#{}\-.\[\]()'\" ]+(/[A-Za-z0-9_+#{}\-.\[\]()'\" ]+){1,6}", s) and not s.startswith(("http", "/")):
            self.topics.append({"literal": s, "line": node.lineno, "fstring": True})
        self.generic_visit(node)

def scan_file(path, rel):
    src = open(path, encoding="utf-8", errors="replace").read()
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return {"path": rel, "error": f"SyntaxError: {e}", "lines": src.count("\n")}
    mod = {"path": rel, "lines": src.count("\n") + 1, "doc": first_para(ast.get_docstring(tree)),
           "classes": [], "functions": [], "imports": [], "main_guard": False}
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.Import):
                mod["imports"] += [a.name for a in node.names]
            else:
                mod["imports"].append(("." * node.level) + (node.module or ""))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            mod["functions"].append({"name": node.name, "line": node.lineno, "end": node.end_lineno,
                                     "sig": signature(node), "doc": first_para(ast.get_docstring(node)),
                                     "decorators": [ast.unparse(d)[:60] for d in node.decorator_list],
                                     "async": isinstance(node, ast.AsyncFunctionDef)})
        elif isinstance(node, ast.ClassDef):
            cls = {"name": node.name, "line": node.lineno, "end": node.end_lineno,
                   "bases": [ast.unparse(b)[:60] for b in node.bases], "doc": first_para(ast.get_docstring(node)), "methods": []}
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    cls["methods"].append({"name": sub.name, "line": sub.lineno, "end": sub.end_lineno,
                                           "sig": signature(sub), "doc": first_para(ast.get_docstring(sub)),
                                           "decorators": [ast.unparse(d)[:60] for d in sub.decorator_list],
                                           "async": isinstance(sub, ast.AsyncFunctionDef)})
            mod["classes"].append(cls)
        elif isinstance(node, ast.If) and "__name__" in ast.unparse(node.test) and "__main__" in ast.unparse(node.test):
            mod["main_guard"] = node.lineno
    v = Visitor(); v.visit(tree)
    mod.update(env=v.env, argparse=v.argparse, topics=v.topics, mqtt_calls=v.mqtt_calls)
    return mod

def scan_repo(name, root):
    files = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True).stdout.splitlines()
    mods = []
    for rel in files:
        if not rel.endswith(".py") or SKIP_PARTS & set(rel.split("/")):
            continue
        mods.append(scan_file(os.path.join(root, rel), rel))
    return mods

if __name__ == "__main__":
    out = sys.argv[1]
    data = {}
    for spec in sys.argv[2:]:
        name, root = spec.split("=", 1)
        data[name] = scan_repo(name, root)
    json.dump(data, open(out, "w", encoding="utf-8"), indent=1)
    tot = {"modules": 0, "classes": 0, "methods": 0, "functions": 0, "lines": 0, "errors": 0}
    for name, mods in data.items():
        c = sum(len(m.get("classes", [])) for m in mods); me = sum(len(k["methods"]) for m in mods for k in m.get("classes", []))
        f = sum(len(m.get("functions", [])) for m in mods); l = sum(m.get("lines", 0) for m in mods)
        err = [m["path"] for m in mods if "error" in m]
        mains = [m["path"] for m in mods if m.get("main_guard")]
        tot["modules"] += len(mods); tot["classes"] += c; tot["methods"] += me; tot["functions"] += f; tot["lines"] += l; tot["errors"] += len(err)
        print(f"{name}: {len(mods)} modules, {l} lines, {c} classes, {me} methods, {f} functions; entry points ({len(mains)}): {mains[:14]}{' ...' if len(mains) > 14 else ''}{'; PARSE ERRORS: ' + str(err) if err else ''}")
    print("TOTAL", tot)
