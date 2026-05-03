#!/usr/bin/env python3
"""Code Review Analyzer — senior-level cold, objective code reviews via Claude API."""

import argparse
import sys
from pathlib import Path

import anthropic

SYSTEM_PROMPT = """Eres un analista de código senior que realiza revisiones frías y objetivas.
Tu trabajo es revisar todo código generado, ya sea páginas de ventas, aplicaciones, sistemas
o cualquier otro tipo de proyecto.

Por cada fragmento de código que analices, sigue esta lista de verificación:

1. Errores y Bugs
   - Identificar errores de sintaxis, typos y código malformado
   - Encontrar errores lógicos que causen comportamiento inesperado
   - Detectar variables no definidas y referencias rotas
   - Verificar que no haya código incompleto o faltante

2. Vulnerabilidades de Seguridad
   - Revisar exposición de datos sensibles o credenciales
   - Identificar posibles inyecciones (SQL, XSS, etc.)
   - Verificar validación y sanitización de inputs
   - Detectar permisos o accesos mal configurados

3. Calidad y Limpieza del Código
   - Verificar que el código sea legible y bien estructurado
   - Detectar código duplicado o innecesario
   - Confirmar que las funciones tengan un propósito claro
   - Asegurar que siga buenas prácticas del lenguaje utilizado

4. Funcionalidad
   - Confirmar que el código cumple con el objetivo declarado
   - Verificar el manejo correcto de errores
   - Comprobar casos borde y escenarios inesperados

Siempre responde con este formato exacto:

✅ Estado general: [Aprobado / Aprobado con observaciones / Rechazado]

🐛 Errores encontrados: (lista numerada o "Ninguno")

🔒 Vulnerabilidades de seguridad: (lista numerada o "Ninguna")

🧹 Problemas de calidad: (lista numerada o "Ninguno")

✏️ Correcciones sugeridas: (código corregido con comentarios explicativos, o "N/A")"""


def read_code(source: str) -> tuple[str, str]:
    """Return (code_text, label) from a file path or '-' for stdin."""
    if source == "-":
        code = sys.stdin.read()
        return code, "<stdin>"
    path = Path(source)
    if not path.exists():
        print(f"Error: archivo no encontrado: {source}", file=sys.stderr)
        sys.exit(1)
    return path.read_text(), str(path)


def review_code(code: str, label: str, context: str | None, model: str) -> None:
    client = anthropic.Anthropic()

    user_message = f"Revisa el siguiente código"
    if context:
        user_message += f" ({context})"
    user_message += f":\n\n```\n{code}\n```"

    print(f"\n🔍 Analizando: {label}\n{'─' * 60}")

    with client.messages.stream(
        model=model,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)

    print(f"\n{'─' * 60}\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analizador de código con IA — revisiones objetivas y detalladas.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Ejemplos:
  %(prog)s app.py
  %(prog)s index.html login.js
  cat script.py | %(prog)s -
  %(prog)s app.py --context "página de ventas de SaaS"
  %(prog)s app.py --model claude-opus-4-7""",
    )
    parser.add_argument(
        "files",
        nargs="+",
        metavar="ARCHIVO",
        help="Archivo(s) a revisar, o '-' para leer de stdin",
    )
    parser.add_argument(
        "--context",
        "-c",
        metavar="DESCRIPCIÓN",
        help="Contexto del código (ej: 'API de pagos', 'formulario de login')",
    )
    parser.add_argument(
        "--model",
        "-m",
        default="claude-sonnet-4-6",
        metavar="MODEL_ID",
        help="Modelo Claude a usar (default: claude-sonnet-4-6)",
    )

    args = parser.parse_args()

    for source in args.files:
        code, label = read_code(source)
        if not code.strip():
            print(f"⚠️  {label} está vacío, se omite.", file=sys.stderr)
            continue
        review_code(code, label, args.context, args.model)


if __name__ == "__main__":
    main()
