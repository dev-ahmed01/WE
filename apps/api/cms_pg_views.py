"""Versioned, read-only PostgreSQL CMS column views generated from WE/function.

Each page remains a single module_pages row. The views expose form field names
as normal typed PostgreSQL columns, without duplicating content or applying
unreviewed DROP/ALTER statements to business tables.

Run after Alembic during a controlled release, not in a request handler.
"""
import argparse
import json
import os
import re
from pathlib import Path

IDENT = re.compile(r"^[a-z][a-z0-9_]{0,62}$")
VARCHAR = re.compile(r"^varchar\(([1-9][0-9]{0,3})\)$")
SCALARS = {"text": "text", "integer": "integer", "boolean": "boolean"}


def identifier(s):
    if not isinstance(s, str) or not IDENT.fullmatch(s):
        raise ValueError("Invalid SQL identifier: %r" % s)
    return '"' + s + '"'


def column_type(t):
    if t in ("json", "jsonb"):
        return "jsonb"
    if t in SCALARS:
        return SCALARS[t]
    found = VARCHAR.fullmatch(str(t))
    if found and int(found.group(1)) <= 4000:
        return "varchar(%d)" % int(found.group(1))
    raise ValueError("Unsupported column type %r" % t)


def validate(manifest):
    if manifest.get("source") != "we/function":
        raise ValueError("Manifest is not generated from WE/function")
    names, tables = set(), set()
    modules = manifest.get("modules")
    if not isinstance(modules, list) or not modules:
        raise ValueError("No modules defined")
    for mod in modules:
        name, table = mod["name"], mod["table"]
        identifier(name)
        identifier(table)
        if name in names or table in tables or table in ("modules", "pages", "leads", "all_pages"):
            raise ValueError("Duplicate/reserved CMS module or table: %s" % table)
        names.add(name)
        tables.add(table)
        form = {field["name"] for field in mod["admin_form"]}
        cols = [field["name"] for field in mod["columns"]]
        if len(form) != len(mod["admin_form"]) or len(cols) != len(set(cols)) or form != set(cols):
            raise ValueError("%s must have exactly one column per ADMIN_FORM field" % name)
        for field in mod["columns"]:
            identifier(field["name"])
            column_type(field["type"])
    return modules


def statements(manifest):
    modules = validate(manifest)
    yield "CREATE SCHEMA IF NOT EXISTS cms"
    for mod in modules:
        name, table = mod["name"], mod["table"]
        cols = ["p.id AS page_id", "p.title AS page_title", "p.slug AS page_slug", "p.public_path AS page_public_path", "p.active_publication_id AS published_snapshot_id", "p.status AS page_status", "p.updated_at AS page_updated_at"]
        for field in mod["columns"]:
            key = field["name"]
            typ = column_type(field["type"])
            if typ == "jsonb":
                expr = "(p.values::jsonb -> '%s')" % key
            else:
                expr = "NULLIF(p.values::jsonb ->> '%s', '')::%s" % (key, typ)
            cols.append("%s AS %s" % (expr, identifier(key)))
        view = "cms." + identifier(table)
        yield "DROP VIEW IF EXISTS " + view
        yield ("CREATE VIEW %s AS SELECT %s FROM public.module_pages AS p "
               "WHERE p.deleted_at IS NULL AND p.module_name = '%s'"
               ) % (view, ", ".join(cols), name)
    yield "CREATE OR REPLACE VIEW cms.modules AS SELECT name, label, table_name, updated_at FROM public.modules"
    page_types = [m["name"] for m in modules if m.get("singleton") or m["name"] == "legal"]
    where = ", ".join("'%s'" % m for m in page_types)
    yield "DROP VIEW IF EXISTS cms.pages"
    yield ("CREATE VIEW cms.pages AS SELECT id, module_name, title, slug, public_path, active_publication_id, status, "
           "updated_at FROM public.module_pages WHERE deleted_at IS NULL AND module_name IN (%s)") % where
    yield "DROP VIEW IF EXISTS cms.all_pages"
    yield ("CREATE VIEW cms.all_pages AS SELECT id, module_name, title, slug, public_path, active_publication_id, status, "
           "updated_at FROM public.module_pages WHERE deleted_at IS NULL")
    yield ("CREATE OR REPLACE VIEW cms.leads AS SELECT id, created_at, form_key, source_path, "
           "name, email, phone, message, status, fields FROM public.lead_submissions")


def apply(manifest):
    import psycopg
    from psycopg.types.json import Json
    dsn = os.environ.get("DATABASE_URL", "").replace("postgresql+psycopg://", "postgresql://", 1)
    if not dsn.startswith("postgresql://"):
        raise ValueError("A PostgreSQL DATABASE_URL is required")
    with psycopg.connect(dsn) as conn:
        with conn.transaction():
            for m in validate(manifest):
                conn.execute(
                    'INSERT INTO public.modules (name,label,table_name,admin_form,"columns",sections,updated_at) '
                    'VALUES (%s,%s,%s,%s,%s,%s,now()) ON CONFLICT (name) DO UPDATE SET '
                    'label=EXCLUDED.label, table_name=EXCLUDED.table_name, admin_form=EXCLUDED.admin_form, '
                    '"columns"=EXCLUDED."columns", sections=EXCLUDED.sections, updated_at=now()',
                    (m["name"], m.get("label") or m["name"], m["table"], Json(m["admin_form"]),
                     Json(m["columns"]), Json(m["sections"]))
                )
            # Seed fixed pages as drafts in an empty installation. Never
            # overwrite or publish existing live pages or imported data.
            for name, slug, title in (("home", "home", "Home"), ("enquiry", "enquiry", "Enquiry")):
                if any(m["name"] == name for m in manifest["modules"]):
                    conn.execute(
                        'INSERT INTO public.module_pages (module_name,title,slug,"values",status,created_at,updated_at) '
                        "VALUES (%s,%s,%s,'{}'::json,'draft',now(),now()) ON CONFLICT (slug) DO NOTHING",
                        (name, title, slug)
                    )
            for sql in statements(manifest):
                conn.execute(sql)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", default=os.environ.get("WE_MANIFEST_PATH", "/app/function/modules.manifest.json"))
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--check", action="store_true")
    choice.add_argument("--sql", action="store_true")
    choice.add_argument("--apply", action="store_true")
    args = p.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    sql = list(statements(manifest))
    if args.sql:
        print(";\n".join(sql) + ";")
    elif args.apply:
        apply(manifest)
        print("Applied %d read-only CMS views" % (len(manifest["modules"]) + 4))
    else:
        print("Valid: %d modules; %d SQL statements" % (len(manifest["modules"]), len(sql)))


if __name__ == "__main__":
    main()
