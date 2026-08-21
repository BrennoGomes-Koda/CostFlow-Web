# CostFlow — Módulo de Importação (Demo)

Estrutura inicial do CostFlow com o primeiro fluxo de entrada de dados separado por responsabilidade.

## Estrutura

- `app.py`: criação e configuração do Flask.
- `routes/imports.py`: rotas do módulo de importação.
- `services/import_service.py`: leitura, validação inicial e preview de arquivos.
- `templates/`: páginas HTML com herança de `base.html`.
- `static/css/app.css`: identidade visual centralizada.
- `static/js/import.js`: comportamento do drag & drop.

## Fluxo demonstrado

1. Dashboard de importações.
2. Nova importação com upload + contexto.
3. Preview e validação inicial.
4. Confirmação do lote.
5. Detalhe/histórico de lote.

## Execução local

```bash
pip install -r requirements.txt
python app.py
```

Acesse `http://localhost:8080`.

## Observação técnica

Nesta demo, o arquivo enviado é mantido apenas em `/tmp/costflow_uploads` para permitir a prévia. Em produção, o próximo passo deve substituir isso por um storage corporativo aprovado (por exemplo, SharePoint ou storage da plataforma) e persistir os metadados dos lotes em uma base real.
