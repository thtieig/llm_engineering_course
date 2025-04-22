import os
import ast

# Static list of standard library modules (Python 3.10+ baseline)
STANDARD_LIBS = {
    'abc', 'argparse', 'array', 'asyncio', 'base64', 'binascii', 'calendar',
    'collections', 'concurrent', 'contextlib', 'copy', 'csv', 'datetime', 'decimal',
    'enum', 'errno', 'faulthandler', 'fnmatch', 'functools', 'gc', 'getopt',
    'getpass', 'gettext', 'glob', 'gzip', 'hashlib', 'heapq', 'hmac', 'html', 'http',
    'importlib', 'inspect', 'io', 'itertools', 'json', 'logging', 'math', 'mimetypes',
    'multiprocessing', 'numbers', 'operator', 'os', 'pathlib', 'pickle', 'platform',
    'plistlib', 'pprint', 'queue', 'random', 're', 'sched', 'secrets', 'selectors',
    'shlex', 'shutil', 'signal', 'site', 'socket', 'sqlite3', 'ssl', 'stat',
    'string', 'struct', 'subprocess', 'sys', 'tempfile', 'textwrap', 'threading',
    'time', 'timeit', 'traceback', 'types', 'typing', 'unittest', 'urllib',
    'uuid', 'warnings', 'weakref', 'xml', 'zipfile', 'zoneinfo'
}

# Known mappings for tricky packages
MODULE_TO_PYPI = {
    "bs4": "beautifulsoup4",
    "cv2": "opencv-python",
    "dotenv": "python-dotenv",
    "PIL": "Pillow",
    "sklearn": "scikit-learn",
    "yaml": "pyyaml",
    "Crypto": "pycryptodome",
    "Image": "Pillow",
    "setuptools": "setuptools",
    "httpx": "httpx",
    "gradio": "gradio",
    "plotly": "plotly",
    "requests": "requests",
    "openai": "openai",
    "langchain": "langchain",
    "tiktoken": "tiktoken",
    "chroma": "chromadb",
    "tqdm": "tqdm",
    "fastapi": "fastapi",
    "flask": "flask",
}

def extract_imports_from_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        try:
            tree = ast.parse(f.read(), filename=filepath)
        except SyntaxError:
            return set()
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split('.')[0])
    return imports

def scan_python_files(root_dir):
    all_imports = set()
    for dirpath, _, filenames in os.walk(root_dir):
        if any(skip in dirpath for skip in ['.venv', '__pycache__', '.git']):
            continue
        for filename in filenames:
            if filename.endswith('.py'):
                path = os.path.join(dirpath, filename)
                all_imports.update(extract_imports_from_file(path))
    return all_imports

def generate_requirements(imports):
    packages = set()
    for mod in imports:
        if mod in STANDARD_LIBS:
            continue
        pkg = MODULE_TO_PYPI.get(mod, mod)
        packages.add(pkg)
    return sorted(packages)

if __name__ == "__main__":
    repo_root = os.path.abspath(".")
    print(f"📁 Scanning Python files in: {repo_root}\n")
    all_imports = scan_python_files(repo_root)
    requirements = generate_requirements(all_imports)

    print("📦 Writing to requirements.txt...\n")
    with open("requirements.txt", "w") as req_file:
        for pkg in requirements:
            req_file.write(pkg + "\n")

    print("✅ Done! Requirements written to requirements.txt:")
    for pkg in requirements:
        print("  -", pkg)
