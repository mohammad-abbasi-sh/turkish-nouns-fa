#!/usr/bin/env python3
"""MCP server for turkish-nouns-fa — expose the Turkish noun declension
engine as tools for any MCP client.

Zero-dependency (Python standard library only). Speaks JSON-RPC 2.0
over stdio, newline-delimited, following the MCP lifecycle:

    initialize -> notifications/initialized -> tools/list -> tools/call

Tools:
    decline
        noun        Turkish noun (required)
        case        nom | acc | dat | loc | abl | gen (default: nom)
        plural      true for the plural stem (default: false)
        possessive  1sg | 2sg | 3sg | 1pl | 2pl | 3pl (optional)
        format      "text" (default) or "json"
    check_form
        noun    Turkish noun (required)
        form    the form to check (required)
        format  "text" (default) or "json"
    check_sentence
        sentence  Turkish sentence to check (required)
        format    "text" (default) or "json"
    rules
        noun    Turkish noun (required)
    quiz
        n       number of questions (default 5)
        level   A1 | A2 | B1 (optional)
        seed    integer seed for a reproducible set (optional)
        answers comma-separated answers to score non-interactively
    anki_export
        level   A1 | A2 | B1 (optional)
    list_nouns
        level      A1 | A2 | B1 (optional)
        irregular  true to list only the irregular nouns (optional)

The server runs skills/turkish-nouns-fa/scripts/turkish_nouns.py as a
subprocess; exit-code semantics are preserved in the returned text
(decline: 1 = noun not in the curated list; check-form: 1 = invalid
form; check: 1 = findings).
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "skills" / "turkish-nouns-fa" / "scripts" / "turkish_nouns.py"

SERVER_INFO = {"name": "turkish-nouns-fa", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"


def run_cli(*args):
    proc = subprocess.run([sys.executable, str(ENGINE), *args],
                          capture_output=True, text=True, timeout=120)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def _with_exit(code, out, err):
    lines = []
    if out:
        lines.append(out)
    if err:
        lines.append("stderr: " + err)
    return "\n".join(lines)


def tool_decline(args):
    noun = args.get("noun")
    if not noun:
        raise ValueError("decline requires 'noun'")
    cmd = ["decline", noun]
    if args.get("case"):
        cmd += ["--case", args["case"]]
    if args.get("plural"):
        cmd.append("--plural")
    if args.get("possessive"):
        cmd += ["--possessive", args["possessive"]]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_check_form(args):
    noun = args.get("noun")
    form = args.get("form")
    if not noun or not form:
        raise ValueError("check_form requires 'noun' and 'form'")
    cmd = ["check-form", noun, form]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_check_sentence(args):
    sentence = args.get("sentence")
    if not sentence:
        raise ValueError("check_sentence requires 'sentence'")
    cmd = ["check", sentence]
    if args.get("format") == "json":
        cmd.append("--json")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_rules(args):
    noun = args.get("noun")
    if not noun:
        raise ValueError("rules requires 'noun'")
    code, out, err = run_cli("rules", noun)
    return _with_exit(code, out, err)


def tool_quiz(args):
    cmd = ["quiz"]
    if args.get("n"):
        cmd += ["--n", str(args["n"])]
    if args.get("level"):
        cmd += ["--level", args["level"]]
    if args.get("seed") is not None:
        cmd += ["--seed", str(args["seed"])]
    if args.get("answers"):
        cmd += ["--answers", args["answers"]]
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


def tool_anki_export(args):
    cmd = ["anki"]
    if args.get("level"):
        cmd += ["--level", args["level"]]
    code, out, err = run_cli(*cmd)
    lines = [f"anki exit code: {code}",
             f"{len(out.splitlines())} cards (TSV: front<TAB>back)"]
    if out:
        lines.append(out)
    if err:
        lines.append("stderr: " + err)
    return "\n".join(lines)


def tool_list_nouns(args):
    cmd = ["list"]
    if args.get("level"):
        cmd += ["--level", args["level"]]
    if args.get("irregular"):
        cmd.append("--irregular")
    code, out, err = run_cli(*cmd)
    return _with_exit(code, out, err)


TOOLS = [
    {
        "name": "decline",
        "description": (
            "Decline a Turkish noun: all six cases (nominative, accusative, "
            "dative, locative, ablative, genitive), plural -lAr and the six "
            "possessive suffixes, in the correct suffix order "
            "root + plural + possessive + case, with a morpheme breakdown — "
            "from a hand-checked A1-B1 list of 120 nouns with Persian "
            "glosses. Vowel harmony, consonant softening (kitap -> kitabi), "
            "vowel drop (sehir -> sehri), doubling (hak -> hakki), the "
            "front-harmony exceptions saat/shafkat (saati, saatte, "
            "saatler), proper nouns with apostrophe (Istanbul'da) and the "
            "irregular su (suyu) are all handled. Use instead of guessing "
            "a noun form. Answers in Turkish with Persian explanations."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "noun": {"type": "string",
                         "description": "Turkish noun, e.g. ev, kitap, sehir"},
                "case": {"type": "string",
                         "enum": ["nom", "acc", "dat", "loc", "abl", "gen"],
                         "description": "grammatical case (default nom)"},
                "plural": {"type": "boolean",
                           "description": "plural stem (default false)"},
                "possessive": {"type": "string",
                               "enum": ["1sg", "2sg", "3sg",
                                        "1pl", "2pl", "3pl"],
                               "description": "possessive suffix (optional)"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["noun"],
        },
    },
    {
        "name": "check_form",
        "description": (
            "Check whether a Turkish noun form is correct and, if not, "
            "name the rule it breaks (TNC-01..TNC-10) and give the correct "
            "form — e.g. evi instead of evi, kitabi instead of kitapi, "
            "saati instead of saati. Explanations in Persian."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "noun": {"type": "string",
                         "description": "Turkish noun, e.g. ev, kitap"},
                "form": {"type": "string",
                         "description": "the form to check, e.g. evi"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["noun", "form"],
        },
    },
    {
        "name": "check_sentence",
        "description": (
            "Check a Persian-speaking learner's Turkish sentence for noun "
            "errors — wrong case for the verb (eve vs evde), wrong vowel "
            "harmony, unsoftened consonants, missing vowel drop, wrong "
            "suffix order, missing possessive after a genitive, bare "
            "specific objects — only where deterministically decidable. "
            "Conservative: no finding does not mean the sentence is "
            "perfect. Explanations in Persian."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "sentence": {"type": "string",
                             "description": "Turkish sentence to check"},
                "format": {"type": "string", "enum": ["text", "json"],
                           "description": "output format (default text)"},
            },
            "required": ["sentence"],
        },
    },
    {
        "name": "rules",
        "description": (
            "Explain one Turkish noun's declension pattern in Persian: "
            "its last vowel and harmony class, vowel drop, consonant "
            "softening or doubling, the front-harmony exception (saat, "
            "sefkat), -d/-t in locative/ablative, with the full six-case "
            "paradigm, plural and possessives."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "noun": {"type": "string",
                         "description": "Turkish noun, e.g. sehir, vakit, saat"},
            },
            "required": ["noun"],
        },
    },
    {
        "name": "quiz",
        "description": (
            "Drill Turkish noun declension: random questions (noun + case "
            "or possessive or plural) from the curated A1-B1 list, with "
            "scoring. Pass answers to score non-interactively; pass a seed "
            "for a reproducible set."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "n": {"type": "integer",
                      "description": "number of questions (default 5)"},
                "level": {"type": "string", "enum": ["A1", "A2", "B1"],
                          "description": "restrict to one level"},
                "seed": {"type": "integer",
                         "description": "seed for a reproducible question set"},
                "answers": {"type": "string",
                            "description": "comma-separated answers to score"},
            },
        },
    },
    {
        "name": "anki_export",
        "description": (
            "Export the curated noun list as Anki-importable TSV "
            "(front: noun + Persian gloss + case/possessive; back: the "
            "correct form). 2,136 cards across all levels."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "level": {"type": "string", "enum": ["A1", "A2", "B1"],
                          "description": "restrict to one level"},
            },
        },
    },
    {
        "name": "list_nouns",
        "description": (
            "List the curated nouns (Turkish, level, Persian gloss), "
            "optionally filtered by level, or restricted to the irregular "
            "nouns (vowel drop, softening/doubling, no-soften loanwords, "
            "proper nouns, su)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "level": {"type": "string", "enum": ["A1", "A2", "B1"]},
                "irregular": {"type": "boolean",
                              "description": "only the irregular nouns"},
            },
        },
    },
]

HANDLERS = {
    "decline": tool_decline,
    "check_form": tool_check_form,
    "check_sentence": tool_check_sentence,
    "rules": tool_rules,
    "quiz": tool_quiz,
    "anki_export": tool_anki_export,
    "list_nouns": tool_list_nouns,
}


def handle(request):
    method = request.get("method", "")
    req_id = request.get("id")
    params = request.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {"tools": TOOLS},
        }
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments") or {}
        handler = HANDLERS.get(name)
        if handler is None:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32602,
                          "message": f"unknown tool: {name}"},
            }
        try:
            text = handler(arguments)
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": text}]},
            }
        except Exception as exc:  # noqa: BLE001 - surface as tool error
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text",
                                        "text": f"error: {exc}"}],
                           "isError": True},
            }
    return {
        "jsonrpc": "2.0", "id": req_id,
        "error": {"code": -32601, "message": f"method not found: {method}"},
    }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(request)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
