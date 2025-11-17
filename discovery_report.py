"""
Tarefa 4: Relatório de Descoberta
Script para gerar relatório das entidades catalogadas no Atlas
"""

import json
import csv
from datetime import datetime


class DiscoveryReport:
    """Gerador de relatórios de descoberta de dados"""
    
    def __init__(self, atlas_client):
        """
        Inicializa o gerador de relatórios
        
        Args:
            atlas_client (AtlasClient): Cliente do Atlas
        """
        self.atlas = atlas_client
    
    def generate_statistics(self):
        """
        Gera estatísticas do catálogo
        
        Returns:
            dict: Estatísticas compiladas
        """
        print("Gerando estatísticas...")
        
        # Buscar entidades
        result = self.atlas.search_entities("*")
        entities = result.get('entities', [])
        
        # Filtrar por tipo
        databases = [e for e in entities if e.get('typeName') == 'hive_db']
        tables = [e for e in entities if e.get('typeName') == 'hive_table']
        columns = [e for e in entities if e.get('typeName') == 'hive_column']
        relationships = [e for e in entities if e.get('typeName') == 'Process']
        
        # Tabelas com mais colunas
        tables_with_columns = []
        for table in tables:
            try:
                entity_detail = self.atlas.get_entity(table['guid'])
                entity = entity_detail.get('entity', {})
                rel_attrs = entity.get('relationshipAttributes', {})
                cols = rel_attrs.get('columns', [])
                tables_with_columns.append({
                    'name': entity.get('attributes', {}).get('name'),
                    'columns_count': len(cols)
                })
            except:
                pass
        
        tables_with_columns.sort(key=lambda x: x['columns_count'], reverse=True)
        
        stats = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_databases': len(databases),
                'total_tables': len(tables),
                'total_columns': len(columns),
                'total_relationships': len(relationships)
            },
            'top_tables_by_columns': tables_with_columns[:10],
            'relationships': [rel.get('displayText') for rel in relationships]
        }
        
        return stats
    
    def export_to_json(self, data, filename):
        """
        Exporta dados para arquivo JSON
        
        Args:
            data (dict): Dados a exportar
            filename (str): Nome do arquivo (sem extensão)
        """
        filepath = f"{filename}.json"
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Relatório JSON exportado: {filepath}")
    
    def export_to_csv(self, data, filename):
        """
        Exporta dados para arquivo CSV
        
        Args:
            data (dict): Dados a exportar
            filename (str): Nome do arquivo (sem extensão)
        """
        filepath = f"{filename}.csv"
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Sumário
            writer.writerow(['Metric', 'Value'])
            for key, value in data['summary'].items():
                writer.writerow([key, value])
            
            writer.writerow(['', ''])
            
            # Tabelas com mais colunas
            writer.writerow(['Table Name', 'Columns Count'])
            for table in data.get('top_tables_by_columns', []):
                writer.writerow([table['name'], table['columns_count']])
            
            writer.writerow(['', ''])
            
            # Relacionamentos
            writer.writerow(['Relationships'])
            for rel in data.get('relationships', []):
                writer.writerow([rel])
        
        print(f"Relatório CSV exportado: {filepath}")
    
    def generate_report(self, output_filename="discovery_report"):
        """
        Gera relatório completo em JSON e CSV
        
        Args:
            output_filename (str): Nome base dos arquivos de saída
        """
        stats = self.generate_statistics()
        
        # Exportar em ambos os formatos
        self.export_to_json(stats, output_filename)
        self.export_to_csv(stats, output_filename)
        
        # Imprimir sumário
        print("\n" + "="*60)
        print("RELATÓRIO DE DESCOBERTA")
        print("="*60)
        print(f"\nTotal de databases: {stats['summary']['total_databases']}")
        print(f"Total de tabelas: {stats['summary']['total_tables']}")
        print(f"Total de colunas: {stats['summary']['total_columns']}")
        print(f"Total de relacionamentos: {stats['summary']['total_relationships']}")
        
        print("\nTabelas com mais colunas:")
        for table in stats['top_tables_by_columns'][:5]:
            print(f"  - {table['name']}: {table['columns_count']} colunas")
        
        print(f"\nRelacionamentos encontrados: {len(stats['relationships'])}")
        
        print("="*60 + "\n")
