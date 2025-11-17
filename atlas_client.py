"""
Tarefa 1: Cliente Atlas
Cliente para interação com Apache Atlas via API REST
"""

import requests
from requests.auth import HTTPBasicAuth


class AtlasClient:
    """Cliente para interação com Apache Atlas via API REST"""
    
    def __init__(self, url, username, password):
        """
        Inicializa o cliente Atlas
        
        Args:
            url (str): URL do Apache Atlas
            username (str): Nome de usuário
            password (str): Senha
        """
        self.url = url.rstrip('/')
        self.auth = HTTPBasicAuth(username, password)
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update({'Content-Type': 'application/json'})
    
    def search_entities(self, query):
        """
        Busca entidades no Atlas
        
        Args:
            query (str): Termo de busca
            
        Returns:
            dict: Resultado da busca com entidades encontradas
            
        Raises:
            requests.exceptions.RequestException: Erro na requisição HTTP
        """
        try:
            params = {"query": query}
            response = self.session.get(
                f"{self.url}/api/atlas/v2/search/basic",
                params=params
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erro ao buscar entidades: {e}")
            raise
    
    def create_entity(self, entity_data):
        """
        Cria uma entidade no Atlas
        
        Args:
            entity_data (dict): Dados da entidade a ser criada
            
        Returns:
            dict: Resposta contendo GUID da entidade criada
            
        Raises:
            requests.exceptions.RequestException: Erro na requisição HTTP
        """
        try:
            payload = {"entity": entity_data}
            response = self.session.post(
                f"{self.url}/api/atlas/v2/entity",
                json=payload
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erro ao criar entidade: {e}")
            raise
    
    def get_entity(self, guid):
        """
        Obtém uma entidade por seu GUID
        
        Args:
            guid (str): GUID da entidade
            
        Returns:
            dict: Dados da entidade
            
        Raises:
            requests.exceptions.RequestException: Erro na requisição HTTP
        """
        try:
            response = self.session.get(
                f"{self.url}/api/atlas/v2/entity/guid/{guid}"
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erro ao obter entidade {guid}: {e}")
            raise
    
    def get_lineage(self, guid):
        """
        Obtém a linhagem de uma entidade
        
        Args:
            guid (str): GUID da entidade
            
        Returns:
            dict: Dados de linhagem da entidade
            
        Raises:
            requests.exceptions.RequestException: Erro na requisição HTTP
        """
        try:
            response = self.session.get(
                f"{self.url}/api/atlas/v2/lineage/{guid}"
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erro ao obter linhagem {guid}: {e}")
            raise
