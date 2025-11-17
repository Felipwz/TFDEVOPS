"""
Tarefa 2: Extrator de Metadados
Classe para extrair metadados do PostgreSQL Northwind
"""

import psycopg2


class PostgreSQLExtractor:
    """Extrator de metadados do PostgreSQL"""
    
    def __init__(self, host, port, database, user, password):
        """
        Inicializa o extrator PostgreSQL
        
        Args:
            host (str): Host do PostgreSQL
            port (int): Porta do PostgreSQL
            database (str): Nome do banco de dados
            user (str): Usuário
            password (str): Senha
        """
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection = None
    
    def connect(self):
        """Estabelece conexão com o banco de dados"""
        try:
            self.connection = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
        except psycopg2.Error as e:
            print(f"Erro ao conectar ao PostgreSQL: {e}")
            raise
    
    def disconnect(self):
        """Fecha conexão com o banco de dados"""
        if self.connection:
            self.connection.close()
    
    def get_all_tables(self):
        """
        Obtém lista de todas as tabelas do banco
        
        Returns:
            list: Lista com nomes das tabelas
        """
        query = """
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            tables = [row[0] for row in cursor.fetchall()]
            cursor.close()
            return tables
        except psycopg2.Error as e:
            print(f"Erro ao obter tabelas: {e}")
            raise
    
    def get_table_columns(self, table_name):
        """
        Obtém informações das colunas de uma tabela
        
        Args:
            table_name (str): Nome da tabela
            
        Returns:
            list: Lista de dicionários com informações das colunas
        """
        query = """
            SELECT 
                column_name,
                data_type,
                is_nullable,
                ordinal_position
            FROM information_schema.columns
            WHERE table_schema = 'public' 
            AND table_name = %s
            ORDER BY ordinal_position;
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, (table_name,))
            columns = []
            for row in cursor.fetchall():
                column_info = {
                    'name': row[0],
                    'type': row[1],
                    'nullable': row[2] == 'YES',
                    'position': row[3]
                }
                columns.append(column_info)
            cursor.close()
            return columns
        except psycopg2.Error as e:
            print(f"Erro ao obter colunas da tabela {table_name}: {e}")
            raise
    
    def get_primary_keys(self, table_name):
        """
        Obtém chaves primárias de uma tabela
        
        Args:
            table_name (str): Nome da tabela
            
        Returns:
            list: Lista com nomes das colunas que são chave primária
        """
        query = """
            SELECT a.attname
            FROM pg_index i
            JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
            WHERE i.indrelid = %s::regclass
            AND i.indisprimary;
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, (table_name,))
            primary_keys = [row[0] for row in cursor.fetchall()]
            cursor.close()
            return primary_keys
        except psycopg2.Error as e:
            print(f"Erro ao obter chaves primárias de {table_name}: {e}")
            raise
    
    def get_foreign_keys(self, table_name):
        """
        Obtém chaves estrangeiras de uma tabela
        
        Args:
            table_name (str): Nome da tabela
            
        Returns:
            list: Lista de dicionários com informações das foreign keys
        """
        query = """
            SELECT
                kcu.column_name,
                ccu.table_name AS referenced_table,
                ccu.column_name AS referenced_column
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
                AND ccu.table_schema = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
            AND tc.table_name = %s;
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, (table_name,))
            foreign_keys = []
            for row in cursor.fetchall():
                fk_info = {
                    'column': row[0],
                    'referenced_table': row[1],
                    'referenced_column': row[2]
                }
                foreign_keys.append(fk_info)
            cursor.close()
            return foreign_keys
        except psycopg2.Error as e:
            print(f"Erro ao obter foreign keys de {table_name}: {e}")
            raise
    
    def extract_all_metadata(self):
        """
        Extrai metadados de todas as tabelas do banco
        
        Returns:
            dict: Dicionário estruturado com metadados de todas as tabelas
        """
        try:
            if not self.connection:
                self.connect()
            
            tables = self.get_all_tables()
            metadata = {
                'database': self.database,
                'tables': {}
            }
            
            for table in tables:
                metadata['tables'][table] = {
                    'table_name': table,
                    'columns': self.get_table_columns(table),
                    'primary_keys': self.get_primary_keys(table),
                    'foreign_keys': self.get_foreign_keys(table)
                }
            
            return metadata
            
        except Exception as e:
            print(f"Erro na extração de metadados: {e}")
            raise
        finally:
            self.disconnect()
