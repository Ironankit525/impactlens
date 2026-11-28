"""Apply the reviewed private schema and create a restricted runtime role.

Uses an ignored local .env. Never prints connection strings or passwords.
"""
from __future__ import annotations

import os
import secrets
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit

import psycopg
from dotenv import dotenv_values
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
ROLE = "impactlens_api"


def update_env(key: str, value: str) -> None:
    path = ROOT / ".env"
    lines = path.read_text().splitlines()
    found = False
    for index, line in enumerate(lines):
        if line.startswith(f"{key}="):
            lines[index] = f"{key}={value}"
            found = True
    if not found:
        lines.append(f"{key}={value}")
    temp = ROOT / ".env.tmp"
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as out:
        out.write("\n".join(lines) + "\n")
    os.replace(temp, path)
    os.chmod(path, 0o600)


def main() -> None:
    admin_url = dotenv_values(ROOT / ".env").get("IMPORT_DATABASE_URL")
    if not admin_url:
        raise RuntimeError("IMPORT_DATABASE_URL is absent")
    parsed = urlsplit(admin_url)
    username = parsed.username or ""
    if not username.startswith("postgres."):
        raise RuntimeError("Expected the Supabase Session pooler admin username")
    project_ref = username.split(".", 1)[1]
    with psycopg.connect(admin_url, connect_timeout=10, sslmode="require") as conn:
        if not conn.pgconn.ssl_in_use:
            raise RuntimeError("Client TLS was not negotiated")
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM information_schema.schemata WHERE schema_name='impactlens'")
            if cur.fetchone()[0] == 0:
                cur.execute((ROOT / "supabase/migrations/001_initial.sql").read_text())
        conn.commit()
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (ROLE,))
            exists = cur.fetchone() is not None
            if exists:
                raise RuntimeError("Runtime role already exists; refusing to overwrite its password")
            password = secrets.token_urlsafe(40)
            cur.execute(sql.SQL("CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS PASSWORD {}").format(sql.Identifier(ROLE), sql.Literal(password)))
            cur.execute(sql.SQL("GRANT USAGE ON SCHEMA impactlens TO {}").format(sql.Identifier(ROLE)))
            cur.execute(sql.SQL("GRANT SELECT ON ALL TABLES IN SCHEMA impactlens TO {}").format(sql.Identifier(ROLE)))
            cur.execute(sql.SQL("GRANT INSERT ON impactlens.simulation_runs TO {}").format(sql.Identifier(ROLE)))
        conn.commit()
    host = parsed.hostname or ""
    port = parsed.port or 5432
    netloc = f"{quote(ROLE + '.' + project_ref)}:{quote(password, safe='')}@{host}:{port}"
    runtime_url = urlunsplit((parsed.scheme, netloc, parsed.path, parsed.query, parsed.fragment))
    update_env("DATABASE_URL", runtime_url)
    with psycopg.connect(runtime_url, connect_timeout=10, sslmode="require") as conn:
        if not conn.pgconn.ssl_in_use:
            raise RuntimeError("Runtime TLS was not negotiated")
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, has_schema_privilege(current_user, 'impactlens', 'USAGE'), has_table_privilege(current_user, 'impactlens.components', 'SELECT'), has_table_privilege(current_user, 'impactlens.components', 'INSERT'), has_table_privilege(current_user, 'impactlens.simulation_runs', 'INSERT')")
            who, schema_use, read_components, write_components, write_runs = cur.fetchone()
            if who != ROLE or not (schema_use and read_components and write_runs) or write_components:
                raise RuntimeError("Restricted runtime grants did not pass")
    print("ImpactLens schema applied; restricted runtime role created; TLS and grants verified.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - CLI must not print a credential-bearing exception
        print(f"Bootstrap failed: {type(exc).__name__}, SQLSTATE={getattr(exc, 'sqlstate', None)}")
        raise SystemExit(1) from None
