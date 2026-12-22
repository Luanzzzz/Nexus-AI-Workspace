# Backend

Pacote Python do Nexus AI Workspace.

Este diretório contém a API, a persistência e os testes do backend. A integração de IA ainda não foi implementada.

## Ambiente de testes

O desenvolvimento usa o banco `nexus_ai`. Os testes de integração usam outro banco, `nexus_ai_test`, para não gravar no banco de desenvolvimento.

Copie `.env.example` da raiz para `.env` e preencha os valores só na máquina local. O `.env` fica fora do Git. O exemplo versionado usa `CHANGE_ME_LOCAL` e não contém credencial real.

Antes de rodar os testes, aplique as migrations no banco de testes. Os modelos e os testes de integração esperam as tabelas criadas pelo Alembic:

```bash
POSTGRES_DB=nexus_ai_test python -m alembic upgrade head
POSTGRES_DB=nexus_ai_test python -m pytest
```

Testes marcados com `integration` leem o banco em `database_url.database`. Se o nome não for `nexus_ai_test`, o pytest interrompe o setup antes das fixtures e de qualquer SQL. Essa proteção impede o acesso acidental ao banco de desenvolvimento, inclusive quando o `.env` aponta para `nexus_ai`.

### Ingestão de texto e chunks

Envie um arquivo UTF-8 `.txt` pelo endpoint de upload de documentos do workspace.
O envio cria um documento e seus chunks ordenados por `chunk_index` na mesma
transação. Um novo envio cria outro documento. PDFs continuam no fluxo anterior.
`qtd_paginas` é `NULL` quando páginas não se aplicam ou não foram apuradas.

A divisão usa inicialmente 400 tokens estimados, com sobreposição de 50. A
estimativa `len(texto) // 3` é provisória e não corresponde necessariamente ao
limite de tokens de qualquer modelo. A busca dos cortes pressupõe contagens
monótonas conforme o trecho cresce; ao integrar um tokenizer real, valide essa
propriedade ou adapte a busca. Para inspecionar os resultados no banco de
teste, consulte `chunks` filtrando pelo `workspace_id` e `document_id`, ordenando
por `chunk_index`. Execute `python -m pytest tests/unit/services/test_chunking.py`
e os testes de integração com a configuração de banco de teste descrita acima.
