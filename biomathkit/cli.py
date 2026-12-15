import argparse
import json
import logging
import os
import secrets
import sys
from typing import Any

from . import __version__, catalog
from .calculators.optimization import SolverUnavailable
from .config import ConfigurationError, Settings
from .core import BUNDLED, MANIFEST, DatasetUnavailable, verify_data
from .install import CLIENTS, InstallError, install
from .quantities import NUTRIENTS
from .registry import POPULATIONS, dispatch


def value(raw: str) -> Any:
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def main() -> None:
    parser = argparse.ArgumentParser(prog="biomathkit")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("version", "verify", "nutrients", "populations"):
        sub.add_parser(name)
    modes = ("grouped", "full", "compact", "search")
    setup = sub.add_parser("install", help="Register BioMathKit in one AI client's user settings")
    setup.add_argument("client", choices=CLIENTS)
    setup.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the target file and new registration without writing",
    )
    setup.add_argument(
        "--mode", choices=modes, default="grouped", help="MCP tool layout (default: grouped)"
    )
    mcp = sub.add_parser("mcp", help="Start the local MCP server")
    mcp.add_argument(
        "--mode",
        "--model",
        choices=modes,
        default="grouped",
        help="Tool discovery layout. Use full for one tool per calculator (default: grouped).",
    )
    sub.add_parser("key").add_argument("action", choices=["generate"])
    sub.add_parser("preflight").add_argument("--require-auth", action="store_true")
    serve = sub.add_parser("serve")
    serve.add_argument("--host")
    serve.add_argument("--port", type=int)
    sub.add_parser("list").add_argument("--population", choices=list(POPULATIONS))
    sub.add_parser("describe").add_argument("calculator")
    calc = sub.add_parser("calculate")
    calc.add_argument("calculator")
    calc.add_argument("fields", nargs=argparse.REMAINDER)
    for cmd in ("mcp", "list", "describe", "calculate", "verify"):
        sub.choices[cmd].add_argument(
            "--include-specialist",
            action="store_true",
            help="Include research-only specialist calculations",
        )
    args = parser.parse_args()
    enabled = getattr(args, "include_specialist", False)
    methods = catalog(include_specialist=enabled)
    if args.cmd in ("calculate", "describe") and args.calculator not in methods:
        parser.error("Unknown calculator in this catalog")
    try:
        if args.cmd == "version":
            print(__version__)
        elif args.cmd in ("nutrients", "populations"):
            print(json.dumps(NUTRIENTS if args.cmd == "nutrients" else POPULATIONS, indent=2))
        elif args.cmd == "key":
            print(secrets.token_hex(32))
        elif args.cmd == "list":
            for s in methods.values():
                if s.supports(args.population):
                    print(s.slug)
        elif args.cmd == "describe":
            s = methods[args.calculator]
            print(
                json.dumps(
                    dict(
                        **s.info(),
                        inputs=s.request.model_json_schema(),
                        outputs=s.response.model_json_schema(),
                    ),
                    indent=2,
                )
            )
        elif args.cmd == "calculate":
            if args.fields == ["--stdin"]:
                payload = json.load(sys.stdin)
                if not isinstance(payload, dict):
                    raise ValueError("JSON object required")
                print(json.dumps(dispatch(methods, args.calculator, payload), indent=2))
                return
            if len(args.fields) % 2 or any(not key.startswith("--") for key in args.fields[::2]):
                parser.error("Use --field-name value pairs")
            inputs = {
                k[2:].replace("-", "_"): value(v)
                for k, v in zip(args.fields[::2], args.fields[1::2], strict=True)
            }
            print(json.dumps(dispatch(methods, args.calculator, inputs), indent=2))
        elif args.cmd == "install":
            print(install(args.client, args.mode, args.dry_run))
        elif args.cmd == "mcp":
            from .mcp import build_mcp

            verify_data()
            build_mcp(mode=args.mode, include_specialist=enabled).run(
                transport="stdio", show_banner=False
            )
        elif args.cmd == "verify":
            try:
                checked = verify_data()
            except (OSError, RuntimeError) as exc:
                parser.error(str(exc))
            for s in methods.values():
                s.request.model_json_schema()
                s.response.model_json_schema()
            optional = MANIFEST.keys() - BUNDLED
            installed = checked & optional
            missing = len(optional - checked)
            print(f"{len(methods)} calculation contracts verified")
            print(f"{len(checked & BUNDLED)}/{len(BUNDLED)} bundled datasets verified")
            if installed:
                print(f"{len(installed)}/{len(optional)} optional datasets verified")
            if missing:
                noun = "dataset" if missing == 1 else "datasets"
                print(f"{missing} optional {noun} available for installation")
        elif args.cmd == "preflight":
            cfg = Settings(require_auth=args.require_auth)
            methods = catalog(include_specialist=cfg.specialist)
            print(
                f"Preflight passed. Authentication {'enabled' if cfg.keys else 'disabled'}, {len(methods)} methods"
            )
        else:
            import uvicorn

            from .api import create_app

            env = dict(os.environ)
            if args.host:
                env["BIOMATHKIT_HOST"] = args.host
            if args.port is not None:
                env["BIOMATHKIT_PORT"] = str(args.port)
            cfg = Settings(env)
            logging.basicConfig(level=cfg.log_level, format="%(message)s")
            uvicorn.run(
                create_app(cfg),
                host=cfg.host,
                port=cfg.port,
                access_log=False,
                log_level=cfg.log_level.lower(),
                proxy_headers=bool(cfg.proxies),
                forwarded_allow_ips=cfg.proxies,
                root_path=cfg.root,
            )
    except (ConfigurationError, DatasetUnavailable, SolverUnavailable, InstallError) as exc:
        parser.error(str(exc))
    except ValueError:
        parser.error("Invalid input or configuration. Check the method schema.")
