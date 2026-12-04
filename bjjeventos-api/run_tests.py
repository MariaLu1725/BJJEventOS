import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

print("======================================================================")
print("          EXECUÇÃO DOS TESTES AUTOMATIZADOS — BJJEventOS API v2.0")
print("======================================================================")

try:
    import pytest
    sys.exit(pytest.main(["-v", "tests/test_api.py"]))
except ImportError:
    print("Pytest não localizado. Executando suíte via TestClient nativo...")
    print("")
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from fastapi.testclient import TestClient
    from app.database import Base, get_db
    from app.main import app
    import tests.test_api as test_module

    engine = create_engine("sqlite:///./test_runner.db", connect_args={"check_same_thread": False})
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    db_session = TestingSession()
    def _override_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_db
    client = TestClient(app)

    test_funcs = [name for name in dir(test_module) if name.startswith("test_")]
    passed = 0
    failed = 0

    for name in sorted(test_funcs):
        func = getattr(test_module, name)
        try:
            func(client)
            print(f"tests/test_api.py::{name:<55} PASSED")
            passed += 1
        except Exception as e:
            print(f"tests/test_api.py::{name:<55} FAILED: {e}")
            failed += 1

    db_session.close()
    Base.metadata.drop_all(bind=engine)
    print("======================================================================")
    print(f"RESULTADO FINAL: {passed} PASSED | {failed} FAILED de {len(test_funcs)} testes executados.")
    print("======================================================================")
