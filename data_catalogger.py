"""
Tarefa 3: Catalogador Automático
Classe para catalogar automaticamente metadados do PostgreSQL no Apache Atlas
"""

from atlas_client import AtlasClient
from postgres_extractor import PostgreSQLExtractor


class DataCatalogger:
    """Catalogador automático de dados no Apache Atlas"""
    
    def __init__(self, atlas_client, postgres_extractor):
        """
        Inicializa o catalogador
        
        Args:
            atlas_client (AtlasClient): Cliente do Atlas
            postgres_extractor (PostgreSQLExtractor): Extrator de metadados PostgreSQL
        """
        self.atlas = atlas_client
        self.extractor = postgres_extractor
        self.database_guid = None
    
    def create_database(self, database_name):
        """
        Cria entidade de banco de dados no Atlas
        
        Args:
            database_name (str): Nome do banco de dados
            
        Returns:
            str: GUID da entidade criada
        """
        qualified_name = f"{database_name}_postgres@cluster1"
        
        db_entity = {
            "typeName": "hive_db",
            "attributes": {
                "name": database_name,
                "qualifiedName": qualified_name,
                "clusterName": "cluster1",
                "owner": "postgres"
            }
        }
        
        result = self.atlas.create_entity(db_entity)
        guid = list(result['guidAssignments'].values())[0]
        print(f"Database criado: {database_name}")
        return guid
    
    def create_table(self, table_metadata, database_guid):
        """
        Cria entidade de tabela no Atlas
        
        Args:
            table_metadata (dict): Metadados da tabela
            database_guid (str): GUID do database pai
            
        Returns:
            str: GUID da entidade criada
        """
        table_name = table_metadata['table_name']
        qualified_name = f"{self.extractor.database}.{table_name}@cluster1"
        
        table_entity = {
            "typeName": "hive_table",
            "attributes": {
                "name": table_name,
                "qualifiedName": qualified_name,
                "db": {"guid": database_guid},
                "owner": "postgres"
            }
        }
        
        result = self.atlas.create_entity(table_entity)
        guid = list(result['guidAssignments'].values())[0]
        print(f"Tabela criada: {table_name}")
        return guid
    
    def create_columns(self, table_metadata, table_guid):
        """
        Cria entidades de colunas no Atlas
        
        Args:
            table_metadata (dict): Metadados da tabela
            table_guid (str): GUID da tabela pai
        """
        table_name = table_metadata['table_name']
        columns = table_metadata['columns']
        
        for col in columns:
            qualified_name = f"{self.extractor.database}.{table_name}.{col['name']}@cluster1"
            
            column_entity = {
                "typeName": "hive_column",
                "attributes": {
                    "name": col['name'],
                    "qualifiedName": qualified_name,
                    "table": {"guid": table_guid},
                    "type": col['type'],
                    "position": col['position']
                }
            }
            
            self.atlas.create_entity(column_entity)
        
        print(f"Colunas criadas para tabela {table_name}")
    
    def create_lineage(self, table_metadata, table_guid, tables_guids):
        """
        Cria linhagem entre tabelas relacionadas via foreign keys
        
        Args:
            table_metadata (dict): Metadados da tabela
            table_guid (str): GUID da tabela
            tables_guids (dict): Dicionário com GUIDs de todas as tabelas
        """
        table_name = table_metadata['table_name']
        foreign_keys = table_metadata['foreign_keys']
        
        for fk in foreign_keys:
            referenced_table = fk['referenced_table']
            
            if referenced_table in tables_guids:
                process_name = f"{table_name}_to_{referenced_table}"
                qualified_name = f"{process_name}@cluster1"
                
                lineage_entity = {
                    "typeName": "Process",
                    "attributes": {
                        "name": process_name,
                        "qualifiedName": qualified_name,
                        "inputs": [{"guid": tables_guids[referenced_table]}],
                        "outputs": [{"guid": table_guid}]
                    }
                }
                
                self.atlas.create_entity(lineage_entity)
                print(f"Linhagem criada: {table_name} <- {referenced_table}")
    
    def catalog_all_tables(self):
        """
        Cataloga todas as tabelas do banco de dados no Atlas
        
        Returns:
            dict: Estatísticas da catalogação
        """
        # Extrair metadados do PostgreSQL
        metadata = self.extractor.extract_all_metadata()
        database_name = metadata['database']
        tables = metadata['tables']
        
        # Criar database
        self.database_guid = self.create_database(database_name)
        
        # Criar tabelas
        tables_guids = {}
        for table_name, table_metadata in tables.items():
            table_guid = self.create_table(table_metadata, self.database_guid)
            tables_guids[table_name] = table_guid
            
            # Criar colunas
            self.create_columns(table_metadata, table_guid)
        
        # Criar linhagem
        for table_name, table_metadata in tables.items():
            if table_metadata['foreign_keys']:
                self.create_lineage(
                    table_metadata, 
                    tables_guids[table_name], 
                    tables_guids
                )
        
        return {
            'database_name': database_name,
            'tables_created': len(tables)
        }
