from datetime import date, datetime, timedelta, timezone

# 1. Health Check
def test_01_root_health_check(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["sistema"] == "BJJEventOS API"
    assert res.json()["status"] == "online"

# 2. Cadastro de Usuário
def test_02_cadastro_usuario_sucesso(client):
    payload = {
        "nome": "Marcus Buchecha",
        "email": "buchecha@bjj.com",
        "senha": "senhaSegura123",
        "perfil": "atleta"
    }
    res = client.post("/api/v1/usuarios", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "buchecha@bjj.com"
    assert data["perfil"] == "atleta"
    assert "senha" not in data

# 3. RN01: E-mail Duplicado Erro
def test_03_rn01_erro_email_duplicado(client):
    payload = {"nome": "Marcus", "email": "duplicado@bjj.com", "senha": "123", "perfil": "atleta"}
    client.post("/api/v1/usuarios", json=payload)
    res = client.post("/api/v1/usuarios", json=payload)
    assert res.status_code == 400
    assert "erro" in res.json()

# 4. Login Sucesso -> Token JWT
def test_04_login_sucesso_retorna_jwt(client):
    client.post("/api/v1/usuarios", json={"nome": "Rodolfo", "email": "rodolfo@bjj.com", "senha": "pass", "perfil": "atleta"})
    res = client.post("/api/v1/auth/login", data={"username": "rodolfo@bjj.com", "password": "pass"})
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

# 5. Login Credenciais Incorretas -> Erro
def test_05_login_credenciais_incorretas_erro(client):
    res = client.post("/api/v1/auth/login", data={"username": "naoexiste@bjj.com", "password": "wrong"})
    assert res.status_code == 400

# 6. Consultar Meus Dados Autenticado
def test_06_consultar_meus_dados_autenticado(client):
    client.post("/api/v1/usuarios", json={"nome": "Mendes", "email": "mendes@bjj.com", "senha": "pass", "perfil": "atleta"})
    token = client.post("/api/v1/auth/login", data={"username": "mendes@bjj.com", "password": "pass"}).json()["access_token"]
    res = client.get("/api/v1/usuarios/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json()["email"] == "mendes@bjj.com"

# 7. Erro 401 Unauthorized (Sem Token)
def test_07_erro_401_unauthorized_sem_token(client):
    res = client.get("/api/v1/usuarios/me")
    assert res.status_code == 401

# 8. Erro 401 Unauthorized (Token Inválido)
def test_08_erro_401_unauthorized_token_invalido(client):
    res = client.get("/api/v1/usuarios/me", headers={"Authorization": "Bearer token_falso_invalido"})
    assert res.status_code == 401

# 9. Erro 403 Forbidden (Atleta tenta listar usuários)
def test_09_erro_403_forbidden_atleta_tenta_listar_usuarios(client):
    client.post("/api/v1/usuarios", json={"nome": "Atleta", "email": "atleta@bjj.com", "senha": "pass", "perfil": "atleta"})
    token = client.post("/api/v1/auth/login", data={"username": "atleta@bjj.com", "password": "pass"}).json()["access_token"]
    res = client.get("/api/v1/usuarios", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403

# 10. Erro 403 Forbidden (Atleta tenta criar evento)
def test_10_erro_403_forbidden_atleta_tenta_criar_evento(client):
    client.post("/api/v1/usuarios", json={"nome": "Atleta", "email": "atleta2@bjj.com", "senha": "pass", "perfil": "atleta"})
    token = client.post("/api/v1/auth/login", data={"username": "atleta2@bjj.com", "password": "pass"}).json()["access_token"]
    evento_payload = {
        "nome": "Torneio Proibido", "local_ginasio": "Ginásio",
        "data_evento": datetime.now(timezone.utc).isoformat(),
        "data_limite_inscricao": datetime.now(timezone.utc).isoformat(),
        "data_checagem_geral": datetime.now(timezone.utc).isoformat()
    }
    res = client.post("/api/v1/eventos", json=evento_payload, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403

# 11. Organizador Cria Evento e Categoria com Sucesso
def test_11_organizador_cria_evento_e_categoria_sucesso(client):
    client.post("/api/v1/usuarios", json={"nome": "CBJJ Org", "email": "cbjj@bjj.com", "senha": "pass", "perfil": "organizador"})
    token = client.post("/api/v1/auth/login", data={"username": "cbjj@bjj.com", "password": "pass"}).json()["access_token"]
    
    evento_payload = {
        "nome": "BJJ Brazilian National 2026",
        "local_ginasio": "Ginásio do Ibirapuera",
        "data_evento": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "data_limite_inscricao": (datetime.now(timezone.utc) + timedelta(days=20)).isoformat(),
        "data_checagem_geral": (datetime.now(timezone.utc) + timedelta(days=25)).isoformat(),
        "qtd_tatames": 6
    }
    res_evt = client.post("/api/v1/eventos", json=evento_payload, headers={"Authorization": f"Bearer {token}"})
    assert res_evt.status_code == 201
    evt_id = res_evt.json()["id"]

    cat_payload = {
        "modalidade": "Gi", "genero": "Masculino", "divisao_idade": "Adulto",
        "faixa": "Preta", "nome_categoria": "Meio-Pesado", "peso_limite_kg": 88.3
    }
    res_cat = client.post(f"/api/v1/eventos/{evt_id}/categorias", json=cat_payload, headers={"Authorization": f"Bearer {token}"})
    assert res_cat.status_code == 201
    assert res_cat.json()["nome_categoria"] == "Meio-Pesado"

# 12. Atleta Preenche Ficha Biométrica
def test_12_atleta_preenche_e_atualiza_perfil_biometrico(client):
    client.post("/api/v1/usuarios", json={"nome": "Mica Galvão", "email": "mica@bjj.com", "senha": "pass", "perfil": "atleta"})
    token = client.post("/api/v1/auth/login", data={"username": "mica@bjj.com", "password": "pass"}).json()["access_token"]

    perfil_payload = {
        "data_nascimento": "2003-10-25", "genero": "Masculino", "faixa": "Preta",
        "peso_atual_kg": 76.5, "academia_equipe": "Melqui Galvão Jiu-Jitsu"
    }
    res = client.post("/api/v1/atleta/perfil", json=perfil_payload, headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 201
    assert res.json()["academia_equipe"] == "Melqui Galvão Jiu-Jitsu"

# 13. Inscrição de Atleta em Categoria Compatível
def test_13_inscricao_atleta_categoria_peso_compativel_sucesso(client):
    # Setup Organizador + Evento + Categoria
    client.post("/api/v1/usuarios", json={"nome": "Org", "email": "org13@bjj.com", "senha": "pass", "perfil": "organizador"})
    token_org = client.post("/api/v1/auth/login", data={"username": "org13@bjj.com", "password": "pass"}).json()["access_token"]
    evt_id = client.post("/api/v1/eventos", json={"nome": "Open", "local_ginasio": "Arena", "data_evento": datetime.now(timezone.utc).isoformat(), "data_limite_inscricao": datetime.now(timezone.utc).isoformat(), "data_checagem_geral": datetime.now(timezone.utc).isoformat()}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]
    cat_id = client.post(f"/api/v1/eventos/{evt_id}/categorias", json={"modalidade": "Gi", "genero": "Masculino", "divisao_idade": "Adulto", "faixa": "Preta", "nome_categoria": "Leve", "peso_limite_kg": 76.0}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]

    # Setup Atleta
    client.post("/api/v1/usuarios", json={"nome": "Atleta Leve", "email": "leve@bjj.com", "senha": "pass", "perfil": "atleta"})
    token_atl = client.post("/api/v1/auth/login", data={"username": "leve@bjj.com", "password": "pass"}).json()["access_token"]
    client.post("/api/v1/atleta/perfil", json={"data_nascimento": "2000-01-01", "genero": "Masculino", "faixa": "Preta", "peso_atual_kg": 75.5, "academia_equipe": "Dream Art"}, headers={"Authorization": f"Bearer {token_atl}"})

    res_insc = client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {token_atl}"})
    assert res_insc.status_code == 201
    assert res_insc.json()["status_pesagem"] == "Aguardando"

# 14. RN04: Erro de Inscrição Acima do Peso Limite
def test_14_rn04_erro_inscricao_atleta_acima_do_peso_limite(client):
    client.post("/api/v1/usuarios", json={"nome": "Org", "email": "org14@bjj.com", "senha": "pass", "perfil": "organizador"})
    token_org = client.post("/api/v1/auth/login", data={"username": "org14@bjj.com", "password": "pass"}).json()["access_token"]
    evt_id = client.post("/api/v1/eventos", json={"nome": "Open", "local_ginasio": "Arena", "data_evento": datetime.now(timezone.utc).isoformat(), "data_limite_inscricao": datetime.now(timezone.utc).isoformat(), "data_checagem_geral": datetime.now(timezone.utc).isoformat()}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]
    cat_id = client.post(f"/api/v1/eventos/{evt_id}/categorias", json={"modalidade": "Gi", "genero": "Masculino", "divisao_idade": "Adulto", "faixa": "Preta", "nome_categoria": "Galo", "peso_limite_kg": 57.5}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]

    client.post("/api/v1/usuarios", json={"nome": "Pesado", "email": "pesado@bjj.com", "senha": "pass", "perfil": "atleta"})
    token_atl = client.post("/api/v1/auth/login", data={"username": "pesado@bjj.com", "password": "pass"}).json()["access_token"]
    client.post("/api/v1/atleta/perfil", json={"data_nascimento": "1995-01-01", "genero": "Masculino", "faixa": "Preta", "peso_atual_kg": 90.0, "academia_equipe": "Alliance"}, headers={"Authorization": f"Bearer {token_atl}"})

    res = client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {token_atl}"})
    assert res.status_code == 400
    assert "excede o limite" in res.json()["mensagem"]

# 15. RN07: Veto a Inscrição Duplicada na Mesma Categoria
def test_15_rn07_erro_inscricao_duplicada_mesma_categoria(client):
    client.post("/api/v1/usuarios", json={"nome": "Org", "email": "org15@bjj.com", "senha": "pass", "perfil": "organizador"})
    token_org = client.post("/api/v1/auth/login", data={"username": "org15@bjj.com", "password": "pass"}).json()["access_token"]
    evt_id = client.post("/api/v1/eventos", json={"nome": "Open", "local_ginasio": "Arena", "data_evento": datetime.now(timezone.utc).isoformat(), "data_limite_inscricao": datetime.now(timezone.utc).isoformat(), "data_checagem_geral": datetime.now(timezone.utc).isoformat()}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]
    cat_id = client.post(f"/api/v1/eventos/{evt_id}/categorias", json={"modalidade": "Gi", "genero": "Masculino", "divisao_idade": "Adulto", "faixa": "Preta", "nome_categoria": "Absoluto", "peso_limite_kg": None}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]

    client.post("/api/v1/usuarios", json={"nome": "Atleta Dup", "email": "dup@bjj.com", "senha": "pass", "perfil": "atleta"})
    token_atl = client.post("/api/v1/auth/login", data={"username": "dup@bjj.com", "password": "pass"}).json()["access_token"]
    client.post("/api/v1/atleta/perfil", json={"data_nascimento": "1998-01-01", "genero": "Masculino", "faixa": "Preta", "peso_atual_kg": 80.0, "academia_equipe": "Gracie Barra"}, headers={"Authorization": f"Bearer {token_atl}"})

    client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {token_atl}"})
    res_dup = client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {token_atl}"})
    assert res_dup.status_code == 400
    assert "já está inscrito" in res_dup.json()["mensagem"]

# 16. Organizador Gera Chaves com Separação de Equipe (RN10)
def test_16_organizador_gera_chaves_luta_com_separacao_equipe(client):
    client.post("/api/v1/usuarios", json={"nome": "Org", "email": "org16@bjj.com", "senha": "pass", "perfil": "organizador"})
    token_org = client.post("/api/v1/auth/login", data={"username": "org16@bjj.com", "password": "pass"}).json()["access_token"]
    evt_id = client.post("/api/v1/eventos", json={"nome": "Grand Prix", "local_ginasio": "Ginásio", "data_evento": datetime.now(timezone.utc).isoformat(), "data_limite_inscricao": datetime.now(timezone.utc).isoformat(), "data_checagem_geral": datetime.now(timezone.utc).isoformat()}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]
    cat_id = client.post(f"/api/v1/eventos/{evt_id}/categorias", json={"modalidade": "Gi", "genero": "Masculino", "divisao_idade": "Adulto", "faixa": "Preta", "nome_categoria": "Médio", "peso_limite_kg": 82.3}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]

    # Inscritos de equipes diferentes
    client.post("/api/v1/usuarios", json={"nome": "Lutador 1", "email": "l1@bjj.com", "senha": "pass", "perfil": "atleta"})
    t1 = client.post("/api/v1/auth/login", data={"username": "l1@bjj.com", "password": "pass"}).json()["access_token"]
    client.post("/api/v1/atleta/perfil", json={"data_nascimento": "1995-01-01", "genero": "Masculino", "faixa": "Preta", "peso_atual_kg": 81.0, "academia_equipe": "Alliance"}, headers={"Authorization": f"Bearer {t1}"})
    client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {t1}"})

    client.post("/api/v1/usuarios", json={"nome": "Lutador 2", "email": "l2@bjj.com", "senha": "pass", "perfil": "atleta"})
    t2 = client.post("/api/v1/auth/login", data={"username": "l2@bjj.com", "password": "pass"}).json()["access_token"]
    client.post("/api/v1/atleta/perfil", json={"data_nascimento": "1996-01-01", "genero": "Masculino", "faixa": "Preta", "peso_atual_kg": 81.5, "academia_equipe": "Checkmat"}, headers={"Authorization": f"Bearer {t2}"})
    client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {t2}"})

    res_chaves = client.post(f"/api/v1/eventos/{evt_id}/gerar-chaves", headers={"Authorization": f"Bearer {token_org}"})
    assert res_chaves.status_code == 200
    assert "Chaves geradas" in res_chaves.json()["mensagem"]

# 17. Organizador Lança Resultado da Luta com Sucesso
def test_17_organizador_lanca_resultado_luta_sucesso(client):
    client.post("/api/v1/usuarios", json={"nome": "Org", "email": "org17@bjj.com", "senha": "pass", "perfil": "organizador"})
    token_org = client.post("/api/v1/auth/login", data={"username": "org17@bjj.com", "password": "pass"}).json()["access_token"]
    evt_id = client.post("/api/v1/eventos", json={"nome": "Copa", "local_ginasio": "Ginásio", "data_evento": datetime.now(timezone.utc).isoformat(), "data_limite_inscricao": datetime.now(timezone.utc).isoformat(), "data_checagem_geral": datetime.now(timezone.utc).isoformat()}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]
    cat_id = client.post(f"/api/v1/eventos/{evt_id}/categorias", json={"modalidade": "Gi", "genero": "Masculino", "divisao_idade": "Adulto", "faixa": "Preta", "nome_categoria": "Pesado", "peso_limite_kg": 94.3}, headers={"Authorization": f"Bearer {token_org}"}).json()["id"]

    client.post("/api/v1/usuarios", json={"nome": "A1", "email": "a1@bjj.com", "senha": "pass", "perfil": "atleta"})
    t1 = client.post("/api/v1/auth/login", data={"username": "a1@bjj.com", "password": "pass"}).json()["access_token"]
    u1_id = client.get("/api/v1/usuarios/me", headers={"Authorization": f"Bearer {t1}"}).json()["id"]
    client.post("/api/v1/atleta/perfil", json={"data_nascimento": "1990-01-01", "genero": "Masculino", "faixa": "Preta", "peso_atual_kg": 93.0, "academia_equipe": "Atos"}, headers={"Authorization": f"Bearer {t1}"})
    client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {t1}"})

    client.post("/api/v1/usuarios", json={"nome": "A2", "email": "a2@bjj.com", "senha": "pass", "perfil": "atleta"})
    t2 = client.post("/api/v1/auth/login", data={"username": "a2@bjj.com", "password": "pass"}).json()["access_token"]
    client.post("/api/v1/atleta/perfil", json={"data_nascimento": "1991-01-01", "genero": "Masculino", "faixa": "Preta", "peso_atual_kg": 93.5, "academia_equipe": "GFTeam"}, headers={"Authorization": f"Bearer {t2}"})
    client.post("/api/v1/inscricoes", json={"categoria_id": cat_id}, headers={"Authorization": f"Bearer {t2}"})

    client.post(f"/api/v1/eventos/{evt_id}/gerar-chaves", headers={"Authorization": f"Bearer {token_org}"})
    chaves = client.get(f"/api/v1/eventos/{evt_id}/chaves").json()
    luta_id = chaves[0]["id"]

    res_luta = client.put(f"/api/v1/lutas/{luta_id}/resultado", json={"vencedor_id": u1_id, "metodo_vitoria": "Finalização", "placar_detalhado": "Armlock a 2min30s"}, headers={"Authorization": f"Bearer {token_org}"})
    assert res_luta.status_code == 200
    assert res_luta.json()["vencedor_id"] == u1_id
    assert res_luta.json()["metodo_vitoria"] == "Finalização"

# 18. Erro 404 Evento Inexistente
def test_18_erro_404_evento_inexistente(client):
    res = client.get("/api/v1/eventos/999999")
    assert res.status_code == 404
    assert res.json()["erro"] == "EntidadeNaoEncontradaError"
