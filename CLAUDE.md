# Code Review Analyzer

CLI tool that performs cold, objective code reviews using the Claude API.

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"
```

## Usage

```bash
# Review a single file
python analyzer.py app.py

# Review multiple files
python analyzer.py index.html login.js api.py

# Read from stdin
cat script.py | python analyzer.py -

# Add context about what the code is supposed to do
python analyzer.py checkout.py --context "Stripe payment processing page"

# Use a different Claude model
python analyzer.py app.py --model claude-opus-4-7
```

## Output format

Every review produces:

- ✅ **Estado general** — Aprobado / Aprobado con observaciones / Rechazado
- 🐛 **Errores encontrados** — syntax errors, logic bugs, broken references
- 🔒 **Vulnerabilidades de seguridad** — XSS, SQL injection, exposed credentials, etc.
- 🧹 **Problemas de calidad** — duplication, readability, bad practices
- ✏️ **Correcciones sugeridas** — corrected code with explanatory comments

## Architecture

`analyzer.py` is a single-file CLI that:
1. Reads source files (or stdin)
2. Streams each review from `claude-sonnet-4-6` (overridable via `--model`)
3. Prints the structured report to stdout
