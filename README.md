# Catálogo de Dados - Apache Atlas

Sistema de catalogação automática de metadados que integra PostgreSQL com Apache Atlas.

## Descrição

Este projeto implementa:
- Cliente para API REST do Apache Atlas
- Extração de metadados do PostgreSQL Northwind
- Catalogação automática de databases, tabelas e colunas
- Criação de linhagem de dados via foreign keys
- Geração de relatórios em JSON e CSV

## Estrutura

```
├── README.md
├── requirements.txt
├── config.py
├── atlas_client.py
├── postgres_extractor.py
├── data_catalogger.py
├── discovery_report.py
└── main.py
```

## Instalação

```bash
# Instalar dependências
pip install -r requirements.txt

# Iniciar serviços (Docker)
docker-compose up -d
```

Aguarde 5-10 minutos para inicialização do Atlas.

**Serviços:**
- Apache Atlas: http://localhost:21000 (admin/admin)
- PostgreSQL: localhost:2001 (postgres/postgres)

## Uso

```bash
python main.py
```

O script irá:
1. Extrair metadados do PostgreSQL
2. Criar entidades no Atlas
3. Gerar relatórios em JSON e CSV

## Componentes

### AtlasClient
- `search_entities(query)` - Buscar entidades
- `create_entity(entity_data)` - Criar entidade
- `get_entity(guid)` - Obter entidade por GUID
- `get_lineage(guid)` - Obter linhagem

### PostgreSQLExtractor
- `get_all_tables()` - Listar tabelas
- `get_table_columns(table)` - Obter colunas
- `get_primary_keys(table)` - Obter PKs
- `get_foreign_keys(table)` - Obter FKs

### DataCatalogger
- `catalog_all_tables()` - Cataloga automaticamente

### DiscoveryReport
- `generate_report()` - Gera relatórios em JSON e CSV

## Configuração

Arquivo `config.py`:
```python
ATLAS_CONFIG = {
    "url": "http://localhost:21000",
    "username": "admin", 
    "password": "admin"
}

POSTGRES_CONFIG = {
    "host": "localhost",
    "port": 2001,
    "database": "northwind",
    "user": "postgres",
    "password": "postgres"
}
```

