# app/backend/tests/test_export.py

import runpy
import pathlib
import pytest

@pytest.fixture(autouse=True)
def temp_env(tmp_path, monkeypatch):
    # Any output (schema.sql) should go into tmp_path
    monkeypatch.chdir(tmp_path)
    yield

def test_export_generates_schema(tmp_path):
    """
    Running export.py should generate schema.sql in the working directory
    with CREATE TABLE DDL for core tables.
    """
    # Locate export.py under the `app/` package directory
    test_file = pathlib.Path(__file__).resolve()
    project_root = test_file.parents[2]      # /app/app
    export_script = project_root / 'export.py'
    assert export_script.exists(), f"Couldn't find {export_script}"

    # Execute the script as __main__
    runpy.run_path(str(export_script), run_name='__main__')

    # Verify schema.sql was created
    schema_file = tmp_path / 'schema.sql'
    assert schema_file.exists(), "schema.sql was not created"

    content = schema_file.read_text()
    # Check presence of some key tables
    for tbl in ('users', 'roles', 'courses'):
        assert f'CREATE TABLE {tbl}' in content, f"{tbl} DDL missing"

    # Ensure each statement starts with CREATE TABLE
    stmts = [s.strip() for s in content.split(';') if s.strip()]
    for stmt in stmts:
        assert stmt.upper().startswith('CREATE TABLE'), f"Bad DDL: {stmt[:30]}"
