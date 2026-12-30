# Setup

No virtualenv or installs needed yet — the scaffold uses only the Python
standard library (3.10+). A venv becomes useful in Week 2+ when LLM/FastAPI
dependencies arrive; set it up then so requirements stay honest.

## 1. Unzip and enter
```bash
unzip eligible.zip
cd eligible
python3 --version   # 3.10 or newer
```

## 2. Run the tests (should say OK, 13 tests)
```bash
python3 -m unittest discover -s tests -v
```

## 3. Try the CLI
```bash
PYTHONPATH=src python3 -m eligible.cli list --type early_insight --status open
PYTHONPATH=src python3 -m eligible.cli deadlines
PYTHONPATH=src python3 -m eligible.cli check examples/profile.json
```
`PYTHONPATH=src` tells Python where the `eligible` package lives; that is
the only "setup" the src-layout needs without installing.

## 4. Make it yours
```bash
git init && git add . && git commit -m "Scaffold Eligible with verified catalog"
```
Then create a GitHub repo and push. Open the folder in VS Code and read
`docs/CODE_WALKTHROUGH.md` alongside the code.

## Later, when dependencies arrive (Week 2+)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
