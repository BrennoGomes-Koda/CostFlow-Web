# CostFlow — MDP-ready foundation

Base modular do CostFlow preparada para rodar como **MDP Service** e evoluir para Databricks sem acoplar a UI à persistência.

## O que já existe

- Home minimalista com zero-state para os KPIs.
- Autenticação em duas modalidades:
  - `AUTH_MODE=local` somente para desenvolvimento.
  - `AUTH_MODE=entra` com Microsoft Entra ID / MSAL authorization-code flow.
- Sessão segura, CSRF em ações POST e headers básicos de segurança.
- Módulo de importação separado por camadas:
  - `routes/imports.py`: HTTP/UI.
  - `services/import_service.py`: leitura, validação e qualidade.
  - `repositories/*`: destino dos dados.
- Backend de importação atual `preview`: não persiste arquivo nem dados no container.
- Adapter `DatabricksRepository` isolado e pronto para ser implementado depois.
- `/health` independente de serviços externos para Health Check do MDP.
- Logs em stdout/stderr para coleta pelo MOP.
- `Dockerfile.mdp` seguindo o contrato documentado: linux/amd64, Harbor base, shell, UID numérico não-root.
- Workflow MDP DEV de exemplo com MSS → Harbor via OIDC.

## Estrutura

```text
CostFlow_Web_MDP/
├── app.py
├── config.py
├── routes/
│   ├── auth.py
│   ├── imports.py
│   ├── main.py
│   └── system.py
├── services/
│   ├── auth_service.py
│   ├── authorization_service.py
│   ├── csrf_service.py
│   ├── dashboard_service.py
│   └── import_service.py
├── repositories/
│   ├── base.py
│   ├── preview_repository.py
│   └── databricks_repository.py
├── templates/
├── static/
├── Dockerfile
├── Dockerfile.mdp
└── .github/workflows/mdp-dev.yml
```

## Rodar localmente

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Abra `http://localhost:8080`.

O `.env.example` começa com `AUTH_MODE=local`. Esse modo não usa senha e existe **somente para desenvolvimento**.

## Entra ID em MDP

Para produção/MDP, use uma **Azure App Registration dedicada ao login web** e configure:

```text
AUTH_MODE=entra
AUTH_TENANT_ID=...
AUTH_CLIENT_ID=...
AUTH_CLIENT_SECRET=...   # MSS / SECRET_KEY
AUTH_REDIRECT_URI=https://<host>/auth/callback
AUTH_SCOPES=User.Read
```

A App Registration usada para login web deve ter a redirect URI Web `/auth/callback`. O `AUTH_CLIENT_SECRET` deve entrar no MSS e ser exposto ao service como secret env var.

> A identidade de usuário e a credencial técnica que o backend usará para Microsoft Graph são responsabilidades diferentes. Mantenha-as separadas para não misturar login humano com permissões application/service-to-service.

## Importação hoje

`IMPORT_BACKEND=preview`:

1. recebe CSV/XLSX;
2. processa o arquivo em memória;
3. remove linhas/colunas totalmente vazias;
4. conta duplicidades e células vazias;
5. valida colunas obrigatórias se `IMPORT_REQUIRED_COLUMNS` estiver configurada;
6. renderiza uma prévia;
7. não persiste no filesystem do container.

Isso mantém o serviço stateless para o MDP.

## Evolução para Databricks

A rota e a UI não precisam mudar. Implementar somente `repositories/databricks_repository.py` e então trocar:

```text
IMPORT_BACKEND=databricks
```

O adapter deverá tratar autenticação, catalog/schema/table, estratégia append/merge, schema e auditoria.

## MDP — configuração inicial sugerida

Service:

```text
Port: 8080
Health Check: HTTP /health port 8080
Traffic: HTTP Proxy
Rollout DEV: Regex ^dev-.+
Rollout PROD: Manual + Red-Black
```

Para **autenticação server-side com MSAL**, a aplicação pode ser publicada atrás de HTTP Proxy e precisa conseguir receber a rota `/auth/callback`. Defina a política de autenticação do Proxy de acordo com o desenho aprovado pelo time MDP. Não habilite `No Authentication` em produção sem garantir que a autenticação do próprio CostFlow esteja ativa e testada.

Secrets recomendados no MSS:

```text
costflow-auth
└── AUTH_CLIENT_SECRET

costflow-databricks (futuro)
├── DATABRICKS_TOKEN
└── demais credenciais necessárias
```

Environment variables não sensíveis podem ficar como STATIC.

## Workflow para Harbor

`.github/workflows/mdp-dev.yml` contém placeholders que precisam ser confirmados no MDP:

- `HARBOR_IMAGE`
- `#MSS_GITHUB_ROLE#`
- path MSS `cecostflow-nonprod-kv/...`

Confirme os nomes em **Resources → Container Registry** e **Secret Manager → Connect to Github** antes de fazer push.
